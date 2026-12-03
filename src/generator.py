import ollama

from src.retriever import retrieve

MODEL = "llama3.2"   # for better answers later: "llama3.1:8b"
MIN_SCORE = 0.2      # below this, the document probably doesn't cover it

SYSTEM_PROMPT = (
    "You answer questions about a document using the context provided. "
    "Write a clear explanation in 3 to 6 sentences, in your own words, "
    "using details from the context. "
    "Never answer with only a page number. "
    "Each context block starts with a label like [file, page N]. "
    "Only cite page numbers that appear in those labels. "
    "If the context does not contain the answer, say so briefly."
)


def build_context(hits):
    """Label each chunk with its source so the model can cite pages."""
    parts = []
    for hit in hits:
        parts.append(f"[{hit['source']}, page {hit['page']}]\n{hit['text']}")
    return "\n\n---\n\n".join(parts)


def build_user_message(question, hits):
    """Put the context and the question together in one message."""
    return (
        f"Context from the document:\n{build_context(hits)}\n\n"
        f"Question: {question}\n\n"
        "Explain the answer using the context above, then list the pages used."
    )


def answer_question(question, source=None):
    """Retrieve relevant chunks, ask the model, return (answer, sources)."""
    hits = [h for h in retrieve(question, source=source) if h["score"] >= MIN_SCORE]

    if not hits:
        return "I couldn't find anything relevant in your documents.", []

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_message(question, hits)},
        ],
    )
    return response["message"]["content"], hits


def stream_answer(question, source=None):
    """Return (pieces, hits). 'pieces' yields the answer bit by bit."""
    hits = [h for h in retrieve(question, source=source) if h["score"] >= MIN_SCORE]

    if not hits:
        def empty():
            yield "I couldn't find anything relevant in your documents."
        return empty(), []

    def pieces():
        stream = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_message(question, hits)},
            ],
            stream=True,
        )
        for part in stream:
            yield part["message"]["content"]

    return pieces(), hits


if __name__ == "__main__":
    import sys

    question = " ".join(sys.argv[1:])
    answer, sources = answer_question(question)
    print("\nANSWER:\n" + answer)
    print("\nSOURCES:")
    for s in sources:
        print(f"- {s['source']}, page {s['page']} (score {s['score']})")