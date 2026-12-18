from dataclasses import dataclass

@dataclass(frozen=True)
class TextChunk:
    text: str
    page_start: int
    page_end: int

def chunk_pages(pages: list[tuple[int, str]], size: int = 800, overlap: int = 150) -> list[TextChunk]:
    if size < 1 or overlap < 0 or overlap >= size:
        raise ValueError("size must be positive and overlap must be between zero and size")
    # Build one character stream with page labels to retain accurate ranges even across pages.
    chars: list[tuple[str, int]] = []
    for page, text in pages:
        for char in text.strip():
            chars.append((char, page))
        chars.append(("\n", page))
    result = []
    start = 0
    while start < len(chars):
        end = min(start + size, len(chars))
        segment = chars[start:end]
        content = "".join(c for c, _ in segment).strip()
        if content:
            page_numbers = [p for _, p in segment if p > 0]
            result.append(TextChunk(content, min(page_numbers), max(page_numbers)))
        if end == len(chars):
            break
        start = end - overlap
    return result
