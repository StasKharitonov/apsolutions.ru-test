# SearchAPI

Поисковик по текстам документов. Данные хранятся в SQLite, полнотекстовый поиск — в Elasticsearch.

## Требования

- Python 3.10+
- Docker и Docker Compose

## Быстрый старт (Docker)

```bash
docker compose up --build
```

После запуска:
- API: `http://127.0.0.1:5000`
- Elasticsearch: `http://127.0.0.1:9200`

При первом старте контейнер `web` автоматически:
1. ждёт готовности Elasticsearch;
2. применяет миграции;
3. загружает `posts.csv` в SQLite и индексирует документы в ES.

## Локальная разработка

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
docker compose up -d elasticsearch
flask db upgrade
flask load-documents posts.csv
hypercorn flask_app:app --bind 127.0.0.1:5000
```

## API

### Поиск

```bash
curl "http://127.0.0.1:5000/search?q=информации"
```

Возвращает до 20 документов со всеми полями БД, отсортированных по `created_date` (новые первыми).

### Удаление

```bash
curl -X DELETE http://127.0.0.1:5000/documents/1
```

Удаляет документ из SQLite и Elasticsearch.

## Тесты

Функциональные тесты (с моками Elasticsearch):

```bash
pytest
```

Интеграционные тесты с реальным Elasticsearch:

```bash
docker compose up -d elasticsearch
RUN_INTEGRATION_TESTS=1 pytest -m integration
```

Тесты в Docker:

```bash
docker compose run --rm web pytest
```

## Асинхронность

API-эндпоинты реализованы как `async def`:
- запросы к Elasticsearch — через `aiohttp` (асинхронный HTTP);
- операции с SQLite — через `asyncio.to_thread`.

Сервер запускается на Hypercorn, который поддерживает async views Flask.

## Документация API

Спецификация OpenAPI: [docs.json](docs.json)

## Переменные окружения

| Переменная | По умолчанию | Описание |
|---|---|---|
| `DATABASE_URL` | `sqlite:///db.sqlite3` | URI базы данных |
| `ELASTICSEARCH_URL` | `http://localhost:9200` | Адрес Elasticsearch |
| `ELASTICSEARCH_INDEX` | `documents` | Имя индекса |
| `RUN_INTEGRATION_TESTS` | — | `1` для интеграционных тестов |
