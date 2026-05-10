#!/usr/bin/env python3
"""
build_rag.py — Chunks MillBrain docs and stores embeddings in ChromaDB.

Token counts use whitespace-split words as an approximation (~1 word ≈ 1 token).
Chunking strategy:
  - Split each doc on H2 (##) headings to get semantic sections
  - Accumulate small sections into one chunk until CHUNK_MAX is reached
  - Slide a window over sections that individually exceed CHUNK_MAX
"""

import re
import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
CHROMA_DIR = ROOT / "data" / "chroma_db"
COLLECTION_NAME = "millbrain_docs"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
EXCLUDE = {"data_exploration_summary.md"}

CHUNK_MAX = 800
CHUNK_MIN = 500
OVERLAP = 100


def word_count(text: str) -> int:
    return len(text.split())


def extract_title(content: str, stem: str) -> str:
    m = re.search(r"^#\s+(.+)", content, re.MULTILINE)
    return m.group(1).strip() if m else stem


def parse_sections(content: str) -> list[tuple[str, str]]:
    """Split on H2 headings. Returns [(heading, body), ...]; heading is '' for preamble."""
    parts = re.split(r"^(##[^#].+)$", content, flags=re.MULTILINE)
    sections = []
    preamble = parts[0].strip()
    if preamble:
        sections.append(("", preamble))
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        sections.append((heading, body))
    return sections


def build_chunks_from_file(filepath: Path) -> list[dict]:
    content = filepath.read_text(encoding="utf-8")
    title = extract_title(content, filepath.stem)
    sections = parse_sections(content)

    raw_chunks: list[dict] = []
    acc_heading = ""
    acc_texts: list[str] = []
    acc_wc = 0

    def flush() -> None:
        nonlocal acc_heading, acc_texts, acc_wc
        if acc_texts:
            raw_chunks.append({"heading": acc_heading, "text": "\n\n".join(acc_texts)})
        acc_heading, acc_texts, acc_wc = "", [], 0

    for heading, body in sections:
        section_text = f"{heading}\n\n{body}".strip() if heading else body
        wc = word_count(section_text)

        if wc > CHUNK_MAX:
            flush()
            words = section_text.split()
            start = 0
            while start < len(words):
                end = min(start + CHUNK_MAX, len(words))
                raw_chunks.append({"heading": heading, "text": " ".join(words[start:end])})
                if end == len(words):
                    break
                start += CHUNK_MAX - OVERLAP
        elif acc_wc + wc > CHUNK_MAX:
            flush()
            acc_heading = heading
            acc_texts = [section_text]
            acc_wc = wc
        else:
            if not acc_texts:
                acc_heading = heading
            acc_texts.append(section_text)
            acc_wc += wc

    flush()

    return [
        {
            "id": f"{filepath.stem}_{i:03d}",
            "text": c["text"],
            "source": filepath.name,
            "title": title,
            "heading": c["heading"],
        }
        for i, c in enumerate(raw_chunks)
    ]


def main() -> None:
    md_files = sorted(f for f in DOCS_DIR.glob("*.md") if f.name not in EXCLUDE)
    print(f"Found {len(md_files)} documents to process.")

    all_chunks: list[dict] = []
    for f in md_files:
        file_chunks = build_chunks_from_file(f)
        wcs = [word_count(c["text"]) for c in file_chunks]
        print(f"  {f.name}: {len(file_chunks)} chunks  (words: {min(wcs)}–{max(wcs)})")
        all_chunks.extend(file_chunks)

    print(f"\nTotal chunks: {len(all_chunks)}")

    print(f"\nLoading embedding model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    print("Embedding chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)

    print(f"\nStoring in ChromaDB at {CHROMA_DIR}")
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    try:
        client.delete_collection(COLLECTION_NAME)
        print("Deleted existing collection.")
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    collection.add(
        ids=[c["id"] for c in all_chunks],
        embeddings=embeddings.tolist(),
        documents=texts,
        metadatas=[
            {"source": c["source"], "title": c["title"], "heading": c["heading"]}
            for c in all_chunks
        ],
    )

    print(f"\nCollection '{COLLECTION_NAME}' built successfully.")
    print(f"  Total chunks stored : {collection.count()}")
    print(f"  Documents indexed   : {len(md_files)}")
    for f in md_files:
        print(f"    - {f.name}")


if __name__ == "__main__":
    main()
