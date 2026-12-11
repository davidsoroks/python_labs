# Лабораторна робота № 3. Ітератори, генератори та потокова обробка даних

Варіант 2 — система обліку книг.

Лінивий конвеєр для CSV-каталогу книг:
читання → очищення → розбір → валідація → фільтрація → перетворення → агрегація.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Запуск

```powershell
python -m book_catalog.main          # демонстрація
python -m book_catalog.experiments   # eager і lazy, триває близько хвилини
```

Команди виконуються з каталогу `Lab_03`. Перший запуск створює
`data/books_100k.csv`, результат експорту записується в `output/zhadan.jsonl`.

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

[Звіт](report/Lab_03_Sorokovskyi.pdf)
