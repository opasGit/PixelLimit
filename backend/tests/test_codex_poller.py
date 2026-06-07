import sqlite3
import json
from datetime import datetime, timezone

from pollers.codex_poller import get_codex_snapshot


def make_codex_db(path):
    con = sqlite3.connect(path)
    con.execute(
        """
        create table threads (
            id text primary key,
            updated_at integer not null,
            model_provider text not null,
            model text,
            tokens_used integer not null
        )
        """
    )
    return con


def test_codex_snapshot_sums_openai_threads_in_current_five_hour_window(tmp_path):
    db_path = tmp_path / "state.sqlite"
    con = make_codex_db(db_path)
    now = datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc)
    con.executemany(
        "insert into threads values (?, ?, ?, ?, ?)",
        [
            ("current", int(datetime(2026, 6, 1, 4, 0, tzinfo=timezone.utc).timestamp()), "openai", "gpt-5.5", 600),
            ("older", int(datetime(2026, 5, 31, 22, 59, tzinfo=timezone.utc).timestamp()), "openai", "gpt-5.5", 900),
            ("other", int(datetime(2026, 6, 1, 4, 10, tzinfo=timezone.utc).timestamp()), "anthropic", "claude", 500),
        ],
    )
    con.commit()

    snap = get_codex_snapshot(
        db_path=db_path,
        sessions_dir=tmp_path / "missing-sessions",
        cockpit_accounts_dir=tmp_path / "missing-cockpit",
        now=now,
        session_limit=1000,
        use_live=False,
    )

    assert snap["tokens"] == 600
    assert snap["usagePercent"] == 60
    assert snap["limit"] == 1000
    assert snap["remaining"] == 400
    assert snap["resetTime"] == datetime(2026, 6, 1, 9, 0, tzinfo=timezone.utc)
    assert snap["model"] == "gpt-5.5"


