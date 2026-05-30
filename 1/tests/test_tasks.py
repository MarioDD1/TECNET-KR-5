import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import clear_storage


@pytest.fixture
def client():
    clear_storage()
    return TestClient(app)


def headers(user_id: int = 10) -> dict[str, str]:
    return {"X-User-Id": str(user_id)}


def create_task(client: TestClient, user_id: int = 10, **overrides):
    payload = {
        "title": "Prepare tests",
        "description": "Write integration tests",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers=headers(user_id))


def test_create_task(client):
    response = create_task(client)
    assert response.status_code == 201
    assert response.json()["owner_id"] == 10


def test_short_title_returns_422(client):
    response = create_task(client, title="ab")
    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")
    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    create_task(client, user_id=10, title="User 10 task")
    create_task(client, user_id=20, title="User 20 task")
    response = client.get("/tasks", headers=headers(10))
    assert [task["owner_id"] for task in response.json()] == [10]


def test_filter_by_status_and_min_priority(client):
    create_task(client, status="todo", priority=2)
    create_task(client, status="done", priority=5)
    create_task(client, status="done", priority=3)
    response = client.get("/tasks?status=done&min_priority=4", headers=headers())
    assert [task["priority"] for task in response.json()] == [5]


def test_update_status(client):
    task_id = create_task(client).json()["id"]
    response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=headers())
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_foreign_or_missing_task_returns_404(client):
    task_id = create_task(client, user_id=20).json()["id"]
    assert client.get(f"/tasks/{task_id}", headers=headers(10)).status_code == 404
    assert client.get("/tasks/999", headers=headers(10)).status_code == 404


def test_delete_task(client):
    task_id = create_task(client).json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=headers())
    assert response.status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=headers()).status_code == 404

