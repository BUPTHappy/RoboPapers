"""phase1 schema

Revision ID: 20260310_0001
Revises:
Create Date: 2026-03-10
"""

from alembic import op
from sqlalchemy.dialects import postgresql
import sqlalchemy as sa


revision = "20260310_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "papers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("arxiv_id", sa.String(length=20), nullable=False, unique=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("authors", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("abstract", sa.Text(), nullable=False),
        sa.Column("venue", sa.String(length=100), nullable=True),
        sa.Column("published_date", sa.Date(), nullable=True),
        sa.Column("url_arxiv", sa.String(length=255), nullable=True),
        sa.Column("url_pdf", sa.String(length=255), nullable=True),
        sa.Column("tags", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("citations", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("featured_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("idx_papers_featured_date", "papers", ["featured_date"], unique=False)
    op.create_index("idx_papers_score", "papers", ["score"], unique=False)
    op.create_index("idx_papers_tags", "papers", ["tags"], unique=False, postgresql_using="gin")

    op.create_table(
        "explanations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("paper_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("papers.id", ondelete="CASCADE"), nullable=False),
        sa.Column("tldr", sa.Text(), nullable=True),
        sa.Column("problem", sa.Text(), nullable=True),
        sa.Column("key_idea", sa.Text(), nullable=True),
        sa.Column("method", sa.Text(), nullable=True),
        sa.Column("experiments", sa.Text(), nullable=True),
        sa.Column("limitations", sa.Text(), nullable=True),
        sa.Column("why_it_matters", sa.Text(), nullable=True),
        sa.Column("model_used", sa.String(length=50), nullable=False, server_default="manual-phase1"),
        sa.Column("reviewed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.create_unique_constraint("uq_explanations_paper_id", "explanations", ["paper_id"])


def downgrade() -> None:
    op.drop_table("explanations")
    op.drop_index("idx_papers_tags", table_name="papers")
    op.drop_index("idx_papers_score", table_name="papers")
    op.drop_index("idx_papers_featured_date", table_name="papers")
    op.drop_table("papers")

