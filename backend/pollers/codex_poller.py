"""Reads Codex desktop usage and returns recent quota status.

Codex quota display is sourced from ChatGPT's live wham/usage endpoint when an
auth token is available. Local rollout JSONL events and SQLite state are kept as
fallbacks for offline/dev setups.
"""
from __future__ import annotations

import base64
import json
import os
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


DEFAULT_CODEX_SESSION_LIMIT = 1_000_000
CODEX_SESSION_LIMIT_ENV = "CODEX_SESSION_TOKEN_LIMIT"
CODEX_STATE_DB_ENV = "CODEX_STATE_DB"
CODEX_SESSIONS_DIR_ENV = "CODEX_SESSIONS_DIR"
CODEX_DISPLAY_PERCENT_ENV = "CODEX_DISPLAY_PERCENT"
CODEX_AUTH_JSON_ENV = "CODEX_AUTH_JSON"
CODEX_USAGE_URL_ENV = "CODEX_USAGE_URL"
CODEX_COCKPIT_ACCOUNTS_DIR_ENV = "CODEX_COCKPIT_ACCOUNTS_DIR"
CODEX_COCKPIT_CACHE_MAX_AGE_ENV = "CODEX_COCKPIT_CACHE_MAX_AGE_SECONDS"
DEFAULT_CODEX_USAGE_URL = "https://chatgpt.com/backend-api/wham/usage"
DEFAULT_COCKPIT_CACHE_MAX_AGE_SECONDS = 10 * 60
SESSION_WINDOW = timedelta(hours=5)


def default_db_path() -> Path:
    return Path.home() / ".codex" / "state_5.sqlite"


def default_sessions_dir() -> Path:
    return Path.home() / ".codex" / "sessions"


def default_auth_path() -> Path:
    return Path.home() / ".codex" / "auth.json"


def default_cockpit_accounts_dir() -> Path:
    return Path.home() / ".antigravity_cockpit" / "codex_accounts"


def _session_limit(value: int | None = None) -> int:
    if value is not None:
        return max(1, value)
    raw = os.getenv(CODEX_SESSION_LIMIT_ENV)
    if raw:
        try:
            return max(1, int(raw))
        except ValueError:
            pass
    return DEFAULT_CODEX_SESSION_LIMIT


def _cockpit_cache_max_age() -> int:
    raw = os.getenv(CODEX_COCKPIT_CACHE_MAX_AGE_ENV)
    if raw:
        try:
            return max(0, int(raw))
        except ValueError:
            pass
    return DEFAULT_COCKPIT_CACHE_MAX_AGE_SECONDS


def _empty_snapshot(now: datetime, limit: int) -> dict[str, Any]:
    return {
        "usagePercent": 0,
        "limit": limit,
        "remaining": limit,
        "resetTime": None,
        "updatedAt": now,
        "tokens": 0,
        "model": None,
        "weeklyPercent": None,
        "weeklyResetTime": None,
        "weeklyUsedPercent": None,
        "weeklyLeftPercent": None,
        "contextPercent": None,
        "source": "empty",
    }


def _to_datetime(unix_seconds: int | float | None) -> datetime | None:
    if unix_seconds is None:
        return None
    try:
        return datetime.fromtimestamp(int(unix_seconds), timezone.utc)
    except (OSError, OverflowError, TypeError, ValueError):
        return None


def _to_datetime_from_window(window: dict[str, Any], now: datetime) -> datetime | None:
    reset_at = _to_datetime(window.get("reset_at") or window.get("resets_at"))
    if reset_at:
        return reset_at
    try:
        reset_after = int(window.get("reset_after_seconds"))
    except (TypeError, ValueError):
        return None
    if reset_after < 0:
        return None
    return now + timedelta(seconds=reset_after)


def _clamped_percent(value: Any, default: int = 0) -> int:
    try:
        return max(0, min(100, round(float(value))))
    except (TypeError, ValueError):
        return default


