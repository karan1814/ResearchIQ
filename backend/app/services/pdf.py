import pymupdf

def extract_pdf(path: str) -> tuple[dict, list[tuple[int, str]]]:
    with pymupdf.open(path) as doc:
        if doc.is_encrypted and not doc.is_extractable:
            raise ValueError("PDF is encrypted and text cannot be extracted")
        pages = [(index + 1, page.get_text("text").strip()) for index, page in enumerate(doc)]
        if not any(text for _, text in pages):
            raise ValueError("No extractable text found; scanned PDFs require OCR")
        return {"page_count": len(doc), **(doc.metadata or {})}, pages
