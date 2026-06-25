"""Retrieval-Augmented Generation over the garage knowledge base.

We load the markdown files in knowledge/, split them into section-sized chunks,
embed them into a local ChromaDB store (embeddings run locally — no extra API
key needed), and expose a `search` function the agent calls as a tool.

The first run downloads a small embedding model (~80MB) and builds the index;
later runs reuse the persisted store.
"""

import glob
import os

import chromadb

from . import config

COLLECTION_NAME = "garage_kb"


def _chunk_markdown(text: str, source: str) -> list[dict]:
    """Split a markdown doc into chunks, one per '## ' section."""
    chunks, current_title, current_lines = [], None, []

    def flush():
        if current_lines:
            body = "\n".join(current_lines).strip()
            if body:
                title = current_title or "General"
                chunks.append(
                    {"text": f"[{source} — {title}]\n{body}", "source": source, "section": title}
                )

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            current_lines = []
        elif line.startswith("# "):
            continue  # skip the document title
        else:
            current_lines.append(line)
    flush()
    return chunks


def _all_chunks() -> list[dict]:
    chunks = []
    for path in sorted(glob.glob(os.path.join(config.KNOWLEDGE_DIR, "*.md"))):
        source = os.path.splitext(os.path.basename(path))[0]
        with open(path, "r", encoding="utf-8") as f:
            chunks.extend(_chunk_markdown(f.read(), source))
    return chunks


def _client() -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=config.CHROMA_DIR)


def build_index(force: bool = False) -> int:
    """Build (or rebuild) the vector index from the knowledge files.

    Returns the number of chunks indexed.
    """
    client = _client()
    if force:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    collection = client.get_or_create_collection(COLLECTION_NAME)
    if collection.count() > 0 and not force:
        return collection.count()

    chunks = _all_chunks()
    collection.add(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"], "section": c["section"]} for c in chunks],
    )
    return len(chunks)


def search(query: str, n_results: int = 4) -> str:
    """Return the most relevant knowledge-base passages for a query."""
    build_index()  # no-op if already built
    collection = _client().get_or_create_collection(COLLECTION_NAME)
    res = collection.query(query_texts=[query], n_results=n_results)
    docs = res.get("documents", [[]])[0]
    if not docs:
        return "No relevant information found in the knowledge base."
    return "\n\n---\n\n".join(docs)


if __name__ == "__main__":
    n = build_index(force=True)
    print(f"Indexed {n} chunks.")
    print(search("my brakes squeal when I stop"))
