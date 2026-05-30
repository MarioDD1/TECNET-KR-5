import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    storage.clear()
    return TestClient(app)


def headers(user_id: int = 10, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}


def create_task(client: TestClient, user_id: int = 10, role: str = "user", **overrides):
    payload = {
        "title": "Prepare modular app",
        "description": None,
        "status": "todo",
        "priority": 3,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers=headers(user_id, role))


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=headers(10, "user"))
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_user_id_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_cannot_open_admin_stats(client):
    response = client.get("/admin/stats", headers=headers(10, "user"))
    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    create_task(client, user_id=10, status="todo")
    create_task(client, user_id=20, status="done")
    create_task(client, user_id=30, status="done")
    response = client.get("/admin/stats", headers=headers(1, "admin"))
    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 0, "done": 2},
    }


def test_user_cannot_delete_foreign_task_via_tasks(client):
    task_id = create_task(client, user_id=20).json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=headers(10, "user"))
    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    task_id = create_task(client, user_id=20).json()["id"]
    response = client.delete(f"/admin/tasks/{task_id}", headers=headers(1, "admin"))
    assert response.status_code == 204
    assert storage.get(task_id) is None


def test_swagger_tags_group_routes(client):
    schema = client.get("/openapi.json").json()
    assert schema["paths"]["/tasks"]["get"]["tags"] == ["tasks"]
    assert schema["paths"]["/users/me"]["get"]["tags"] == ["users"]
    assert schema["paths"]["/admin/stats"]["get"]["tags"] == ["admin"]

