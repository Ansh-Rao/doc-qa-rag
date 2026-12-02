from src.vectorstore import get_model, get_collection


def retrieve(question, top_k=4):
    """Find the chunks most similar in meaning to the question.

    Returns: [{text, source, page, score}, ...] best match first.
    """
    collection = get_collection()
    if collection.count() == 0:
        return []

    question_embedding = get_model().encode([question]).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(top_k, collection.count()),
    )

    hits = []
    for text, meta, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        hits.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "score": round(1 - distance, 3),  # higher = more similar
        })
    return hits


if __name__ == "__main__":
    import sys

    question = " ".join(sys.argv[1:])
    for i, hit in enumerate(retrieve(question), start=1):
        print(f"\n#{i}  {hit['source']} (page {hit['page']})  score={hit['score']}")
        print(hit["text"][:300])