from src.loader import clean, find_repeated_lines, looks_like_contents, normalize


def test_normalize_ignores_page_numbers():
    assert normalize("Page 3") == normalize("Page 4")


def test_finds_repeated_header():
    pages = [f"My Header\nContent number {i} is unique" for i in range(5)]
    repeated = find_repeated_lines(pages)
    assert normalize("My Header") in repeated


def test_too_few_pages_removes_nothing():
    assert find_repeated_lines(["a", "b"]) == set()


def test_clean_removes_header_lines():
    text = clean("My Header\nReal content", {normalize("My Header")})
    assert text == "Real content"


def test_contents_page_detected():
    assert looks_like_contents("Contents\nChapter 1 ... 3")


def test_normal_page_not_contents():
    assert not looks_like_contents("Inheritance lets a class reuse another class.")