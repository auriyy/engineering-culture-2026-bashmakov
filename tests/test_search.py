import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def sample_items():
    storage.clear()
    for title, status in [
        ("Збій мережі", "done"),
        ("Збій пошти", "new"),
        ("Повторний ЗБІЙ", "done"),
        ("Доступ", "done"),
    ]:
        payload = {"title": title, "status": status, "description": "Лише опис"}
        assert client.post("/items", json=payload).status_code == 201
    yield
    storage.clear()


def titles(**params):
    response = client.get("/items", params=params)
    assert response.status_code == 200
    return [item["title"] for item in response.json()]


def test_search_case_insensitive_substring():
    assert titles(q="бІй") == ["Збій мережі", "Збій пошти", "Повторний ЗБІЙ"]


def test_search_with_status_and_sort():
    assert titles(q="збій", status="done", sort="-created_at") == [
        "Повторний ЗБІЙ",
        "Збій мережі",
    ]


def test_empty_query_preserves_response():
    original = client.get("/items")
    empty = client.get("/items", params={"q": ""})
    assert original.status_code == empty.status_code == 200
    assert len(original.json()) == 4
    assert empty.json() == original.json()


def test_search_ignores_description():
    assert titles(q="Лише опис") == []
