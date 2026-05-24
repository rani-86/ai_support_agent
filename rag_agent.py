"""
rag_agent.py
Core AI agent:
  - RAG: retrieves relevant docs from FAISS → passes to LLM
  - Conversational memory: maintains chat history
  - Tool calling: fetches real-time order/account data
  - Caching: avoids redundant API calls
"""

import os, json, hashlib, time
from datetime import datetime
from openai import OpenAI
from vector_store import FAISSVectorStore
from knowledge_base import DOCUMENTS


# ── Mock real-time tools (simulates live API calls) ───────────────────────
def tool_get_order_status(order_id: str) -> dict:
    """Simulates fetching live order status from an order management system."""
    mock_orders = {
        "ORD-1001": {"status": "Delivered", "date": "2025-05-18", "item": "Wireless Headphones", "tracking": "TRK-9981"},
        "ORD-1002": {"status": "In Transit", "date": "2025-05-21", "item": "Running Shoes",      "tracking": "TRK-4452"},
        "ORD-1003": {"status": "Processing", "date": "2025-05-23", "item": "Office Chair",        "tracking": None},
        "ORD-1004": {"status": "Cancelled",  "date": "2025-05-10", "item": "Smartphone",         "tracking": None},
    }
    return mock_orders.get(order_id.upper(), {"error": f"Order {order_id} not found."})


def tool_get_account_info(email: str) -> dict:
    """Simulates fetching account details."""
    mock_accounts = {
        "rani@example.com": {
            "name": "Rani Sharma", "tier": "Gold Member",
            "points": 1240, "orders_count": 14,
            "member_since": "2022-03-15"
        },
    }
    return mock_accounts.get(email.lower(), {"error": "Account not found."})


def tool_check_stock(product: str) -> dict:
    """Simulates checking live inventory."""
    mock_stock = {
        "headphones":  {"available": True,  "quantity": 45,  "eta": None},
        "running shoes": {"available": False, "quantity": 0,   "eta": "2025-06-01"},
        "office chair":  {"available": True,  "quantity": 12,  "eta": None},
    }
    key = product.lower()
    for k, v in mock_stock.items():
        if k in key or key in k:
            return {"product": product, **v}
    return {"product": product, "available": True, "quantity": 99, "eta": None}


TOOLS = {
    "get_order_status": tool_get_order_status,
    "get_account_info": tool_get_account_info,
    "check_stock":      tool_check_stock,
}

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Fetch the live status of a customer order using order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "The order ID e.g. ORD-1001"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_info",
            "description": "Fetch customer account information by email address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {"type": "string", "description": "Customer email address"}
                },
                "required": ["email"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": "Check live stock availability for a product.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product": {"type": "string", "description": "Product name to check"}
                },
                "required": ["product"]
            }
        }
    }
]


# ── Simple response cache ─────────────────────────────────────────────────
class ResponseCache:
    def __init__(self, ttl_seconds=300):
        self._cache = {}
        self.ttl    = ttl_seconds
        self.hits   = 0
        self.misses = 0

    def _key(self, text: str) -> str:
        return hashlib.md5(text.lower().strip().encode()).hexdigest()

    def get(self, query: str):
        k = self._key(query)
        if k in self._cache:
            entry = self._cache[k]
            if time.time() - entry["ts"] < self.ttl:
                self.hits += 1
                return entry["value"]
            del self._cache[k]
        self.misses += 1
        return None

    def set(self, query: str, value: str):
        self._cache[self._key(query)] = {"value": value, "ts": time.time()}

    def stats(self):
        total = self.hits + self.misses
        rate  = self.hits / total * 100 if total > 0 else 0
        return {"hits": self.hits, "misses": self.misses, "hit_rate": f"{rate:.1f}%"}


# ── RAG Agent ─────────────────────────────────────────────────────────────
class RAGAgent:

    def __init__(self, api_key: str = None):
        self.client  = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.store   = FAISSVectorStore.load()
        self.cache   = ResponseCache(ttl_seconds=300)
        self.history = []   # conversational memory

        self.system_prompt = (
            "You are a helpful, friendly customer support agent for ShopExample, an e-commerce store. "
            "You answer questions using the provided context from our knowledge base. "
            "Be concise, warm, and professional. "
            "If the context doesn't cover the question, say so honestly and suggest contacting support. "
            "Never make up policies or information not present in the context."
        )

    def _retrieve_context(self, query: str, top_k: int = 3) -> str:
        """RAG: retrieve relevant documents from FAISS."""
        results = self.store.search(query, top_k=top_k)
        context_parts = []
        for r in results:
            doc = r["document"]
            context_parts.append(f"[{doc['title']}]\n{doc['content']}")
        return "\n\n".join(context_parts)

    def _execute_tool(self, tool_name: str, args: dict) -> str:
        """Execute a tool call and return result as string."""
        if tool_name in TOOLS:
            result = TOOLS[tool_name](**args)
            return json.dumps(result)
        return json.dumps({"error": f"Unknown tool: {tool_name}"})

    def chat(self, user_message: str) -> dict:
        """
        Full RAG + memory + tool-calling pipeline.
        Returns response dict with answer, sources, tool_calls used.
        """
        # 1. Check cache (exact query match)
        cached = self.cache.get(user_message)
        if cached:
            return {"answer": cached, "from_cache": True, "sources": [], "tool_calls": []}

        # 2. RAG: retrieve relevant context
        context = self._retrieve_context(user_message)

        # 3. Build messages with memory
        messages = [
            {"role": "system", "content": (
                f"{self.system_prompt}\n\n"
                f"KNOWLEDGE BASE CONTEXT:\n{context}\n\n"
                f"Today's date: {datetime.now().strftime('%Y-%m-%d')}"
            )}
        ]
        messages += self.history[-6:]          # last 3 turns of memory
        messages.append({"role": "user", "content": user_message})

        # 4. Call LLM with tool definitions
        tool_calls_used = []
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            temperature=0.3,
        )

        msg = response.choices[0].message

        # 5. Handle tool calls if LLM requested them
        if msg.tool_calls:
            messages.append(msg)
            for tc in msg.tool_calls:
                args   = json.loads(tc.function.arguments)
                result = self._execute_tool(tc.function.name, args)
                tool_calls_used.append({
                    "tool": tc.function.name,
                    "args": args,
                    "result": json.loads(result)
                })
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result
                })

            # 6. Second LLM call with tool results
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.3,
            )
            msg = response.choices[0].message

        answer = msg.content.strip()

        # 7. Update conversational memory
        self.history.append({"role": "user",      "content": user_message})
        self.history.append({"role": "assistant",  "content": answer})

        # 8. Cache the response
        self.cache.set(user_message, answer)

        # 9. Get source titles for transparency
        sources = [
            r["document"]["title"]
            for r in self.store.search(user_message, top_k=2)
        ]

        return {
            "answer":      answer,
            "from_cache":  False,
            "sources":     sources,
            "tool_calls":  tool_calls_used,
            "cache_stats": self.cache.stats()
        }

    def reset_memory(self):
        """Clear conversation history (new session)."""
        self.history = []
        print("🔄 Conversation memory cleared.")
