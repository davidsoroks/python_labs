"""Індекси для фільтра за роком і пошуку найбільшої книги."""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("ix_books_year", "books", ["year"])
    op.create_index("ix_books_pages", "books", ["pages"])


def downgrade() -> None:
    op.drop_index("ix_books_pages", table_name="books")
    op.drop_index("ix_books_year", table_name="books")
