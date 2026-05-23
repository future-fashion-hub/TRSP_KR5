import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import room_manager, task_storage


@pytest.fixture(autouse=True)
def reset_state():
    task_storage.reset()
    room_manager.reset()
    yield
    task_storage.reset()
    room_manager.reset()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(user_id: int, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}


def create_task(client, user_id: int, **overrides):
    payload = {
        "title": "Prepare tests",
        "description": "Write integration coverage",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers=auth_headers(user_id))
