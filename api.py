"""
api.py
FastAPI backend — serves the RAG agent via REST endpoints.
Run: uvicorn api:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_agent import RAGAgent
import os

app = FastAPI(
    title="AI Customer Support Agent",
    description="RAG-based LLM system with memory and tool calling",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# One agent instance per server (holds memory)
agent = None

def get_agent():
    global agent
    if agent is None:
        agent = RAGAgent()
    return agent


# ── Request / Response models ──────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    answer:      str
    from_cache:  bool
    sources:     list
    tool_calls:  list
    cache_stats: dict = {}


# ── Endpoints ──────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "name":    "AI Customer Support Agent",
        "version": "1.0.0",
        "endpoints": {
            "POST /chat":         "Send a message to the AI agent",
            "POST /reset":        "Clear conversation memory",
            "GET  /health":       "Health check",
            "GET  /docs":         "Swagger UI (auto-generated)",
            "GET  /cache-stats":  "View cache performance"
        }
    }

@app.get("/health")
def health():
    return {"status": "ok", "model": "gpt-3.5-turbo", "rag": "faiss"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        a = get_agent()
        result = a.chat(req.message)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reset")
def reset():
    a = get_agent()
    a.reset_memory()
    return {"message": "Conversation memory cleared."}

@app.get("/cache-stats")
def cache_stats():
    a = get_agent()
    return a.cache.stats()

@app.get("/knowledge-base")
def knowledge_base():
    a = get_agent()
    return {
        "total_documents": len(a.store.documents),
        "documents": [
            {"id": d["id"], "title": d["title"], "category": d["category"]}
            for d in a.store.documents
        ]
    }
