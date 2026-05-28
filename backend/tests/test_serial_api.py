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


def test_serial_push_returns_bytes_written(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)

    written = {}

    def fake_push(status):
        line = '{"providers":[],"ts":1785387600}\n'
        written["status"] = status
        written["line"] = line
        return len(line)

    monkeypatch.setattr("api.serial.push_status_to_serial", fake_push)

    with TestClient(app) as client:
        response = client.post("/serial/push")

    assert response.status_code == 200
    assert response.json() == {"pushed": True, "bytes": len(written["line"])}
    assert [provider.id for provider in written["status"].providers] == ["claude", "codex", "gemini"]


def test_serial_push_returns_503_when_port_unavailable(tmp_path, monkeypatch):
    data_path = tmp_path / "providers.json"
    write_store(data_path)
    monkeypatch.setattr(storage, "DATA_PATH", data_path)

    def fake_push(status):
        raise RuntimeError("Serial port not available")

    monkeypatch.setattr("api.serial.push_status_to_serial", fake_push)

    with TestClient(app) as client:
        response = client.post("/serial/push")

    assert response.status_code == 503
    assert response.json() == {"detail": "Serial port not available"}
