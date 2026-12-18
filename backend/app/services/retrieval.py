import uuid
from sqlalchemy import select
from app.models.entities import PaperChunk, ResearchPaper

def search_chunks(db, vector: list[float], top_k: int = 6, paper_ids: list[str] | None = None):
    distance = PaperChunk.embedding.cosine_distance(vector)
    stmt = select(PaperChunk, ResearchPaper, distance.label("distance")).join(ResearchPaper).where(ResearchPaper.processing_status == "completed")
    if paper_ids:
        stmt = stmt.where(ResearchPaper.id.in_([uuid.UUID(str(paper_id)) for paper_id in paper_ids]))
    return db.execute(stmt.order_by(distance).limit(top_k)).all()
