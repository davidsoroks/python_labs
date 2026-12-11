# Лабораторна робота № 2. Структури даних та функціональна декомпозиція

Варіант 2 — система обліку книг.

Обробка каталогу книг за допомогою `list`, `tuple`, `set`, `dict`, `Counter`,
`defaultdict` і `deque`, а також closures, decorators, `*args` і `**kwargs`.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Запуск

```powershell
python -m book_catalog.main        # демонстрація
python -m book_catalog.benchmark   # порівняння list, set і dict
```

Каталог у `data.py` можна змінити або створити більший через `generate_books()`.

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

[Звіт](report/Lab_02_Sorokovskyi.pdf)
