import re


def split_units(text, chunk_size):
    """Split text into sentences/lines. Very long pieces are cut to fit."""
    units = []
    for piece in re.split(r"(?<=[.!?])\s+|\n+", text):
        piece = piece.strip()
        if not piece:
            continue
        while len(piece) > chunk_size:       # safety for text with no punctuation
            units.append(piece[:chunk_size])
            piece = piece[chunk_size:]
        units.append(piece)
    return units


def chunk_pages(pages, chunk_size=500, overlap=100):
    """Split each page into chunks made of whole sentences.

    Input:  [{source, page, text}, ...]
    Output: [{id, source, page, text}, ...]
    """
    chunks = []

    for page in pages:
        groups = []
        current = []

        for unit in split_units(page["text"], chunk_size):
            if current and len(" ".join(current + [unit])) > chunk_size:
                groups.append(current)

                # carry the last sentences over as overlap
                tail, size = [], 0
                for u in reversed(current):
                    if size + len(u) + 1 > overlap:
                        break
                    tail.insert(0, u)
                    size += len(u) + 1
                # make sure tail + new sentence still fits
                while tail and len(" ".join(tail + [unit])) > chunk_size:
                    tail.pop(0)
                current = tail

            current.append(unit)

        if current:
            groups.append(current)

        for number, group in enumerate(groups):
            chunks.append({
                "id": f"{page['source']}-p{page['page']}-c{number}",
                "source": page["source"],
                "page": page["page"],
                "text": " ".join(group),
            })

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