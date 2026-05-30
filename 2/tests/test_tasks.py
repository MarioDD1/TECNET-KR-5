import os

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import clear_storage


@pytest.fixture
def client():
    clear_storage()
    return TestClient(app)


def test_health(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "docker")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "docker"}
    os.environ.pop("APP_ENV", None)


def test_empty_tasks(client):
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    assert response.json() == []

