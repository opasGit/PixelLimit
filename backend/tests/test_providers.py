import json

from fastapi.testclient import TestClient

import storage
from main import app


def write_store(path):
    path.write_text(
        json.dumps(
            {
                "providers": {
                    "claude": {
                        "usagePercent": 45,
                        "limit": 1000,
                        "remaining": 550,
                        "resetTime": "2026-05-29T00:00:00Z",
                        "updatedAt": "2026-05-28T12:00:00Z",
                    },
                    "codex": {
                        "usagePercent": 82,
                        "limit": 500,
                        "remaining": 90,
                        "resetTime": "2026-05-29T00:00:00Z",
                        "updatedAt": "2026-05-28T11:30:00Z",
                    },
                    "gemini": {
                        "usagePercent": 12,
                        "limit": 2000,
                        "remaining": 1760,
                        "resetTime": None,
                        "updatedAt": "2026-05-28T10:00:00Z",
                    },
                }
            }
        )
    )


def test_update_provider_persists_usage_and_recalculates_status(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)
    with TestClient(app) as client:
        response = client.put("/providers/claude", json={"usagePercent": 90, "remaining": 100})

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == "claude"
    assert payload["usagePercent"] == 90
    assert payload["remaining"] == 100
    assert payload["status"] == "warning"

    persisted = json.loads(data_path.read_text())
    assert persisted["providers"]["claude"]["usagePercent"] == 90
    assert persisted["providers"]["claude"]["remaining"] == 100


def test_update_unknown_provider_returns_404(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)
    with TestClient(app) as client:
        response = client.put("/providers/unknown", json={"usagePercent": 20})

    assert response.status_code == 404
    assert response.json() == {"detail": "Provider 'unknown' not found"}


def test_update_rejects_invalid_usage_percent(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)
    with TestClient(app) as client:
        response = client.put("/providers/claude", json={"usagePercent": 101})

    assert response.status_code == 422


def test_update_rejects_remaining_greater_than_limit(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)
    with TestClient(app) as client:
        response = client.put("/providers/codex", json={"remaining": 600})

    assert response.status_code == 422
