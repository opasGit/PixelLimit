from datetime import datetime, timezone

from models import ProviderStore, StoredProvider
from status_rules import build_system_status, calculate_status


def test_calculates_status_thresholds():
    assert calculate_status(None) == "offline"
    assert calculate_status(0) == "normal"
    assert calculate_status(79) == "normal"
    assert calculate_status(80) == "warning"
    assert calculate_status(94) == "warning"
    assert calculate_status(95) == "critical"
    assert calculate_status(100) == "critical"


def test_codex_status_uses_remaining_percent_thresholds():
    updated_at = datetime(2026, 5, 28, 12, 0, tzinfo=timezone.utc)
    store = ProviderStore(
        providers={
            "codex": StoredProvider(usagePercent=18, limit=100, remaining=18, updatedAt=updated_at),
        }
    )

    status = build_system_status(store, connection_mode="serial")

    assert status.providers[0].status == "warning"


def test_builds_system_status_in_provider_order():
    updated_at = datetime(2026, 5, 28, 12, 0, tzinfo=timezone.utc)
    store = ProviderStore(
        providers={
            "gemini": StoredProvider(usagePercent=12, limit=2000, remaining=1760, updatedAt=updated_at),
            "claude": StoredProvider(usagePercent=45, limit=1000, remaining=550, updatedAt=updated_at),
            "codex": StoredProvider(usagePercent=82, limit=500, remaining=90, updatedAt=updated_at),
        }
    )

    status = build_system_status(store, connection_mode="serial")

    assert [provider.id for provider in status.providers] == ["claude", "codex", "gemini"]
    assert [provider.displayName for provider in status.providers] == ["CLAUDE", "CODEX", "GEMINI"]
    assert [provider.status for provider in status.providers] == ["normal", "normal", "normal"]
    assert status.connectionMode == "serial"
