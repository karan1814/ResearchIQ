import os, uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.entities import PaperChunk, ResearchPaper
from app.services.pdf import extract_pdf
from app.services.chunking import chunk_pages
from app.services.embeddings import embed
from app.services.retrieval import search_chunks
from app.services.summarize import summarize

router = APIRouter(prefix="/api/papers", tags=["papers"])

def paper_json(p):
    return {"id": str(p.id), "title": p.title, "original_filename": p.original_filename, "authors": p.authors, "abstract": p.abstract, "publication_year": p.publication_year, "page_count": p.page_count, "processing_status": p.processing_status, "error_message": p.error_message, "created_at": p.created_at}

@router.get("")
def list_papers(db: Session = Depends(get_db)):
    return [paper_json(p) for p in db.scalars(select(ResearchPaper).order_by(ResearchPaper.created_at.desc())).all()]

@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    rows = db.execute(select(ResearchPaper.processing_status, func.count()).group_by(ResearchPaper.processing_status)).all()
    counts = dict(rows)
    return {"total": sum(counts.values()), "processed": counts.get("completed", 0), "failed": counts.get("failed", 0), "processing": counts.get("processing", 0)}

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(415, "Only PDF files are supported")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "PDF exceeds configured upload limit")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "File is not a valid PDF")
    os.makedirs(settings.upload_dir, exist_ok=True)
    paper_id = uuid.uuid4()
    path = os.path.abspath(os.path.join(settings.upload_dir, f"{paper_id}.pdf"))
    with open(path, "xb") as output:
        output.write(content)
    paper = ResearchPaper(id=paper_id, title=Path(file.filename).stem, original_filename=Path(file.filename).name, file_path=path, processing_status="processing")
    db.add(paper)
    db.commit()
    try:
        metadata, pages = extract_pdf(path)
        chunks = chunk_pages(pages, settings.chunk_size, settings.chunk_overlap)
        if not chunks:
            raise ValueError("No usable text chunks were extracted")
        vectors = embed([c.text for c in chunks])
        paper.page_count = metadata["page_count"]
        paper.title = metadata.get("title") or paper.title
        paper.authors = metadata.get("author") or None
        paper.source = metadata.get("subject") or None
        paper.abstract = metadata.get("keywords") or None
        for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
            db.add(PaperChunk(paper_id=paper.id, chunk_index=index, content=chunk.text, page_start=chunk.page_start, page_end=chunk.page_end, character_count=len(chunk.text), embedding=vector))
        paper.processing_status = "completed"
        db.commit()
    except Exception as exc:
        db.rollback()
        paper = db.get(ResearchPaper, paper_id)
        paper.processing_status, paper.error_message = "failed", str(exc)[:1000]
        db.commit()
    return paper_json(paper)

@router.get("/{paper_id}")
def get_paper(paper_id: uuid.UUID, db: Session = Depends(get_db)):
    paper = db.get(ResearchPaper, paper_id)
    if not paper: raise HTTPException(404, "Paper not found")
    return paper_json(paper)

@router.post("/{paper_id}/summary")
def paper_summary(paper_id: uuid.UUID, db: Session = Depends(get_db)):
    paper = db.get(ResearchPaper, paper_id)
    if not paper: raise HTTPException(404, "Paper not found")
    if paper.processing_status != "completed": raise HTTPException(409, "Paper is not processed")
    chunks = db.scalars(select(PaperChunk).where(PaperChunk.paper_id == paper_id).order_by(PaperChunk.chunk_index).limit(30)).all()
    passages = [{"page_start": c.page_start, "page_end": c.page_end, "content": c.content} for c in chunks]
    try: result = summarize(paper.title, passages)
    except RuntimeError as exc: raise HTTPException(503, str(exc)) from exc
    return {"summary": result, "sources": [{"title": paper.title, **p} for p in passages]}

@router.delete("/{paper_id}", status_code=204)
def delete_paper(paper_id: uuid.UUID, db: Session = Depends(get_db)):
    paper = db.get(ResearchPaper, paper_id)
    if not paper: raise HTTPException(404, "Paper not found")
    path = paper.file_path
    db.delete(paper); db.commit()
    try: os.remove(path)
    except OSError: pass

@router.post("/search")
def search(payload: dict, db: Session = Depends(get_db)):
    query = str(payload.get("query", "")).strip()
    if not query: raise HTTPException(422, "query is required")
    vector = embed([query])[0]
    rows = search_chunks(db, vector, min(int(payload.get("top_k", settings.top_k)), 20), payload.get("paper_ids"))
    return [{"id": str(chunk.id), "paper_id": str(paper.id), "title": paper.title, "page_start": chunk.page_start, "page_end": chunk.page_end, "content": chunk.content, "score": round(1-distance, 4)} for chunk, paper, distance in rows]
