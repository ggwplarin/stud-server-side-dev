# Итоговое приложение блога (lab6_0)

Простой блог на чистом Python с MVC-подходом, Active Record и комментариями к статьям.

## Запуск через `uv`

В каталоге `lab6_0/`:

```sh
uv init --package .
uv run python -m app.web.server
```

Сервер стартует на `http://localhost:8000`.

## Основные маршруты

- `/` и `/articles` — список статей.
- `/articles/<id>` — просмотр статьи с комментариями.
- `/articles/<id>/edit` — редактирование статьи (GET/POST).
- `/articles/<id>/comments` (POST) — добавление комментария.
- `/comments/<id>/edit` (GET/POST) — редактирование комментария.

## Структура БД

Таблицы создаются автоматически при первом запуске:

- `users(id, nickname)`
- `articles(id, author_id, name, text, created_at)`
- `comments(id, author_id, article_id, text, created_at)`
