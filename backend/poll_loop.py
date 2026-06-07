"""Live tracker: every N seconds, refresh providers.json from local sources and
push the resulting status to the ESP32 over USB serial.

Claude uses the `claude-monitor` package to read Claude Code's local JSONL logs.
Codex reads ChatGPT's live wham/usage quota endpoint, with local rollout JSONL
events and SQLite thread state as fallbacks. Gemini stays whatever value is in
providers.json — edit it through the React dashboard or by hand.

Run:
    set PIXELLIMIT_SERIAL_PORT=COM3
    python poll_loop.py            # default plan=pro, interval=60s
    python poll_loop.py --plan max5 --interval 30
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging
import os
import sys
import time
from pathlib import Path

# Make sibling modules importable when run as a script.
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import json  # noqa: E402

import storage  # noqa: E402
from models import SerialMessage, SerialProvider, StoredProvider  # noqa: E402
from pollers.claude_poller import get_claude_snapshot  # noqa: E402
from pollers.codex_poller import DEFAULT_CODEX_SESSION_LIMIT, get_codex_snapshot  # noqa: E402
from pollers.gemini_poller import get_gemini_snapshot  # noqa: E402
from serial_output import (  # noqa: E402
    DEFAULT_BAUD_RATE,
    SERIAL_BAUD_ENV,
    SERIAL_PORT_ENV,
    STATUS_SHORT_CODES,
)
from status_rules import build_system_status  # noqa: E402

import serial  # noqa: E402


log = logging.getLogger("pixelimit.poll_loop")


def update_claude(plan: str, weekly_limit: int | None, session_limit: int | None,
                  use_p90: bool, cost_limit: float | None,
                  message_limit: int | None, metric: str,
                  pct_offset: int) -> dict:
    """Merge Claude snapshot into providers.json. Returns the snapshot dict."""
    snap = get_claude_snapshot(
        plan=plan,
        weekly_limit=weekly_limit,
        session_limit=session_limit,
        use_p90=use_p90,
        cost_limit=cost_limit,
        message_limit=message_limit,
        metric=metric,
    )
    # Quick-and-dirty bias to close the residual gap with Claude UI without
    # needing API access. Applied AFTER limit math so the underlying token /
    # cost / message numbers in the log stay honest.
    if pct_offset and snap.get("usagePercent", 0) > 0:
        snap["usagePercent"] = max(0, min(100, snap["usagePercent"] + pct_offset))
    store = storage.load_provider_store()
    store.providers["claude"] = StoredProvider(
        usagePercent=snap["usagePercent"],
        limit=snap["limit"],
        remaining=snap["remaining"],
        resetTime=snap["resetTime"],
        updatedAt=snap["updatedAt"],
    )
    storage.save_provider_store(store)
    return snap


def update_codex(
    session_limit: int | None = None,
    db_path: str | None = None,
    sessions_dir: str | None = None,
) -> dict:
    """Merge Codex usage into providers.json. Returns the snapshot dict."""
    snap = get_codex_snapshot(db_path=db_path, sessions_dir=sessions_dir, session_limit=session_limit)
    store = storage.load_provider_store()
    store.providers["codex"] = StoredProvider(
        usagePercent=snap["usagePercent"],
        limit=snap["limit"],
        remaining=snap["remaining"],
        resetTime=snap["resetTime"],
        updatedAt=snap["updatedAt"],
    )
    storage.save_provider_store(store)
    return snap


def update_gemini(
    model_name: str | None = None,
    cockpit_dir: str | None = None,
    limit_override: int | None = None,
) -> dict:
    """Merge Gemini usage into providers.json. Returns the snapshot dict."""
    snap = get_gemini_snapshot(model_name=model_name, cockpit_dir=cockpit_dir, limit_override=limit_override)
    store = storage.load_provider_store()
    store.providers["gemini"] = StoredProvider(
        usagePercent=snap["usagePercent"],
        limit=snap["limit"],
        remaining=snap["remaining"],
        resetTime=snap["resetTime"],
        updatedAt=snap["updatedAt"],
    )
    storage.save_provider_store(store)
    return snap


def _to_unix(value) -> int | None:
    if value is None:
        return None
    try:
        return int(value.timestamp())
    except Exception:
        return None


def build_serial_message(
    claude_snap: dict,
    codex_snap: dict | None = None,
    gemini_snap: dict | None = None,
) -> SerialMessage:
    """Build the wire payload from current providers.json + Claude snapshot extras."""
    store = storage.load_provider_store()
    status = build_system_status(store, connection_mode="serial")

    providers = []
    for p in status.providers:
        serial_p = SerialProvider(
            id=p.id,
            pct=p.usagePercent,
            rem=p.remaining,
            st=STATUS_SHORT_CODES[p.status],
        )
        if p.id == "claude":
            serial_p = serial_p.model_copy(update={
                "srst": _to_unix(claude_snap.get("resetTime")),
                "wpct": claude_snap.get("weeklyPercent"),
                "wrst": _to_unix(claude_snap.get("weeklyResetTime")),
                "mdl": claude_snap.get("model"),
                "cpct": claude_snap.get("contextPercent"),
            })
        if p.id == "codex" and codex_snap:
            serial_p = serial_p.model_copy(update={
                "srst": _to_unix(codex_snap.get("resetTime")),
                "wpct": codex_snap.get("weeklyPercent"),
                "wrst": _to_unix(codex_snap.get("weeklyResetTime")),
                "mdl": codex_snap.get("model"),
            })
        if p.id == "gemini" and gemini_snap:
            serial_p = serial_p.model_copy(update={
                "srst": _to_unix(gemini_snap.get("resetTime")),
                "wpct": gemini_snap.get("weeklyPercent"),
                "wrst": _to_unix(gemini_snap.get("weeklyResetTime")),
                "mdl": gemini_snap.get("model"),
            })
        providers.append(serial_p)

    return SerialMessage(providers=providers, ts=int(status.serverTime.timestamp()))


def push_to_device(
    claude_snap: dict,
    codex_snap: dict | None = None,
    gemini_snap: dict | None = None,
) -> int:
    """Encode and push the enriched serial message to the configured port."""
    port = os.getenv(SERIAL_PORT_ENV)
    if not port:
        raise RuntimeError("Serial port not available — set PIXELLIMIT_SERIAL_PORT")
    baud = int(os.getenv(SERIAL_BAUD_ENV, str(DEFAULT_BAUD_RATE)))

    message = build_serial_message(claude_snap, codex_snap, gemini_snap)
    # Drop null fields so the wire payload stays compact and existing senders match.
    payload = message.model_dump(mode="json", exclude_none=True)
    line = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")

    with serial.Serial(port=port, baudrate=baud, timeout=1) as port_handle:
        return port_handle.write(line)


def tick(plan: str, weekly_limit: int | None, session_limit: int | None,
         use_p90: bool, cost_limit: float | None, message_limit: int | None,
         metric: str, pct_offset: int, push: bool,
         codex_session_limit: int | None = None, codex_db_path: str | None = None,
         codex_sessions_dir: str | None = None,
         gemini_model: str | None = None, gemini_limit: int | None = None,
         gemini_cockpit: str | None = None) -> None:
    snap = update_claude(plan, weekly_limit, session_limit, use_p90,
                         cost_limit, message_limit, metric, pct_offset)
    codex_snap = update_codex(codex_session_limit, codex_db_path, codex_sessions_dir)
    gemini_snap = update_gemini(model_name=gemini_model, cockpit_dir=gemini_cockpit, limit_override=gemini_limit)

    log.info(
        "claude %d%% [%s wins] | tok %d/%d (%d%%) | $%.2f/$%.2f (%d%%) | msg %d/%d (%d%%) | model=%s | reset %s | week %d%%",
        snap["usagePercent"], snap.get("dominantMetric", "?"),
        snap.get("tokens", 0), snap.get("tokenLimit", 0), snap.get("tokenPercent", 0),
        snap.get("cost", 0), snap.get("costLimit", 0), snap.get("costPercent", 0),
        snap.get("messages", 0), snap.get("messageLimit", 0), snap.get("messagePercent", 0),
        snap.get("model", "—"),
        snap["resetTime"].strftime("%H:%M") if snap["resetTime"] else "—",
        snap.get("weeklyPercent", 0),
    )
    log.info(
        "codex display %d%% | 5h %s%% left (%s%% used) | ctx %s%% left | week %s%% left | tok %d | model=%s | reset %s | source=%s",
        codex_snap["usagePercent"],
        codex_snap.get("rateLimitLeftPercent", codex_snap["remaining"]),
        codex_snap.get("rateLimitUsedPercent", "—"),
        codex_snap.get("contextLeftPercent", "—"),
        codex_snap.get("weeklyPercent", "—"),
        codex_snap.get("tokens", 0),
        codex_snap.get("model") or "—",
        codex_snap["resetTime"].strftime("%H:%M") if codex_snap.get("resetTime") else "—",
        codex_snap.get("source", "unknown"),
    )
    log.info(
        "gemini display %d%% | rem %d/%d | model=%s | reset %s | source=%s",
        gemini_snap["usagePercent"],
        gemini_snap["remaining"],
        gemini_snap["limit"],
        gemini_snap.get("model") or "—",
        gemini_snap["resetTime"].strftime("%H:%M") if gemini_snap.get("resetTime") else "—",
        gemini_snap.get("source", "unknown"),
    )

    if not push:
        return
    try:
        n = push_to_device(snap, codex_snap, gemini_snap)
        log.info("pushed %d bytes to ESP32", n)
    except (RuntimeError, serial.SerialException, OSError) as e:
        log.warning("serial push failed (is ESP32 plugged in?): %s", e)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PixelLimit live tracker")
    parser.add_argument("--plan", default=os.getenv("CLAUDE_PLAN", "pro"),
                        choices=["pro", "team", "max5", "max20"],
                        help="Anthropic plan tier (default: pro). 'team' = 44k tokens/5hr.")
    parser.add_argument("--interval", type=int, default=int(os.getenv("POLL_INTERVAL_S", "60")),
                        help="Seconds between polls (default: 60)")
    parser.add_argument("--weekly-limit", type=int, default=None,
                        help="Override weekly token cap. Claude doesn't publish this; "
                             "defaults per plan are best-guess.")
    parser.add_argument("--session-limit", type=int, default=None,
                        help="Override 5-hour session token cap. Tune so the displayed "
                             "session pct roughly tracks Claude Code's UI.")
    parser.add_argument("--no-p90", action="store_true",
                        help="Disable claude-monitor's P90 dynamic limit calculator. "
                             "By default we use it — same logic as claude-monitor CLI.")
    parser.add_argument("--cost-limit", type=float, default=None,
                        help="Override 5-hour cost cap (USD).")
    parser.add_argument("--message-limit", type=int, default=None,
                        help="Override 5-hour message-count cap.")
    parser.add_argument("--metric", default="blend",
                        choices=["blend", "messages", "tokens", "cost", "max"],
                        help="Which metric drives the displayed session pct. "
                             "Default 'blend' = avg(cost, messages), best Claude UI match.")
    parser.add_argument("--pct-offset", type=int, default=0,
                        help="Constant added to session pct before pushing — closes "
                             "the residual gap with Claude UI (default: 2). Set 0 to disable.")
    parser.add_argument("--codex-session-limit", type=int, default=None,
                        help=f"Codex 5-hour token cap (default: env CODEX_SESSION_TOKEN_LIMIT "
                             f"or {DEFAULT_CODEX_SESSION_LIMIT}).")
    parser.add_argument("--codex-db", default=None,
                        help="Override Codex SQLite state DB path (default: ~/.codex/state_5.sqlite).")
    parser.add_argument("--codex-sessions", default=None,
                        help="Override Codex rollout sessions directory (default: ~/.codex/sessions).")
    parser.add_argument("--gemini-model", default=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-low"),
                        help="Gemini model name/ID to track (default: gemini-3.5-flash-low)")
    parser.add_argument("--gemini-limit", type=int, default=None,
                        help="Override Gemini limit count (default: 2000)")
    parser.add_argument("--gemini-cockpit", default=None,
                        help="Override Gemini cockpit directory path (default: ~/.antigravity_cockpit)")
    parser.add_argument("--once", action="store_true",
                        help="Run a single iteration and exit")
    parser.add_argument("--no-push", action="store_true",
                        help="Skip the serial push step (useful for dry-run testing)")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    from pollers.claude_poller import PLAN_TOKEN_LIMITS, PLAN_WEEKLY_TOKEN_LIMITS
    effective_session = args.session_limit or (
        "p90-dynamic" if not args.no_p90 else PLAN_TOKEN_LIMITS.get(args.plan)
    )
    effective_weekly = args.weekly_limit or PLAN_WEEKLY_TOKEN_LIMITS.get(args.plan)
    log.info(
        "PixelLimit tracker plan=%s session_limit=%s weekly_limit=%s interval=%ds push=%s port=%s",
        args.plan, effective_session, effective_weekly,
        args.interval, not args.no_push,
        os.getenv("PIXELLIMIT_SERIAL_PORT", "(unset)"),
    )

    use_p90 = not args.no_p90

    if args.once:
        tick(args.plan, args.weekly_limit, args.session_limit, use_p90,
             args.cost_limit, args.message_limit, args.metric, args.pct_offset,
             push=not args.no_push,
             codex_session_limit=args.codex_session_limit,
             codex_db_path=args.codex_db,
             codex_sessions_dir=args.codex_sessions,
             gemini_model=args.gemini_model,
             gemini_limit=args.gemini_limit,
             gemini_cockpit=args.gemini_cockpit)
        return 0

    while True:
        try:
            tick(args.plan, args.weekly_limit, args.session_limit, use_p90,
                 args.cost_limit, args.message_limit, args.metric, args.pct_offset,
                 push=not args.no_push,
                 codex_session_limit=args.codex_session_limit,
                 codex_db_path=args.codex_db,
                 codex_sessions_dir=args.codex_sessions,
                 gemini_model=args.gemini_model,
                 gemini_limit=args.gemini_limit,
                 gemini_cockpit=args.gemini_cockpit)
        except Exception as exc:  # keep the loop alive — Claude logs may be transiently locked
            log.exception("poll iteration failed: %s", exc)
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(0)
