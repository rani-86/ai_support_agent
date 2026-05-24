"""
main.py
Master setup — builds FAISS index and shows next steps.
Run this FIRST before anything else.
"""

from vector_store import FAISSVectorStore
from knowledge_base import DOCUMENTS

if __name__ == "__main__":
    print("=" * 60)
    print("  AI CUSTOMER SUPPORT AGENT — RANI SHARMA")
    print("  NIT Jamshedpur | RAG + LLM + Memory + Tools")
    print("=" * 60)

    print("\n[1/1] Building FAISS vector index from knowledge base...")
    store = FAISSVectorStore(dim=512)
    store.build(DOCUMENTS)
    store.save()

    # Quick retrieval test
    print("\n🧪 Testing RAG retrieval...")
    test_queries = [
        "how to return a product",
        "shipping cost and delivery time",
        "track my order",
    ]
    for q in test_queries:
        results = store.search(q, top_k=1)
        if results:
            print(f"   ✅ '{q}' → {results[0]['document']['title']} (score: {results[0]['score']:.3f})")

    print("\n" + "=" * 60)
    print("✅ SETUP COMPLETE!")
    print("=" * 60)
    print("""
🚀 How to run the project:

  1. OFFLINE DEMO (no API key needed):
     python chat_demo.py
     → Full RAG pipeline visible in terminal

  2. FULL LLM MODE (with OpenAI key):
     → Copy .env.example to .env
     → Add your OpenAI API key
     python chat_demo.py

  3. FastAPI Backend:
     uvicorn api:app --reload --port 8000
     → Visit: http://localhost:8000
     → Swagger docs: http://localhost:8000/docs

  4. Test API with curl:
     curl -X POST http://localhost:8000/chat \\
       -H "Content-Type: application/json" \\
       -d '{"message": "How do I return a product?"}'
""")
    print("=" * 60)
