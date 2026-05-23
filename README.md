# KR5 FastAPI

Проект реализует:

- REST API для управления задачами;
- WebSocket-комнаты для обмена сообщениями;
- зависимости FastAPI и раздельные роутеры;
- Docker-запуск и интеграционные тесты.

## Структура

```text
app/
tests/
Dockerfile
docker-compose.yml
requirements.txt
README.md
```

## Локальный запуск

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска будут доступны:

- `GET /health`
- `GET /docs`

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

Примеры проверки:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Ожидаемый ответ для пустого списка задач:

```json
[]
```
