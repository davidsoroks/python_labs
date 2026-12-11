# Лабораторна робота № 5. Обробка помилок, файли та серіалізація

Варіант 2 — система обліку книг.

Імпорт каталогу книг із CSV, JSON, JSON Lines або YAML, перевірка кожного запису
та атомарний експорт у JSON.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Запуск

```powershell
python -m book_catalog.main                # налаштування з config.yaml
python -m book_catalog.main my.yaml        # інший файл налаштувань
python -m book_catalog.experiments         # п'ять експериментів
```

| Результат | Файл |
|---|---|
| Коректні книги | `output/books.json` |
| Некоректні записи | `output/invalid_records.csv` |
| Журнал | `logs/application.log` |

## Налаштування

`processing.skip_invalid: true` пропускає некоректні записи (tolerant mode),
`false` зупиняє імпорт на першому з них (strict mode). Рівень журналу можна
змінити через змінну середовища `BOOK_CATALOG_LOG_LEVEL`.

ISBN у прикладі синтетичні: контрольна сума правильна, але це не справжні видання.

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

[Звіт](report/Lab_05_Sorokovskyi.pdf)
