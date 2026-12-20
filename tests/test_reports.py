import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_storage():
    storage.clear()
    yield
    storage.clear()


def test_summary_counts_statuses():
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    response = client.get("/reports/summary")

    assert response.status_code == 200
    assert response.json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    first = client.post("/items", json={"title": "Перший запис"})
    second = client.post("/items", json={"title": "Другий запис"})

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")

    rows = list(csv.DictReader(io.StringIO(response.text)))

    assert len(rows) == 2
    assert {row["title"] for row in rows} == {"Перший запис", "Другий запис"}


def test_export_empty_storage(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.text.strip() == "id,title,status,created_at"


def test_export_rejects_custom_filename(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = client.get(
        "/reports/export.csv",
        params={"filename": "other.csv"},
    )

    assert response.status_code == 422
    assert not (tmp_path / "exports" / "other.csv").exists()


def test_export_stays_inside_export_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    outside_file = tmp_path / "outside.csv"

    response = client.get(
        "/reports/export.csv",
        params={"filename": str(outside_file)},
    )

    assert not outside_file.exists()
    assert response.status_code == 422


def test_export_creates_local_copy(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = client.get("/reports/export.csv")

    assert response.status_code == 200

    export_file = tmp_path / "exports" / "items.csv"

    assert export_file.is_file()
    assert export_file.read_bytes() == response.content
