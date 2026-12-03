import pytest

from src.loader import load_document, load_txt, split_sections


def test_split_sections_respects_size():
    text = "\n\n".join(f"Paragraph {i} " + "word " * 20 for i in range(30))
    sections = split_sections(text, size=500)
    assert len(sections) > 1
    assert all(len(s) <= 500 for s in sections)


def test_load_txt_numbers_sections(tmp_path):
    file = tmp_path / "notes.txt"
    file.write_text("First paragraph.\n\nSecond paragraph.", encoding="utf-8")
    pages = load_txt(str(file))
    assert pages[0]["source"] == "notes.txt"
    assert pages[0]["page"] == 1
    assert "First paragraph." in pages[0]["text"]


def test_empty_txt_gives_no_pages(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("   \n\n  ", encoding="utf-8")
    assert load_txt(str(file)) == []


def test_unsupported_type_raises(tmp_path):
    file = tmp_path / "pic.png"
    file.write_bytes(b"x")
    with pytest.raises(ValueError):
        load_document(str(file))