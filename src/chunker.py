def chunk_pages(pages, chunk_size=800, overlap=150):
    """Split each page's text into overlapping chunks.

    Input:  [{source, page, text}, ...]
    Output: [{id, source, page, text}, ...]
    """
    chunks = []
    step = chunk_size - overlap  # how far we move forward each time

    for page in pages:
        text = page["text"]
        start = 0
        piece_number = 0

        while start < len(text):
            piece = text[start:start + chunk_size].strip()
            if piece:
                chunks.append({
                    "id": f"{page['source']}-p{page['page']}-c{piece_number}",
                    "source": page["source"],
                    "page": page["page"],
                    "text": piece,
                })
                piece_number += 1
            start += step

    return chunks


if __name__ == "__main__":
    import sys
    from src.loader import load_pdf

    pages = load_pdf(sys.argv[1])
    chunks = chunk_pages(pages)
    print(f"{len(pages)} pages -> {len(chunks)} chunks")
    print("--- Chunk 0 ---")
    print(chunks[0]["text"])
    print("--- Chunk 1 ---")
    print(chunks[1]["text"])