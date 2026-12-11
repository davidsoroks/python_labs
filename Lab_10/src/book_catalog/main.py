"""Точка входу: міграції, демонстраційні дані та запуск сервера."""

import logging
from pathlib import Path

import uvicorn
from sqlalchemy.engine import make_url

from book_catalog.config import Settings, get_settings
from book_catalog.database import make_engine, make_session_factory
from book_catalog.logging_config import configure_logging
from book_catalog.migrate import upgrade
from book_catalog.services import LibraryService, NewBook

logger = logging.getLogger(__name__)

DEMO = {
    "Тарас Шевченко": [NewBook("Кобзар", 1840, 114)],
    "Іван Багряний": [
        NewBook("Тигролови", 1944, 304),
        NewBook("Сад Гетсиманський", 1950, 512),
    ],
    "Сергій Жадан": [
        NewBook("Ворошиловград", 2010, 448),
        NewBook("Інтернат", 2017, 336),
    ],
}


def prepare_database(settings: Settings) -> None:
    """Застосовує міграції та за потреби наповнює порожню базу."""
    url = make_url(settings.database_url)
    if url.get_backend_name() == "sqlite" and url.database:
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)
    upgrade(settings.database_url)
    # адресу бази виводимо без пароля
    logger.info("Database is ready: %s", url.render_as_string(hide_password=True))
    if not settings.seed_demo_data:
        return
    engine = make_engine(settings.database_url)
    service = LibraryService(make_session_factory(engine))
    if not service.list_authors():
        for author, books in DEMO.items():
            service.add_author_with_books(author, books)
        logger.info("Demo data added: %s books", service.count())
    engine.dispose()


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info("Starting %s (%s)", settings.app_name, settings.environment)
    prepare_database(settings)
    uvicorn.run(
        "book_catalog.api:app",
        host=settings.host,
        port=settings.port,
        log_config=None,  # uvicorn використовує спільний формат журналу
    )


if __name__ == "__main__":
    main()
