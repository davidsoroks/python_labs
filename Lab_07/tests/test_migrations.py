from pathlib import Path

from sqlalchemy import inspect

from book_catalog import dbapi
from book_catalog.database import Base, make_engine
from book_catalog.migrate import downgrade, upgrade


def columns(path: Path) -> set[str]:
    with dbapi.connect(path) as connection:
        return {row[1] for row in connection.execute("PRAGMA table_info(books)")}


def test_isbn_migration_preserves_data(tmp_path: Path) -> None:
    path = tmp_path / "migration.db"
    url = f"sqlite:///{path.as_posix()}"
    upgrade(url, "0001")
    assert "isbn" not in columns(path)
    with dbapi.connect(path) as connection:
        dbapi.add_author_with_books(connection, "Автор", [("Книга", 2000, 100)])
    upgrade(url)
    assert "isbn" in columns(path)
    downgrade(url, "0001")
    assert "isbn" not in columns(path)
    with dbapi.connect(path) as connection:
        assert dbapi.find_by_author(connection, "Автор") == [("Книга", 2000, 100)]


def test_migrations_match_models(database: Path) -> None:
    engine = make_engine(f"sqlite:///{database.as_posix()}")
    inspector = inspect(engine)
    for table in Base.metadata.sorted_tables:
        actual = {column["name"] for column in inspector.get_columns(table.name)}
        assert actual == set(table.columns.keys())
    engine.dispose()
