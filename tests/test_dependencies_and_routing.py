from tests.conftest import auth_headers, create_task


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=auth_headers(10))

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_x_user_id_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers=auth_headers(10))

    assert response.status_code == 403


def test_admin_gets_statistics_for_all_tasks(client):
    create_task(client, 10, title="Todo item", status="todo", priority=2)
    create_task(client, 10, title="In progress item", status="in_progress", priority=3)
    create_task(client, 11, title="Done item", status="done", priority=5)

    response = client.get("/admin/stats", headers=auth_headers(1, role="admin"))

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client):
    create_response = create_task(client, 11)

    response = client.delete(
        f"/tasks/{create_response.json()['id']}",
        headers=auth_headers(10),
    )

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    create_response = create_task(client, 11)

    response = client.delete(
        f"/admin/tasks/{create_response.json()['id']}",
        headers=auth_headers(1, role="admin"),
    )
    stats_response = client.get("/admin/stats", headers=auth_headers(1, role="admin"))

    assert response.status_code == 204
    assert stats_response.json()["total_tasks"] == 0


def test_openapi_routes_grouped_by_tags(client):
    response = client.get("/openapi.json")
    paths = response.json()["paths"]

    assert paths["/tasks"]["get"]["tags"] == ["tasks"]
    assert paths["/users/me"]["get"]["tags"] == ["users"]
    assert paths["/admin/stats"]["get"]["tags"] == ["admin"]
