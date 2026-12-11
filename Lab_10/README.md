# Book Catalog

REST API для обліку книг. Лабораторна робота № 10, варіант 2.

Система зберігає авторів і книги, шукає їх за автором, назвою та роком видання,
визначає найбільшу книгу й середню кількість сторінок.

## Вимоги

Python 3.11 або новіший. Для запуску в контейнері — Docker.

## Встановлення

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

## Налаштування

Значення беруться зі змінних середовища, а якщо їх немає — з файлу `.env`:

```powershell
Copy-Item .env.example .env
```

| Змінна | Типове значення | Призначення |
|---|---|---|
| `ENVIRONMENT` | `development` | `development`, `test` або `production` |
| `DATABASE_URL` | `sqlite:///data/books.db` | Адреса бази даних |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `HOST` | `127.0.0.1` | Адреса сервера |
| `PORT` | `8000` | Порт сервера |
| `SEED_DEMO_DATA` | `false` | Додати демонстраційні книги до порожньої бази |

Файл `.env` не зберігається в Git. Застосунок не потребує паролів і ключів.

## Запуск

```powershell
book-catalog
```

Міграції бази застосовуються автоматично. Документація API:
<http://127.0.0.1:8000/docs>, перевірка стану: <http://127.0.0.1:8000/health>.

## API

| Метод | Шлях | Дія |
|---|---|---|
| GET | `/health` | Стан застосунку й бази |
| GET, POST | `/books` | Список із фільтрами, додавання |
| GET, PATCH, DELETE | `/books/{book_id}` | Одна книга |
| GET | `/books/statistics` | Кількість, середній обсяг, найбільша книга |
| GET, POST | `/authors` | Список авторів, додавання |
| GET | `/authors/{author_id}/books` | Книги автора |
| POST | `/authors/batch` | Книги декількох авторів паралельно |

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/books?author=жадан&year_from=2015"
```

## Перевірка коду

```powershell
ruff check .
ruff format --check .
mypy src tests
pytest --cov
```

## Збирання пакета

```powershell
python -m build
```

У каталозі `dist` з'являться wheel і sdist.

## Docker

```powershell
docker build -t book-catalog:1.0.0 .
docker run --rm -p 8000:8000 -e SEED_DEMO_DATA=true -v book_data:/app/data book-catalog:1.0.0
```

або `docker compose up --build`. База лежить у volume `book_data`, тому дані
зберігаються після видалення контейнера.

## Структура

```text
src/book_catalog/
├── api.py            endpoints
├── schemas.py        Pydantic schemas
├── services.py       бізнес-логіка
├── repositories.py   запити до бази
├── uow.py            транзакції
├── models.py         ORM-моделі
├── migrations/       міграції Alembic
├── client.py         асинхронний HTTP-клієнт
├── config.py         налаштування
└── main.py           запуск
```

## CI

GitHub Actions виконує ruff, mypy, pytest на Python 3.11–3.13, збирає пакет і
Docker image та перевіряє `/health` у контейнері:
[ci.yml](../.github/workflows/ci.yml).

[Історія змін](CHANGELOG.md) · [Звіт](report/Lab_10_Sorokovskyi.pdf)
