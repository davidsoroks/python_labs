"""ORM-моделі: один автор має багато книг."""

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from book_catalog.database import Base


class Author(Base):
    __tablename__ = "authors"
    __table_args__ = (
        UniqueConstraint("name", name="uq_author_name"),
        CheckConstraint("length(trim(name)) > 0", name="ck_author_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    books: Mapped[list["Book"]] = relationship(
        back_populates="author", cascade="all, delete-orphan", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"Author(id={self.id}, name={self.name!r})"


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        UniqueConstraint("author_id", "title", "year", name="uq_book_edition"),
        CheckConstraint("length(trim(title)) > 0", name="ck_book_title"),
        CheckConstraint("year BETWEEN 1450 AND 2100", name="ck_book_year"),
        CheckConstraint("pages > 0", name="ck_book_pages"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    year: Mapped[int] = mapped_column(index=True)
    pages: Mapped[int] = mapped_column(index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"))
    isbn: Mapped[str | None] = mapped_column(String(13), unique=True, index=True)
    author: Mapped[Author] = relationship(back_populates="books", lazy="joined")

    def __repr__(self) -> str:
        return f"Book(id={self.id}, title={self.title!r})"