def test_codex_snapshot_prefers_codex_rate_limit_left_value_over_thread_tokens(tmp_path):
    db_path = tmp_path / "state.sqlite"
    con = make_codex_db(db_path)
    now = datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc)
    con.execute(
        "insert into threads values (?, ?, ?, ?, ?)",
        ("current", int(datetime(2026, 6, 1, 4, 0, tzinfo=timezone.utc).timestamp()), "openai", "gpt-5.5", 2_000_000),
    )
    con.commit()
    sessions_dir = tmp_path / "sessions"
    rollout = sessions_dir / "2026" / "06" / "01" / "rollout-test.jsonl"
    rollout.parent.mkdir(parents=True)
    rollout.write_text(
        json.dumps(
            {
                "timestamp": "2026-06-01T04:13:46.520Z",
                "payload": {
                    "type": "token_count",
                    "info": {
                        "total_token_usage": {"total_tokens": 3_322_189},
                        "last_token_usage": {"total_tokens": 113_025},
                        "model_context_window": 258_400,
                    },
                    "rate_limits": {
                        "limit_id": "codex",
                        "primary": {"used_percent": 20.0, "window_minutes": 300, "resets_at": 1780304427},
                        "secondary": {"used_percent": 3.0, "window_minutes": 10080, "resets_at": 1780891227},
                    },
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )

    snap = get_codex_snapshot(
        db_path=db_path,
        sessions_dir=sessions_dir,
        cockpit_accounts_dir=tmp_path / "missing-cockpit",
        now=now,
        session_limit=1000,
        use_live=False,
    )

    assert snap["usagePercent"] == 80
    assert snap["limit"] == 100
    assert snap["remaining"] == 80
    assert snap["rateLimitUsedPercent"] == 20
    assert snap["rateLimitLeftPercent"] == 80
    assert snap["resetTime"] == datetime.fromtimestamp(1780304427, timezone.utc)
    assert snap["weeklyPercent"] == 97
    assert snap["weeklyUsedPercent"] == 3
    assert snap["weeklyLeftPercent"] == 97
    assert snap["weeklyResetTime"] == datetime.fromtimestamp(1780891227, timezone.utc)
    assert snap["tokens"] == 3_322_189
    assert snap["contextPercent"] == 44
    assert snap["model"] == "gpt-5.5"


def test_codex_snapshot_can_use_context_left_as_display_percent(tmp_path, monkeypatch):
    sessions_dir = tmp_path / "sessions"
    rollout = sessions_dir / "2026" / "06" / "01" / "rollout-test.jsonl"
    rollout.parent.mkdir(parents=True)
    rollout.write_text(
        json.dumps(
            {
                "timestamp": "2026-06-01T04:13:46.520Z",
                "payload": {
                    "type": "token_count",
                    "info": {
                        "total_token_usage": {"total_tokens": 3_322_189},
                        "last_token_usage": {"total_tokens": 80_104},
                        "model_context_window": 258_400,
                    },
                    "rate_limits": {
                        "limit_id": "codex",
                        "primary": {"used_percent": 20.0, "window_minutes": 300, "resets_at": 1780304427},
                    },
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("CODEX_DISPLAY_PERCENT", "context_left")

    snap = get_codex_snapshot(
        db_path=tmp_path / "missing.sqlite",
        sessions_dir=sessions_dir,
        cockpit_accounts_dir=tmp_path / "missing-cockpit",
        now=datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc),
        use_live=False,
    )

    assert snap["usagePercent"] == 69
    assert snap["contextPercent"] == 31
    assert snap["contextLeftPercent"] == 69


def test_codex_snapshot_returns_zero_when_database_is_missing(tmp_path):
    now = datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc)

    snap = get_codex_snapshot(
        db_path=tmp_path / "missing.sqlite",
        sessions_dir=tmp_path / "missing-sessions",
        cockpit_accounts_dir=tmp_path / "missing-cockpit",
        now=now,
        session_limit=1000,
        use_live=False,
    )

    assert snap["tokens"] == 0
    assert snap["usagePercent"] == 0
    assert snap["remaining"] == 1000
    assert snap["resetTime"] is None


def test_codex_snapshot_prefers_live_wham_usage_remaining_percent(tmp_path):
    now = datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc)
    live_usage = {
        "plan_type": "team",
        "rate_limit": {
            "primary_window": {
                "used_percent": 46,
                "limit_window_seconds": 18000,
                "reset_at": 1780304427,
            },
            "secondary_window": {
                "used_percent": 5,
                "limit_window_seconds": 604800,
                "reset_after_seconds": 3600,
            },
        },
    }

    snap = get_codex_snapshot(
        db_path=tmp_path / "missing.sqlite",
        sessions_dir=tmp_path / "missing-sessions",
        cockpit_accounts_dir=tmp_path / "missing-cockpit",
        now=now,
        usage_payload=live_usage,
    )

    assert snap["source"] == "wham"
    assert snap["usagePercent"] == 54
    assert snap["limit"] == 100
    assert snap["remaining"] == 54
    assert snap["rateLimitUsedPercent"] == 46
    assert snap["rateLimitLeftPercent"] == 54
    assert snap["weeklyPercent"] == 95
    assert snap["weeklyUsedPercent"] == 5
    assert snap["weeklyLeftPercent"] == 95
    assert snap["resetTime"] == datetime.fromtimestamp(1780304427, timezone.utc)
    assert snap["weeklyResetTime"] == datetime(2026, 6, 1, 5, 30, tzinfo=timezone.utc)


def test_codex_snapshot_prefers_matching_recent_cockpit_cache(tmp_path):
    now = datetime.fromtimestamp(1780288650, timezone.utc)
    auth_path = tmp_path / "auth.json"
    auth_path.write_text(
        json.dumps({"tokens": {"account_id": "83b70742-294e-41e1-b7c7-48fd0703beef"}}),
        encoding="utf-8",
    )
    cockpit_dir = tmp_path / "cockpit" / "codex_accounts"
    cockpit_dir.mkdir(parents=True)
    (cockpit_dir / "matching.json").write_text(
        json.dumps(
            {
                "email": "toeycraftman.t@gmail.com",
                "account_id": "83b70742-294e-41e1-b7c7-48fd0703beef",
                "usage_updated_at": 1780288618,
                "quota": {
                    "hourly_percentage": 27,
                    "hourly_reset_time": 1780304427,
                    "weekly_percentage": 89,
                    "weekly_reset_time": 1780891227,
                },
            }
        ),
        encoding="utf-8",
    )
    (cockpit_dir / "other.json").write_text(
        json.dumps(
            {
                "email": "opasgt@gmail.com",
                "account_id": "feaa2a92-d192-4d06-bde5-c7f254f9beef",
                "usage_updated_at": 1780288605,
                "quota": {"hourly_percentage": 99, "weekly_percentage": 100},
            }
        ),
        encoding="utf-8",
    )

    snap = get_codex_snapshot(
        db_path=tmp_path / "missing.sqlite",
        sessions_dir=tmp_path / "missing-sessions",
        auth_path=auth_path,
        cockpit_accounts_dir=cockpit_dir,
        now=now,
        usage_payload={
            "rate_limit": {
                "primary_window": {"used_percent": 76},
                "secondary_window": {"used_percent": 12},
            }
        },
    )

    assert snap["source"] == "cockpit_cache"
    assert snap["usagePercent"] == 27
    assert snap["remaining"] == 27
    assert snap["rateLimitLeftPercent"] == 27
    assert snap["weeklyPercent"] == 89
    assert snap["weeklyLeftPercent"] == 89
    assert snap["resetTime"] == datetime.fromtimestamp(1780304427, timezone.utc)
    assert snap["weeklyResetTime"] == datetime.fromtimestamp(1780891227, timezone.utc)
