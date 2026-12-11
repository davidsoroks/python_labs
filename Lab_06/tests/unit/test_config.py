"""YAML-конфігурація та змінні середовища."""

from pathlib import Path

import pytest

from book_catalog.config import load_config
from book_catalog.exceptions import ConfigurationError


def test_valid_configuration(config_path: Path) -> None:
    config = load_config(config_path)
    assert (config.processing.min_year, config.processing.max_year) == (1800, 2026)
    assert config.logging.level == "INFO"


def test_environment_overrides_level(
    config_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("BOOK_CATALOG_LOG_LEVEL", "debug")
    assert load_config(config_path).logging.level == "DEBUG"


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("min_year: 1800", "min_year: 2027", "діапазон"),
        ("min_year: 1800", "min_year: 1449", "діапазон"),
        ("min_year: 1800", "min_year: рік", "Структура"),
        ("skip_invalid: true", "skip_invalid: 'false'", "true або false"),
        ("level: INFO", "level: LOUD", "рівень"),
        ("schema_version: 1", "schema_version: 2", "версія"),
        ("backup: false", "copy: false", "backup"),
        ("books.csv", "absent.csv", "не знайдено"),
    ],
)
def test_invalid_configuration(
    config_path: Path, old: str, new: str, message: str
) -> None:
    text = config_path.read_text(encoding="utf-8")
    config_path.write_text(text.replace(old, new), encoding="utf-8")
    with pytest.raises(ConfigurationError, match=message):
        load_config(config_path)


@pytest.mark.parametrize("content", ["input: [", "- лише список"])
def test_malformed_yaml(tmp_path: Path, content: str) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_config(path)


def test_missing_or_unreadable_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="не знайдено"):
        load_config(tmp_path / "absent.yaml")
    binary = tmp_path / "binary.yaml"
    binary.write_bytes(b"\xff\xfe\xfa")
    with pytest.raises(ConfigurationError, match="прочитати"):
        load_config(binary)
