# Лабораторна робота № 9. Паралельність, багатопроцесність та оптимізація

Варіант 2 — система обліку книг.

Профілювання каталогу до 300 000 книг і порівняння послідовного коду, потоків,
процесів, NumPy та кешу.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Запуск

```powershell
python -m book_catalog.main        # можливості, Lock і кеш
python -m book_catalog.profiling   # cProfile і tracemalloc
python -m benchmarks.run           # повний набір замірів
```

Повний benchmark триває 5–15 хвилин залежно від комп'ютера. Результати
зберігаються в [benchmarks/results](benchmarks/results).

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

[Звіт](report/Lab_09_Sorokovskyi.pdf)
