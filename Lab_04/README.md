# Лабораторна робота № 4. Професійне ООП та система типів Python

Варіант 2 — система обліку книг.

Об'єктна модель бібліотеки: автори, паперові та електронні книги, каталоги й
реєстр. Використано ABC, Protocol, Generic, TypedDict, dataclass, value objects
і впровадження залежностей.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Запуск

```powershell
python -m book_catalog.main
```

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

Приклад помилок, які знаходить mypy (команда навмисно завершується з помилкою):

```powershell
mypy experiments/type_errors.py
```

[Звіт](report/Lab_04_Sorokovskyi.pdf)
