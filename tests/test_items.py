
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_item_can_be_partially_updated():
    storage.clear()

    created = client.post(
        "/items",
        json={
            "title": "Стара назва",
            "description": "Початковий опис",
            "status": "new",
        },
    )
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"title": "Нова назва"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Нова назва"
    assert response.json()["description"] == "Початковий опис"
    assert response.json()["status"] == "new"


def test_item_status_can_be_updated():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Тестове звернення"},
    )
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"status": "in_progress"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_update_missing_item_returns_404():
    storage.clear()

    response = client.patch(
        "/items/999",
        json={"title": "Нова назва"},
    )

    assert response.status_code == 404
