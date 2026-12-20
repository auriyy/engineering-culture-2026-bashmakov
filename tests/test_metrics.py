from fastapi.testclient import TestClient

from app.main import app
from app.metrics import RequestMetrics

client = TestClient(app)


def test_metrics_endpoint_returns_statistics():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "requests_total" in data
    assert "errors_total" in data
    assert "status_codes" in data
    assert "duration_ms_p95" in data


def test_metrics_count_requests():
    metrics = RequestMetrics()

    metrics.record(200, 10.0)
    metrics.record(201, 15.0)
    metrics.record(404, 5.0)
    metrics.record(422, 8.0)

    data = metrics.snapshot()

    assert data["requests_total"] == 4
    assert data["errors_total"] == 0
    assert data["status_codes"]["200"] == 1
    assert data["status_codes"]["404"] == 1


def test_metrics_count_server_errors():
    metrics = RequestMetrics()

    metrics.record(200, 10.0)
    metrics.record(500, 20.0)
    metrics.record(503, 30.0)

    data = metrics.snapshot()

    assert data["requests_total"] == 3
    assert data["errors_total"] == 2


def test_metrics_calculate_p95():
    metrics = RequestMetrics()

    for duration in range(1, 101):
        metrics.record(200, float(duration))

    assert metrics.snapshot()["duration_ms_p95"] == 95.0


def test_metrics_initial_state():
    metrics = RequestMetrics()

    data = metrics.snapshot()

    assert data["requests_total"] == 0
    assert data["errors_total"] == 0
    assert data["duration_ms_p95"] == 0.0
    assert data["status_codes"] == {}
