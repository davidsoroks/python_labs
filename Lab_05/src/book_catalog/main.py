"""Точка входу: python -m book_catalog.main [config.yaml]."""

import logging
import sys
from pathlib import Path

from book_catalog.config import load_config
from book_catalog.exceptions import ApplicationError
from book_catalog.logging_config import configure_logging
from book_catalog.services import run_import

logger = logging.getLogger(__name__)


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "config.yaml")
    try:
        config = load_config(path)
        configure_logging(config.logging)
        statistics, exported = run_import(config)
    except ApplicationError as error:
        logger.error("Роботу зупинено: %s", error)
        raise SystemExit(1) from error
    logger.info(
        "Усього: %s, коректних: %s, некоректних: %s, експортовано: %s",
        statistics.total,
        statistics.valid,
        statistics.invalid,
        exported,
    )


if __name__ == "__main__":
    main()
