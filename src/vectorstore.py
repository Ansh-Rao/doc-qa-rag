import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"   # small, free, runs on your Mac
DB_PATH = "chroma_db"             # folder where the database is saved

_model = None


def get_model():
    """Load the embedding model once and reuse it."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_collection():
    """Open (or create) the database collection that holds our chunks."""
    client = chromadb.PersistentClient(path=DB_PATH)
    return client.get_or_create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"},  # measure closeness by meaning
    )


def add_chunks(chunks):
    """Turn chunks into embeddings and save them in the database."""
    if not chunks:
        return 0

    texts = [c["text"] for c in chunks]
    embeddings = get_model().encode(texts, show_progress_bar=True).tolist()

    get_collection().upsert(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
    )
    return len(chunks)


def list_sources():
    """Return the file names of all PDFs stored in the database."""
    data = get_collection().get(include=["metadatas"])
    return sorted({m["source"] for m in data["metadatas"]})


if __name__ == "__main__":
    import sys
    from src.loader import load_pdf
    from src.chunker import chunk_pages

    pages = load_pdf(sys.argv[1])
    chunks = chunk_pages(pages)
    added = add_chunks(chunks)
    print(f"Saved {added} chunks.")
    print(f"Database now holds {get_collection().count()} chunks.")