"""Початкова схема: authors і books."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "authors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.UniqueConstraint("name", name="uq_author_name"),
        sa.CheckConstraint("length(trim(name)) > 0", name="ck_author_name"),
    )
    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("pages", sa.Integer(), nullable=False),
        sa.Column(
            "author_id",
            sa.Integer(),
            sa.ForeignKey("authors.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.UniqueConstraint("author_id", "title", "year", name="uq_book_edition"),
        sa.CheckConstraint("length(trim(title)) > 0", name="ck_book_title"),
        sa.CheckConstraint("year BETWEEN 1450 AND 2100", name="ck_book_year"),
        sa.CheckConstraint("pages > 0", name="ck_book_pages"),
    )


def downgrade() -> None:
    op.drop_table("books")
    op.drop_table("authors")
