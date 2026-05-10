#!/usr/bin/env python3
"""
search_rag.py — Query the MillBrain ChromaDB vector store.
Usage: python scripts/search_rag.py "your query here"
"""

import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
CHROMA_DIR = ROOT / "data" / "chroma_db"
COLLECTION_NAME = "millbrain_docs"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
TOP_K = 3
PREVIEW_CHARS = 400


def search(query: str) -> None:
    model = SentenceTransformer(MODEL_NAME)
    # BGE models use this prefix on queries (not on stored documents) for better retrieval
    query_vec = model.encode("Represent this sentence for searching relevant passages: " + query).tolist()

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_collection(COLLECTION_NAME)

    results = collection.query(
        query_embeddings=[query_vec],
        n_results=TOP_K,
        include=["documents", "metadatas", "distances"],
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    print(f'\nQuery: "{query}"')
    print("=" * 70)
    for rank, (doc, meta, dist) in enumerate(zip(docs, metas, distances), 1):
        score = 1.0 - dist
        preview = doc[:PREVIEW_CHARS].replace("\n", " ")
        if len(doc) > PREVIEW_CHARS:
            preview += "..."
        section = meta["heading"] or "(intro / preamble)"
        print(f"\nResult {rank}  |  Score: {score:.3f}")
        print(f"  Source  : {meta['source']}")
        print(f"  Title   : {meta['title']}")
        print(f"  Section : {section}")
        print(f"  {'─' * 60}")
        print(f"  {preview}")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/search_rag.py \"your query here\"")
        sys.exit(1)
    search(" ".join(sys.argv[1:]))
