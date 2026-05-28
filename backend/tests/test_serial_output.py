from datetime import datetime, timezone

from models import Provider, SystemStatus
from serial_output import build_serial_message, encode_serial_line


def make_provider(provider_id, usage_percent, remaining, status):
    return Provider(
        id=provider_id,
        displayName=provider_id.upper(),
        usagePercent=usage_percent,
        limit=max(1000, remaining),
        remaining=remaining,
        resetTime=None,
        updatedAt=datetime(2026, 5, 28, 12, 0, tzinfo=timezone.utc),
        status=status,
    )


def test_build_serial_message_maps_status_short_codes():
    status = SystemStatus(
        providers=[
            make_provider("claude", 45, 550, "normal"),
            make_provider("codex", 82, 90, "warning"),
            make_provider("gemini", 97, 3, "critical"),
            make_provider("claude", 0, 0, "offline"),
        ],
        serverTime=datetime(2026, 5, 28, 13, 0, tzinfo=timezone.utc),
        connectionMode="serial",
    )

    message = build_serial_message(status)

    assert [provider.st for provider in message.providers] == ["N", "W", "C", "X"]
    assert [provider.pct for provider in message.providers] == [45, 82, 97, 0]
    assert [provider.rem for provider in message.providers] == [550, 90, 3, 0]
    assert message.ts == 1779973200


def test_encode_serial_line_outputs_compact_json_with_newline():
    status = SystemStatus(
        providers=[
            make_provider("claude", 45, 550, "normal"),
            make_provider("codex", 82, 90, "warning"),
            make_provider("gemini", 12, 1760, "normal"),
        ],
        serverTime=datetime(2026, 5, 28, 13, 0, tzinfo=timezone.utc),
        connectionMode="serial",
    )

    line = encode_serial_line(status)

    assert line == (
        '{"providers":[{"id":"claude","pct":45,"rem":550,"st":"N"},'
        '{"id":"codex","pct":82,"rem":90,"st":"W"},'
        '{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1779973200}\n'
    )
