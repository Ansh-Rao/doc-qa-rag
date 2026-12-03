import re
from collections import Counter
from pathlib import Path
from pypdf import PdfReader

SECTION_SIZE = 3000   # characters per "page" for text files


def normalize(line):
    """Make lines comparable: lowercase, and replace digits so
    'Page 3' and 'Page 4' look the same."""
    return re.sub(r"\d+", "#", line.strip().lower())


def find_repeated_lines(page_texts, min_share=0.4):
    """Lines that appear on at least 40% of pages are headers/footers."""
    if len(page_texts) < 4:  # too few pages to judge
        return set()
    counts = Counter()
    for text in page_texts:
        lines = {normalize(l) for l in text.splitlines() if l.strip()}
        counts.update(lines)
    limit = len(page_texts) * min_share
    return {line for line, n in counts.items() if n >= limit}


def looks_like_contents(text):
    """A contents page is full of dotted leaders ('. . . .') or 'Contents' title."""
    dotted = len(re.findall(r"(\.\s*){5,}", text))
    first_line = text.strip().splitlines()[0].lower() if text.strip() else ""
    return dotted >= 5 or first_line in {"contents", "table of contents"}


def clean(text, repeated):
    kept = [l for l in text.splitlines() if normalize(l) not in repeated]
    text = "\n".join(kept)
    text = re.sub(r"(\.\s*){3,}", " ", text)   # remove dotted lines
    text = re.sub(r"\n{3,}", "\n\n", text)     # collapse blank lines
    return text.strip()


def load_pdf(path):
    """Read a PDF and return a list of pages: [{source, page, text}, ...]"""
    reader = PdfReader(path)
    raw = [page.extract_text() or "" for page in reader.pages]
    repeated = find_repeated_lines(raw)

    pages = []
    for number, text in enumerate(raw, start=1):
        if looks_like_contents(text):
            continue
        text = clean(text, repeated)
        if text:
            pages.append({
                "source": Path(path).name,
                "page": number,
                "text": text,
            })
    return pages


def split_sections(text, size=SECTION_SIZE):
    """Cut text into sections of about `size` characters, at paragraph breaks."""
    sections, current = [], ""
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if current and len(current) + len(paragraph) + 2 > size:
            sections.append(current)
            current = ""
        current = f"{current}\n\n{paragraph}" if current else paragraph
    if current:
        sections.append(current)
    return sections


def load_txt(path):
    """Read a text file and return it as numbered sections, like pages."""
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return [
        {"source": Path(path).name, "page": number, "text": section}
        for number, section in enumerate(split_sections(text), start=1)
    ]


def load_document(path):
    """Pick the right loader based on the file extension."""
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return load_pdf(path)
    if suffix == ".txt":
        return load_txt(path)
    raise ValueError(f"Unsupported file type: {suffix}")


if __name__ == "__main__":
    import sys

    pages = load_document(sys.argv[1])
    print(f"Loaded {len(pages)} pages")
    print("--- Page 1 preview ---")
    print(pages[0]["text"][:500])