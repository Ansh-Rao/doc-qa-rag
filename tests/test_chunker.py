from src.chunker import chunk_pages

# 1000 characters with no spaces, so strip() never changes anything
TEXT = "".join(chr(97 + i % 26) for i in range(1000))
PAGES = [{"source": "a.pdf", "page": 3, "text": TEXT}]


def test_makes_expected_number_of_chunks():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert len(chunks) == 3


def test_chunks_keep_source_and_page():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert all(c["source"] == "a.pdf" and c["page"] == 3 for c in chunks)


def test_ids_are_unique():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids))


def test_chunks_overlap():
    chunks = chunk_pages(PAGES, chunk_size=500, overlap=100)
    assert chunks[0]["text"][-100:] == chunks[1]["text"][:100]


def test_empty_input():
    assert chunk_pages([]) == []