import json

from fastapi.testclient import TestClient

import storage
from main import app


def test_health_returns_ok():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}


def test_status_returns_three_providers_in_order(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    data_path.write_text(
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
    monkeypatch.setattr(storage, "DATA_PATH", data_path)
    with TestClient(app) as client:
        response = client.get("/status")

    assert response.status_code == 200
    payload = response.json()
    assert [provider["id"] for provider in payload["providers"]] == ["claude", "codex", "gemini"]
    assert [provider["status"] for provider in payload["providers"]] == ["normal", "warning", "normal"]
    assert payload["connectionMode"] == "wifi"
    assert "serverTime" in payload
