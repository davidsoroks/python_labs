# Лабораторна робота № 8. Мережеве та асинхронне програмування. REST API

Варіант 2 — система обліку книг.

REST API каталогу книг на FastAPI та асинхронний клієнт на HTTPX.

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

Сервер застосує міграції, додасть демонстраційні книги та відкриє
<http://127.0.0.1:8000/docs>.

Паралельні запити до запущеного сервера виконуються в іншому терміналі:

```powershell
python -m book_catalog.demo
```

## Endpoints

| Метод | Шлях | Дія |
|---|---|---|
| GET | `/books` | Список: `author`, `title`, `year_from`, `year_to`, `sort`, `descending`, `limit`, `offset` |
| GET | `/books/{book_id}` | Одна книга |
| POST | `/books` | Додати книгу |
| PATCH | `/books/{book_id}` | Змінити книгу |
| DELETE | `/books/{book_id}` | Видалити книгу |
| GET | `/books/statistics` | Кількість, середній обсяг, найбільша книга |
| GET, POST | `/authors` | Список авторів, додавання |
| GET | `/authors/{author_id}/books` | Книги автора |
| POST | `/authors/batch` | Книги декількох авторів паралельно |

## Перевірка

```powershell
pytest
ruff check src tests
mypy src tests
```

[Звіт](report/Lab_08_Sorokovskyi.pdf)
