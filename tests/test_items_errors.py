from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "title"]


def test_create_item_with_too_long_description_returns_422():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Test item", "description": "a" * 1001},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "description"]


def test_update_item_with_too_long_description_returns_422():
    storage.clear()

    created = client.post("/items", json={"title": "Test item"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"description": "a" * 1001},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "description"]


def test_create_item_with_max_description_length_returns_201():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Test item", "description": "a" * 1000},
    )

    assert response.status_code == 201
    assert response.json()["description"] == "a" * 1000
