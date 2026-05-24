"""
vector_store.py
Builds a FAISS vector index from the knowledge base.
Uses TF-IDF style embeddings (no external model needed — works offline).
In production, replace with OpenAI embeddings or sentence-transformers.
"""

import numpy as np
import faiss
import pickle, os, re
from knowledge_base import DOCUMENTS


# ── Simple TF-IDF style vectorizer (no external dependencies) ─────────────
class SimpleVectorizer:
    """
    Lightweight bag-of-words vectorizer.
    Converts text → fixed-size numeric vectors for FAISS indexing.
    In production: replace with OpenAI text-embedding-ada-002.
    """

    def __init__(self, dim=512):
        self.dim = dim
        self.vocab = {}

    def _tokenize(self, text: str) -> list:
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", "", text)
        return text.split()

    def fit(self, texts: list):
        all_words = set()
        for text in texts:
            all_words.update(self._tokenize(text))
        self.vocab = {w: i % self.dim for i, w in enumerate(sorted(all_words))}
        return self

    def transform(self, text: str) -> np.ndarray:
        vec = np.zeros(self.dim, dtype=np.float32)
        tokens = self._tokenize(text)
        for token in tokens:
            if token in self.vocab:
                vec[self.vocab[token]] += 1.0
        # L2 normalize
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec


# ── FAISS Index Builder ────────────────────────────────────────────────────
class FAISSVectorStore:

    def __init__(self, dim=512):
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)   # Inner product = cosine similarity
        self.documents = []
        self.vectorizer = SimpleVectorizer(dim=dim)

    def build(self, documents: list):
        """Build FAISS index from document list."""
        print("🔨 Building FAISS vector index...")
        texts = [f"{doc['title']} {doc['content']}" for doc in documents]
        self.vectorizer.fit(texts)
        self.documents = documents

        vectors = np.array([self.vectorizer.transform(t) for t in texts])
        self.index.add(vectors)
        print(f"   Indexed {self.index.ntotal} documents into FAISS")
        return self

    def search(self, query: str, top_k: int = 3) -> list:
        """Retrieve top-k most relevant documents for a query."""
        query_vec = self.vectorizer.transform(query).reshape(1, -1)
        scores, indices = self.index.search(query_vec, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                results.append({
                    "document": self.documents[idx],
                    "score":    float(score)
                })
        return results

    def save(self, path="models/faiss_store.pkl"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self.index, path.replace(".pkl", ".index"))
        with open(path, "wb") as f:
            pickle.dump({
                "documents":  self.documents,
                "vectorizer": self.vectorizer,
                "dim":        self.dim
            }, f)
        print(f"✅ FAISS index saved → {path}")

    @classmethod
    def load(cls, path="models/faiss_store.pkl"):
        with open(path, "rb") as f:
            data = pickle.load(f)
        store = cls(dim=data["dim"])
        store.documents  = data["documents"]
        store.vectorizer = data["vectorizer"]
        store.index      = faiss.read_index(path.replace(".pkl", ".index"))
        print(f"✅ FAISS index loaded ({store.index.ntotal} docs)")
        return store


if __name__ == "__main__":
    store = FAISSVectorStore()
    store.build(DOCUMENTS)
    store.save()

    # Quick test
    results = store.search("how do I return a product?", top_k=2)
    print("\n🔍 Test search: 'how do I return a product?'")
    for r in results:
        print(f"   [{r['score']:.3f}] {r['document']['title']}")
