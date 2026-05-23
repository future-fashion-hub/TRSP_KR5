from tests.conftest import auth_headers, create_task


def test_create_task_success(client):
    response = create_task(client, 10)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Prepare tests",
        "description": "Write integration coverage",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_title_too_short(client):
    response = create_task(client, 10, title="No")

    assert response.status_code == 422


def test_create_task_requires_auth_header(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Prepare tests",
            "description": "Write integration coverage",
            "status": "todo",
            "priority": 4,
        },
    )

    assert response.status_code == 401


def test_create_task_invalid_user_id_returns_401(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Prepare tests",
            "description": "Write integration coverage",
            "status": "todo",
            "priority": 4,
        },
        headers={"X-User-Id": "not-an-int"},
    )

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    create_task(client, 10, title="Task A")
    create_task(client, 11, title="Task B")

    response = client.get("/tasks", headers=auth_headers(10))

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Task A"]


def test_task_filtering_by_status_and_priority(client):
    create_task(client, 10, title="Todo low", status="todo", priority=2)
    create_task(client, 10, title="Done high", status="done", priority=5)
    create_task(client, 10, title="Done low", status="done", priority=1)

    response = client.get(
        "/tasks",
        params={"status": "done", "min_priority": 3},
        headers=auth_headers(10),
    )

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Done high"]


def test_update_task_status_success(client):
    create_response = create_task(client, 10)

    response = client.patch(
        f"/tasks/{create_response.json()['id']}/status",
        json={"status": "done"},
        headers=auth_headers(10),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    create_response = create_task(client, 11)

    foreign_response = client.get(
        f"/tasks/{create_response.json()['id']}",
        headers=auth_headers(10),
    )
    missing_response = client.get("/tasks/999", headers=auth_headers(10))

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client):
    create_response = create_task(client, 10)

    delete_response = client.delete(
        f"/tasks/{create_response.json()['id']}",
        headers=auth_headers(10),
    )
    list_response = client.get("/tasks", headers=auth_headers(10))

    assert delete_response.status_code == 204
    assert list_response.json() == []


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "local"}
