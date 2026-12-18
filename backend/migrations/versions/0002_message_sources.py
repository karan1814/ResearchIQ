"""Persist retrieved source metadata with assistant messages."""
from alembic import op
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB

revision = "0002_message_sources"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("messages", Column("sources", JSONB(), nullable=True))

def downgrade():
    op.drop_column("messages", "sources")
