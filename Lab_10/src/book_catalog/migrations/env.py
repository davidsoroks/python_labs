"""Середовище Alembic. Адресу бази передає book_catalog.migrate."""

from alembic import context

from book_catalog import models  # noqa: F401  (реєструє таблиці в Base.metadata)
from book_catalog.database import Base, make_engine


def run_migrations() -> None:
    engine = make_engine(context.config.attributes["database_url"])
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations()
