from app.services.chunking import chunk_pages

def test_preserves_page_range_and_overlap():
    chunks = chunk_pages([(1, "a" * 25), (2, "b" * 25)], 20, 5)
    assert len(chunks) == 4
    assert chunks[1].page_start == 1 and chunks[1].page_end == 2
    assert chunks[0].text[-5:] == chunks[1].text[:5]

def test_empty_pages_make_no_empty_chunks():
    assert chunk_pages([(1, "  ")]) == []
