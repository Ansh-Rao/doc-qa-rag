from pathlib import Path
from pypdf import PdfReader


def load_pdf(path):
    """Read a PDF and return a list of pages: [{source, page, text}, ...]"""
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:  # skip blank pages
            pages.append({
                "source": Path(path).name,
                "page": number,
                "text": text,
            })
    return pages


if __name__ == "__main__":
    import sys

    pages = load_pdf(sys.argv[1])
    print(f"Loaded {len(pages)} pages")
    print("--- Page 1 preview ---")
    print(pages[0]["text"][:500])
