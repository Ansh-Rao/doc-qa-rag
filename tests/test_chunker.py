import re

from src.chunker import chunk_pages

TEXT = " ".join(f"Sentence number {i} is here." for i in range(40))
PAGES = [{"source": "a.pdf", "page": 3, "text": TEXT}]


def test_makes_several_chunks():
    assert len(chunk_pages(PAGES, chunk_size=500, overlap=100)) > 1


def test_chunks_not_longer_than_limit():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert all(len(c["text"]) <= 500 for c in chunks)


def test_chunks_end_on_full_sentences():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert all(c["text"].endswith(".") for c in chunks)


def test_chunks_keep_source_and_page():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert all(c["source"] == "a.pdf" and c["page"] == 3 for c in chunks)


def test_ids_are_unique():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids))


def test_chunks_overlap():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    last_sentence = re.split(r"(?<=[.!?])\s+", chunks[0]["text"])[-1]
    assert last_sentence in chunks[1]["text"]


def test_text_without_punctuation_is_still_split():
    pages = [{"source": "a.pdf", "page": 1, "text": "x" * 1200}]
    chunks = chunk_pages(pages, chunk_size=500, overlap=100)
    assert len(chunks) >= 3
    assert all(len(c["text"]) <= 500 for c in chunks)


def test_empty_input():
    assert chunk_pages([]) == []