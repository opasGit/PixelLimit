from datetime import datetime, timezone

from models import ConnectionMode, Provider, ProviderId, ProviderStatus, ProviderStore, StoredProvider, SystemStatus


PROVIDER_ORDER: tuple[ProviderId, ...] = ("claude", "codex", "gemini")
DISPLAY_NAMES: dict[ProviderId, str] = {
    "claude": "CLAUDE",
    "codex": "CODEX",
    "gemini": "GEMINI",
}


def calculate_status(usage_percent: int | None) -> ProviderStatus:
    if usage_percent is None:
        return "offline"
    if usage_percent >= 95:
        return "critical"
    if usage_percent >= 80:
        return "warning"
    return "normal"


def calculate_remaining_status(remaining_percent: int | None) -> ProviderStatus:
    if remaining_percent is None:
        return "offline"
    if remaining_percent <= 10:
        return "critical"
    if remaining_percent <= 25:
        return "warning"
    return "normal"


def build_provider(provider_id: ProviderId, stored: StoredProvider) -> Provider:
    status = (
        calculate_remaining_status(stored.usagePercent)
        if provider_id == "codex"
        else calculate_status(stored.usagePercent)
    )
    return Provider(
        id=provider_id,
        displayName=DISPLAY_NAMES[provider_id],
        usagePercent=stored.usagePercent,
        limit=stored.limit,
        remaining=stored.remaining,
        resetTime=stored.resetTime,
        updatedAt=stored.updatedAt,
        status=status,
    )


def build_system_status(store: ProviderStore, connection_mode: ConnectionMode = "wifi") -> SystemStatus:
    providers = [
        build_provider(provider_id, store.providers[provider_id])
        for provider_id in PROVIDER_ORDER
        if provider_id in store.providers
    ]
    return SystemStatus(
        providers=providers,
        serverTime=datetime.now(timezone.utc),
        connectionMode=connection_mode,
    )
