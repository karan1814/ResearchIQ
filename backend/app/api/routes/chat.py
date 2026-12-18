import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.entities import Conversation, Message
from app.services.embeddings import embed
from app.services.retrieval import search_chunks
from app.services.rag import answer_question
from app.core.config import settings

router = APIRouter(prefix="/api/chat", tags=["chat"])
class Ask(BaseModel):
    question: str
    conversation_id: uuid.UUID | None = None
    paper_ids: list[uuid.UUID] | None = None

@router.post("")
def ask(payload: Ask, db: Session = Depends(get_db)):
    question = payload.question.strip()
    if not question: raise HTTPException(422, "Question cannot be empty")
    conversation = db.get(Conversation, payload.conversation_id) if payload.conversation_id else Conversation(title=question[:100])
    if not conversation: raise HTTPException(404, "Conversation not found")
    if not payload.conversation_id: db.add(conversation); db.flush()
    recent = db.scalars(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at.desc()).limit(10)).all()
    history = [{"role": m.role, "content": m.content} for m in reversed(recent)]
    rows = search_chunks(db, embed([question])[0], settings.top_k, [str(x) for x in payload.paper_ids] if payload.paper_ids else None)
    refs = [{"id": str(c.id), "paper_id": str(p.id), "title": p.title, "page_start": c.page_start, "page_end": c.page_end, "content": c.content, "score": round(1-d, 4)} for c,p,d in rows]
    try: answer = answer_question(question, refs, history)
    except RuntimeError as exc: raise HTTPException(503, str(exc)) from exc
    conversation.updated_at = datetime.now(timezone.utc)
    db.add_all([Message(conversation_id=conversation.id, role="user", content=question), Message(conversation_id=conversation.id, role="assistant", content=answer, sources=refs)])
    db.commit()
    return {"conversation_id": str(conversation.id), "answer": answer, "sources": refs}

@router.get("/conversations")
def conversations(db: Session = Depends(get_db)):
    rows = db.scalars(select(Conversation).order_by(Conversation.updated_at.desc())).all()
    return [{"id": str(c.id), "title": c.title, "updated_at": c.updated_at} for c in rows]

@router.get("/conversations/{conversation_id}")
def conversation_detail(conversation_id: uuid.UUID, db: Session = Depends(get_db)):
    conversation = db.get(Conversation, conversation_id)
    if not conversation: raise HTTPException(404, "Conversation not found")
    messages = db.scalars(select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)).all()
    return {"id": str(conversation.id), "title": conversation.title, "messages": [{"role": m.role, "content": m.content, "sources": m.sources} for m in messages]}
