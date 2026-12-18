"""Initial ResearchIQ schema."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table("users", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("email", sa.String(320), nullable=False, unique=True), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("research_papers", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("title", sa.String(500), nullable=False), sa.Column("original_filename", sa.String(255), nullable=False), sa.Column("file_path", sa.Text(), nullable=False), sa.Column("abstract", sa.Text()), sa.Column("authors", sa.Text()), sa.Column("publication_year", sa.Integer()), sa.Column("source", sa.String(500)), sa.Column("page_count", sa.Integer(), nullable=False, server_default="0"), sa.Column("processing_status", sa.String(20), nullable=False, server_default="uploaded"), sa.Column("error_message", sa.Text()), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("paper_chunks", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("paper_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("research_papers.id", ondelete="CASCADE"), nullable=False), sa.Column("chunk_index", sa.Integer(), nullable=False), sa.Column("content", sa.Text(), nullable=False), sa.Column("page_start", sa.Integer(), nullable=False), sa.Column("page_end", sa.Integer(), nullable=False), sa.Column("character_count", sa.Integer(), nullable=False), sa.Column("embedding", Vector(384), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.UniqueConstraint("paper_id", "chunk_index"))
    op.create_index("ix_paper_chunks_paper_id", "paper_chunks", ["paper_id"])
    op.create_index("ix_paper_chunks_embedding_hnsw", "paper_chunks", ["embedding"], postgresql_using="hnsw", postgresql_ops={"embedding": "vector_cosine_ops"})
    op.create_table("conversations", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("title", sa.String(300), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("messages", sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True), sa.Column("conversation_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False), sa.Column("role", sa.String(20), nullable=False), sa.Column("content", sa.Text(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_messages_conversation_id", "messages", ["conversation_id"])

def downgrade():
    op.drop_index("ix_messages_conversation_id", table_name="messages")
    op.drop_table("messages"); op.drop_table("conversations")
    op.drop_index("ix_paper_chunks_paper_id", table_name="paper_chunks")
    op.drop_index("ix_paper_chunks_embedding_hnsw", table_name="paper_chunks")
    op.drop_table("paper_chunks"); op.drop_table("research_papers"); op.drop_table("users")
