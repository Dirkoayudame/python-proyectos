from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import api


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    api.DB_PATH = tmp_path / "test_tasks.db"
    api.JWT_SECRET = "test-secret"
    api._bootstrap_db()
    return TestClient(api.app)


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def register_and_login(client: TestClient, username: str = "demo", password: str = "123456") -> str:
    register = client.post("/auth/register", json={"username": username, "password": password})
    assert register.status_code == 201
    login = client.post("/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200
    return login.json()["access_token"]


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_register_login_and_crud(client: TestClient) -> None:
    token = register_and_login(client)

    create = client.post(
        "/tasks",
        json={
            "title": "Preparar demo",
            "description": "Subir al portafolio",
            "priority": "Alta",
            "due_date": "2026-02-28",
        },
        headers=auth_headers(token),
    )
    assert create.status_code == 201
    task_id = create.json()["id"]

    listed = client.get("/tasks", headers=auth_headers(token))
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["title"] == "Preparar demo"

    updated = client.put(
        f"/tasks/{task_id}",
        json={"status": "Completada", "clear_due_date": True},
        headers=auth_headers(token),
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "Completada"
    assert updated.json()["due_date"] is None

    deleted = client.delete(f"/tasks/{task_id}", headers=auth_headers(token))
    assert deleted.status_code == 204

    empty = client.get("/tasks", headers=auth_headers(token))
    assert empty.status_code == 200
    assert empty.json() == []


def test_auth_required(client: TestClient) -> None:
    response = client.get("/tasks")
    assert response.status_code == 401


def test_tasks_are_scoped_by_user(client: TestClient) -> None:
    token_a = register_and_login(client, username="user_a")
    token_b = register_and_login(client, username="user_b")

    created = client.post(
        "/tasks",
        json={"title": "Tarea privada", "description": "x", "priority": "Media"},
        headers=auth_headers(token_a),
    )
    assert created.status_code == 201
    task_id = created.json()["id"]

    not_found = client.delete(f"/tasks/{task_id}", headers=auth_headers(token_b))
    assert not_found.status_code == 404

    list_b = client.get("/tasks", headers=auth_headers(token_b))
    assert list_b.status_code == 200
    assert list_b.json() == []


def test_reject_empty_title_after_strip(client: TestClient) -> None:
    token = register_and_login(client, username="spaces")

    response = client.post(
        "/tasks",
        json={"title": "   ", "description": "", "priority": "Baja"},
        headers=auth_headers(token),
    )
    assert response.status_code == 422