def _jwt_payload(token: str | None) -> dict[str, Any]:
    if not token:
        return {}
    parts = token.split(".")
    if len(parts) < 2:
        return {}
    payload = parts[1]
    padding = "=" * (-len(payload) % 4)
    try:
        decoded = base64.urlsafe_b64decode((payload + padding).encode("ascii"))
        data = json.loads(decoded.decode("utf-8"))
    except (ValueError, OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _extract_chatgpt_account_id(auth: dict[str, Any]) -> str | None:
    tokens = auth.get("tokens") or {}
    account_id = tokens.get("account_id") or auth.get("account_id")
    if account_id:
        return str(account_id)

    payload = _jwt_payload(tokens.get("access_token"))
    auth_claim = payload.get("https://api.openai.com/auth")
    if isinstance(auth_claim, dict):
        account_id = auth_claim.get("chatgpt_account_id") or auth_claim.get("account_id")
        if account_id:
            return str(account_id)
    for key in ("chatgpt_account_id", "account_id"):
        if payload.get(key):
            return str(payload[key])
    return None


def _read_codex_auth(auth_path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(auth_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _fetch_live_usage(auth_path: Path, usage_url: str, timeout: float = 10.0) -> dict[str, Any] | None:
    auth = _read_codex_auth(auth_path)
    if not auth:
        return None
    tokens = auth.get("tokens") or {}
    access_token = tokens.get("access_token")
    if not access_token:
        return None

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
    }
    account_id = _extract_chatgpt_account_id(auth)
    if account_id:
        headers["ChatGPT-Account-Id"] = account_id

    request = urllib.request.Request(usage_url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _latest_rate_limit_event(sessions_dir: Path) -> dict[str, Any] | None:
    if not sessions_dir.exists():
        return None

    latest: tuple[str, dict[str, Any]] | None = None
    for path in sessions_dir.rglob("rollout-*.jsonl"):
        try:
            with path.open("r", encoding="utf-8") as file:
                for line in file:
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    payload = event.get("payload") or {}
                    rate_limits = payload.get("rate_limits") or {}
                    if payload.get("type") != "token_count" or rate_limits.get("limit_id") != "codex":
                        continue
                    if not rate_limits.get("primary"):
                        continue
                    timestamp = event.get("timestamp") or ""
                    if latest is None or timestamp > latest[0]:
                        latest = (timestamp, payload)
        except OSError:
            continue
    return latest[1] if latest else None


def _display_percent(
    rate_limit_used: int,
    rate_limit_left: int,
    context_used: int | None,
    context_left: int | None,
) -> int:
    metric = os.getenv(CODEX_DISPLAY_PERCENT_ENV, "primary_left").strip().lower().replace("-", "_")
    if metric == "primary_used":
        return rate_limit_used
    if metric == "context_used" and context_used is not None:
        return context_used
    if metric == "context_left" and context_left is not None:
        return context_left
    return rate_limit_left


def _snapshot_from_wham_usage(
    usage: dict[str, Any],
    now: datetime,
    fallback: dict[str, Any],
) -> dict[str, Any] | None:
    rate_limit = usage.get("rate_limit") or {}
    primary = rate_limit.get("primary_window") or {}
    secondary = rate_limit.get("secondary_window") or {}
    if not primary and not secondary:
        return None

    primary_used = _clamped_percent(primary.get("used_percent"))
    primary_left = max(0, 100 - primary_used)
    weekly_used = _clamped_percent(secondary.get("used_percent")) if secondary else None
    weekly_left = max(0, 100 - weekly_used) if weekly_used is not None else None

    usage_percent = _display_percent(
        primary_used,
        primary_left,
        fallback.get("contextPercent"),
        fallback.get("contextLeftPercent"),
    )

    return {
        "usagePercent": usage_percent,
        "limit": 100,
        "remaining": primary_left,
        "resetTime": _to_datetime_from_window(primary, now),
        "updatedAt": now,
        "tokens": fallback.get("tokens", 0),
        "model": fallback.get("model"),
        "planType": usage.get("plan_type"),
        "rateLimitUsedPercent": primary_used,
        "rateLimitLeftPercent": primary_left,
        "weeklyPercent": weekly_left,
        "weeklyUsedPercent": weekly_used,
        "weeklyLeftPercent": weekly_left,
        "weeklyResetTime": _to_datetime_from_window(secondary, now) if secondary else None,
        "contextPercent": fallback.get("contextPercent"),
        "contextLeftPercent": fallback.get("contextLeftPercent"),
        "source": "wham",
    }


def _snapshot_from_cockpit_account(
    account: dict[str, Any],
    now: datetime,
    fallback: dict[str, Any],
) -> dict[str, Any] | None:
    quota = account.get("quota") or {}
    if not quota:
        return None
    hourly_left = _clamped_percent(quota.get("hourly_percentage"), default=-1)
    if hourly_left < 0:
        return None
    weekly_left = (
        _clamped_percent(quota.get("weekly_percentage"))
        if quota.get("weekly_percentage") is not None
        else None
    )
    hourly_used = max(0, 100 - hourly_left)
    weekly_used = max(0, 100 - weekly_left) if weekly_left is not None else None
    usage_percent = _display_percent(
        hourly_used,
        hourly_left,
        fallback.get("contextPercent"),
        fallback.get("contextLeftPercent"),
    )

    return {
        "usagePercent": usage_percent,
        "limit": 100,
        "remaining": hourly_left,
        "resetTime": _to_datetime(quota.get("hourly_reset_time")),
        "updatedAt": now,
        "tokens": fallback.get("tokens", 0),
        "model": fallback.get("model"),
        "planType": account.get("plan_type"),
        "rateLimitUsedPercent": hourly_used,
        "rateLimitLeftPercent": hourly_left,
        "weeklyPercent": weekly_left,
        "weeklyUsedPercent": weekly_used,
        "weeklyLeftPercent": weekly_left,
        "weeklyResetTime": _to_datetime(quota.get("weekly_reset_time")),
        "contextPercent": fallback.get("contextPercent"),
        "contextLeftPercent": fallback.get("contextLeftPercent"),
        "source": "cockpit_cache",
    }


def _account_id_from_record(record: dict[str, Any]) -> str | None:
    tokens = record.get("tokens") or {}
    account_id = record.get("account_id") or tokens.get("account_id")
    return str(account_id) if account_id else None


def _latest_cockpit_cache(
    accounts_dir: Path,
    auth: dict[str, Any] | None,
    now: datetime,
) -> dict[str, Any] | None:
    if not accounts_dir.exists():
        return None
    expected_account_id = _extract_chatgpt_account_id(auth) if auth else None
    max_age = _cockpit_cache_max_age()
    latest: tuple[int, dict[str, Any]] | None = None
    for path in accounts_dir.glob("*.json"):
        if path.name.endswith(".bak"):
            continue
        try:
            account = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(account, dict) or not (account.get("quota") or {}):
            continue
        account_id = _account_id_from_record(account)
        if expected_account_id and account_id != expected_account_id:
            continue
        try:
            updated_at = int(account.get("usage_updated_at") or 0)
        except (TypeError, ValueError):
            updated_at = 0
        if max_age and updated_at:
            age = int(now.timestamp()) - updated_at
            if age > max_age:
                continue
        if latest is None or updated_at > latest[0]:
            latest = (updated_at, account)
    return latest[1] if latest else None


def get_codex_snapshot(
    db_path: Path | str | None = None,
    sessions_dir: Path | str | None = None,
    auth_path: Path | str | None = None,
    cockpit_accounts_dir: Path | str | None = None,
    usage_url: str | None = None,
    now: datetime | None = None,
    session_limit: int | None = None,
    use_live: bool = True,
    usage_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    limit = _session_limit(session_limit)
    path = Path(db_path or os.getenv(CODEX_STATE_DB_ENV) or default_db_path())
    sessions_path = Path(sessions_dir or os.getenv(CODEX_SESSIONS_DIR_ENV) or default_sessions_dir())
    auth_file = Path(auth_path or os.getenv(CODEX_AUTH_JSON_ENV) or default_auth_path())
    cockpit_path = Path(
        cockpit_accounts_dir
        or os.getenv(CODEX_COCKPIT_ACCOUNTS_DIR_ENV)
        or default_cockpit_accounts_dir()
    )
    live_url = usage_url or os.getenv(CODEX_USAGE_URL_ENV) or DEFAULT_CODEX_USAGE_URL
    auth = _read_codex_auth(auth_file)

    model = None
    fallback = _empty_snapshot(now, limit)
    cutoff = int((now - SESSION_WINDOW).timestamp())
    if path.exists():
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            rows = con.execute(
                """
                select updated_at, tokens_used, model
                from threads
                where model_provider = 'openai'
                  and updated_at >= ?
                  and tokens_used > 0
                order by updated_at asc
                """,
                (cutoff,),
            ).fetchall()
            tokens = sum(int(row[1] or 0) for row in rows)
            usage_percent = min(100, round(tokens * 100 / limit))
            model = next((row[2] for row in reversed(rows) if row[2]), None)
            fallback = {
                "usagePercent": usage_percent,
                "limit": limit,
                "remaining": max(0, limit - tokens),
                "resetTime": (
                    datetime.fromtimestamp(int(rows[0][0]), timezone.utc) + SESSION_WINDOW
                    if rows
                    else None
                ),
                "updatedAt": now,
                "tokens": tokens,
                "model": model,
                "weeklyPercent": None,
                "weeklyResetTime": None,
                "weeklyUsedPercent": None,
                "weeklyLeftPercent": None,
                "contextPercent": None,
                "source": "sqlite",
            }
        except sqlite3.Error:
            pass

    event = _latest_rate_limit_event(sessions_path)
    local_snapshot = fallback
    if event:
        rate_limits = event["rate_limits"]
        primary = rate_limits["primary"]
        secondary = rate_limits.get("secondary") or {}
        info = event.get("info") or {}
        total_usage = info.get("total_token_usage") or {}
        last_usage = info.get("last_token_usage") or {}
        tokens = int(total_usage.get("total_tokens") or fallback.get("tokens") or 0)
        context_tokens = int(last_usage.get("total_tokens") or 0)
        context_window = int(info.get("model_context_window") or 0)
        context_percent = min(100, round(context_tokens * 100 / context_window)) if context_window else None
        rate_limit_used_percent = _clamped_percent(primary.get("used_percent"))
        rate_limit_left_percent = max(0, 100 - rate_limit_used_percent)
        context_left_percent = max(0, 100 - context_percent) if context_percent is not None else None
        weekly_used_percent = _clamped_percent(secondary.get("used_percent")) if secondary else None
        weekly_left_percent = max(0, 100 - weekly_used_percent) if weekly_used_percent is not None else None
        usage_percent = _display_percent(
            rate_limit_used_percent,
            rate_limit_left_percent,
            context_percent,
            context_left_percent,
        )
        local_snapshot = {
            "usagePercent": usage_percent,
            "limit": 100,
            "remaining": rate_limit_left_percent,
            "resetTime": _to_datetime(primary.get("resets_at")),
            "updatedAt": now,
            "tokens": tokens,
            "model": model or fallback.get("model"),
            "rateLimitUsedPercent": rate_limit_used_percent,
            "rateLimitLeftPercent": rate_limit_left_percent,
            "weeklyPercent": weekly_left_percent,
            "weeklyUsedPercent": weekly_used_percent,
            "weeklyLeftPercent": weekly_left_percent,
            "weeklyResetTime": _to_datetime(secondary.get("resets_at")),
            "contextPercent": context_percent,
            "contextLeftPercent": context_left_percent,
            "source": "rollout",
        }

    cockpit_cache = _latest_cockpit_cache(cockpit_path, auth, now)
    if cockpit_cache:
        cockpit_snapshot = _snapshot_from_cockpit_account(cockpit_cache, now, local_snapshot)
        if cockpit_snapshot:
            return cockpit_snapshot

    live_payload = usage_payload
    if live_payload is None and use_live:
        live_payload = _fetch_live_usage(auth_file, live_url)
    if live_payload:
        live_snapshot = _snapshot_from_wham_usage(live_payload, now, local_snapshot)
        if live_snapshot:
            return live_snapshot
    return local_snapshot
