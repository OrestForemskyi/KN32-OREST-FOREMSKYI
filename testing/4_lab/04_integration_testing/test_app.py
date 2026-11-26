import json
import sqlite3

import pytest

from app import create_app


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    with sqlite3.connect(db_path) as connection:
        row = connection.execute("SELECT id, title FROM tasks").fetchone()
    assert row == (1, "Вивчити pytest")
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Вивчити pytest"}
    ]


def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Перше завдання",
        "Друге завдання",
    ]


def test_create_task_requires_title(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks").fetchall()
    assert rows == []
    assert not export_path.exists()


def test_tasks_are_returned_in_database_order(resources):
    client, db_path, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT id, title FROM tasks ORDER BY id"
        ).fetchall()

    assert rows == [(1, "Перше завдання"), (2, "Друге завдання")]


def test_empty_tasks_are_exported_after_last_task_is_deleted(resources):
    client, db_path, export_path = resources
    create_response = client.post("/tasks", json={"title": "Тимчасове завдання"})
    task_id = create_response.get_json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 204
    assert client.get("/tasks").status_code == 200
    assert client.get("/tasks").get_json() == []
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks").fetchall()
    assert rows == []
    assert json.loads(export_path.read_text(encoding="utf-8")) == []


def test_create_task_replaces_corrupted_json_export(resources):
    client, _, export_path = resources
    export_path.write_text("{invalid json", encoding="utf-8")

    response = client.post("/tasks", json={"title": "Відновлене завдання"})

    assert response.status_code == 201
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Відновлене завдання"}
    ]


def test_delete_task_updates_database_and_json_export(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    second_response = client.post("/tasks", json={"title": "Друге завдання"})
    second_task_id = second_response.get_json()["id"]

    response = client.delete("/tasks/1")

    assert response.status_code == 204
    assert client.get("/tasks").get_json() == [
        {"id": second_task_id, "title": "Друге завдання"}
    ]
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT id, title FROM tasks ORDER BY id"
        ).fetchall()
    assert rows == [(second_task_id, "Друге завдання")]
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": second_task_id, "title": "Друге завдання"}
    ]


def test_delete_missing_task_returns_404(resources):
    client, _, export_path = resources

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Завдання не знайдено"}
    assert not export_path.exists()