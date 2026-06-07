"""Reads Claude Code's local usage logs and returns a usage snapshot for the
current 5-hour Anthropic session block. Powered by the `claude-monitor` package
(https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor), which already
knows how to walk the JSONL files and bucket them into rolling 5-hour windows.

This poller only needs the active block — we map its totalTokens / endTime onto
the PixelLimit Provider shape (usagePercent, limit, remaining, resetTime, status).
"""
from __future__ import annotations

import datetime as dt
from typing import Any, Dict, Optional

from claude_monitor.core.p90_calculator import P90Calculator
from claude_monitor.data.analysis import analyze_usage


# claude-monitor's P90 only handles tokens. We replicate its algorithm for cost
# and messages so the ESP32 mood reacts to whichever metric is closest to its
# limit — same approach as claude-monitor's CLI display, which is what Claude
# Code actually shows in the /usage panel (messages tends to dominate for Opus).
_COMMON_MESSAGE_LIMITS = [250, 500, 1000, 2000]
_COMMON_COST_LIMITS = [18.0, 35.0, 50.0, 140.0]

# Context window sizes per model. New models (Sonnet 4.x, Haiku 4.x, Opus 4.x)
# all use 200K. Older ones below — add entries when new models appear.
MODEL_CONTEXT_WINDOWS: Dict[str, int] = {
    "claude-opus-4-8": 200_000,
    "claude-opus-4-7": 200_000,
    "claude-sonnet-4-6": 200_000,
    "claude-sonnet-4-5": 200_000,
    "claude-haiku-4-5-20251001": 200_000,
    "claude-haiku-4-5": 200_000,
    "claude-3-5-sonnet-20241022": 200_000,
    "claude-3-5-haiku-20241022": 200_000,
    "claude-3-opus-20240229": 200_000,
}


def _p90_of_hits(values: list, common_limits: list, threshold: float = 0.95,
                 min_count: int = 3) -> Optional[float]:
    """Return P90 of values that "hit a limit" (>=threshold * any common limit).

    Returns None when there aren't enough qualifying past sessions, so the
    caller falls back to plan defaults. Override via --message-limit / --cost-limit
    on poll_loop when the defaults don't match Claude UI.
    """
    hits = [v for v in values if any(v >= threshold * lim for lim in common_limits)]
    if len(hits) < min_count:
        return None
    hits.sort()
    idx = max(0, int(len(hits) * 0.9) - 1)
    return hits[idx]


# Fallback token limits per 5-hour session window. Used only when the P90
# calculator can't yet derive a personalized limit (e.g., very fresh install
# or no past sessions hit a recognized Claude cap).
#
# When `--use-p90` is set (default for `team`), we instead use
# `P90Calculator.calculate_p90_limit(blocks)` which mirrors claude-monitor's
# CLI display: it inspects past sessions where usage hit common Claude limits
# and takes the 90th percentile token count as the user's effective limit.
# Override at runtime with `python poll_loop.py --session-limit N`.
PLAN_TOKEN_LIMITS: Dict[str, int] = {
    "pro": 19_000,
    "team": 121_441,   # fallback only when P90 has no data
    "max5": 88_000,
    "max20": 220_000,
}

# Rolling-7-day "all models" token cap. Claude doesn't publish these; values
# below are tuned so the % roughly matches Claude Code's /usage display.
# Override via --weekly-limit on poll_loop.
PLAN_WEEKLY_TOKEN_LIMITS: Dict[str, int] = {
    "pro": 500_000,
    "team": 3_325_695,  # calibrated against Claude Code UI (20% at 654,672 totalTokens)
    "max5": 2_000_000,
    "max20": 6_000_000,
}


def _status_for(pct: int) -> str:
    if pct >= 90:
        return "critical"
    if pct >= 70:
        return "warning"
    return "normal"


def _parse_dt(value: Any) -> Optional[dt.datetime]:
    if isinstance(value, str):
        try:
            return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if isinstance(value, dt.datetime):
        return value
    return None


_p90_calculator = P90Calculator()

# Fallback per-plan limits for cost ($) and messages (count) when there isn't
# enough past history for P90. Same data as claude-monitor's PLAN_LIMITS.
PLAN_COST_LIMITS: Dict[str, float] = {
    "pro": 18.0, "team": 50.0, "max5": 35.0, "max20": 140.0,
}
PLAN_MESSAGE_LIMITS: Dict[str, int] = {
    "pro": 250, "team": 225, "max5": 1000, "max20": 2000,
}


def get_claude_snapshot(
    plan: str = "pro",
    weekly_limit: Optional[int] = None,
    session_limit: Optional[int] = None,
    use_p90: bool = True,
    cost_limit: Optional[float] = None,
    message_limit: Optional[int] = None,
    metric: str = "messages",
) -> Dict[str, Any]:
    """Return current Claude usage as a dict matching StoredProvider fields,
    plus extra session/weekly metadata used by the ESP32 Stats screen.

    Returns an "offline" snapshot if claude-monitor finds no active block (no
    Claude Code activity in the current 5-hour window).
    """
    if weekly_limit is None:
        weekly_limit = PLAN_WEEKLY_TOKEN_LIMITS.get(plan.lower(), PLAN_WEEKLY_TOKEN_LIMITS["pro"])

    # Pull a 7-day window so we can compute weekly totals in the same call.
    data = analyze_usage(hours_back=24 * 7)
    blocks = data.get("blocks", [])
    active = [b for b in blocks if b.get("isActive")]

    # Resolve token limit. Priority: explicit override → P90 from history → fallback.
    if session_limit is not None:
        token_lim = session_limit
        token_lim_src = "override"
    elif use_p90:
        p90 = _p90_calculator.calculate_p90_limit(blocks)
        if p90 and p90 > 0:
            token_lim = p90
            token_lim_src = "p90"
        else:
            token_lim = PLAN_TOKEN_LIMITS.get(plan.lower(), PLAN_TOKEN_LIMITS["pro"])
            token_lim_src = "plan-fallback"
    else:
        token_lim = PLAN_TOKEN_LIMITS.get(plan.lower(), PLAN_TOKEN_LIMITS["pro"])
        token_lim_src = "plan"

    # Resolve cost + message limits the same way — P90 over past sessions that
    # hit common limits, falling back to plan defaults when history is thin.
    historical = [b for b in blocks if not b.get("isGap") and not b.get("isActive")]

    if cost_limit is not None:
        cost_lim = cost_limit
    elif use_p90:
        cost_lim = (
            _p90_of_hits([float(b.get("costUSD", 0)) for b in historical], _COMMON_COST_LIMITS)
            or PLAN_COST_LIMITS.get(plan.lower(), PLAN_COST_LIMITS["pro"])
        )
    else:
        cost_lim = PLAN_COST_LIMITS.get(plan.lower(), PLAN_COST_LIMITS["pro"])

    if message_limit is not None:
        msg_lim = message_limit
    elif use_p90:
        p90_msgs = _p90_of_hits(
            [int(b.get("sentMessagesCount", 0)) for b in historical],
            _COMMON_MESSAGE_LIMITS,
        )
        msg_lim = int(p90_msgs) if p90_msgs else PLAN_MESSAGE_LIMITS.get(plan.lower(), PLAN_MESSAGE_LIMITS["pro"])
    else:
        msg_lim = PLAN_MESSAGE_LIMITS.get(plan.lower(), PLAN_MESSAGE_LIMITS["pro"])

    now = dt.datetime.now(dt.timezone.utc)

    # Weekly = sum of real session blocks in the last 168h. Skip "gap" blocks
    # (idle stretches claude-monitor inserts between real sessions).
    weekly_tokens = sum(
        int(b.get("totalTokens", 0)) for b in blocks if not b.get("isGap")
    )
    weekly_pct = (
        min(100, int(round(weekly_tokens * 100 / weekly_limit)))
        if weekly_limit > 0 else 0
    )
    # Weekly window rolls forward — best estimate is "first block in window + 7d".
    weekly_reset: Optional[dt.datetime] = None
    real_blocks = [b for b in blocks if not b.get("isGap")]
    if real_blocks:
        first_start = _parse_dt(real_blocks[0].get("startTime"))
        if first_start is not None:
            weekly_reset = first_start + dt.timedelta(days=7)

    if not active:
        return {
            "usagePercent": 0,
            "limit": token_lim,
            "remaining": token_lim,
            "resetTime": None,
            "updatedAt": now,
            "status": "offline",
            "limitSource": token_lim_src,
            "dominantMetric": "tokens",
            "tokens": 0, "tokenLimit": token_lim, "tokenPercent": 0,
            "cost": 0.0, "costLimit": cost_lim, "costPercent": 0,
            "messages": 0, "messageLimit": msg_lim, "messagePercent": 0,
            "model": None,
            "contextPercent": None,
            "weeklyPercent": weekly_pct,
            "weeklyLimit": weekly_limit,
            "weeklyTokens": weekly_tokens,
            "weeklyResetTime": weekly_reset,
        }

    block = active[0]
    # `totalTokens` is input + output (cache reads/writes are billed separately
    # and don't count toward the 5-hour usage cap in the same way).
    tokens = int(block.get("totalTokens", 0))
    cost = float(block.get("costUSD", 0))
    messages = int(block.get("sentMessagesCount", 0))

    # Context window % — how full is the active conversation's context right now.
    # Computed from the last JSONL entry: input + cacheCreate + cacheRead = all
    # tokens currently in the context. Divide by the model's known window size.
    context_pct: Optional[int] = None
    entries = block.get("entries", [])
    if entries:
        last = entries[-1]
        last_model = last.get("model") or (model if 'model' in dir() else None)
        ctx_window = MODEL_CONTEXT_WINDOWS.get(last_model or "", 200_000)
        ctx_tokens = (
            int(last.get("inputTokens", 0))
            + int(last.get("cacheCreationTokens", 0))
            + int(last.get("cacheReadInputTokens", 0))
        )
        if ctx_tokens > 0:
            context_pct = min(100, int(round(ctx_tokens * 100 / ctx_window)))

    token_pct = min(100, int(round(tokens * 100 / token_lim))) if token_lim > 0 else 0
    cost_pct = min(100, int(round(cost * 100 / cost_lim))) if cost_lim > 0 else 0
    msg_pct = min(100, int(round(messages * 100 / msg_lim))) if msg_lim > 0 else 0

    # `metric` decides which percentage drives the ESP32 display:
    #   "messages" — matches Claude UI late in a session (high message count).
    #   "tokens"   — claude-monitor CLI default; usually the lowest of the three.
    #   "cost"     — matches Claude UI early (Opus-heavy bursts spike cost first).
    #   "max"      — whichever metric is closest to its limit (safest warning).
    #   "blend"    — average of cost + messages (default). Empirically the closest
    #                approximation to Claude UI across both ends of a session,
    #                since Claude's private formula weights both.
    all_metrics = {"tokens": token_pct, "cost": cost_pct, "messages": msg_pct}
    if metric == "max":
        dominant_metric, pct = max(all_metrics.items(), key=lambda x: x[1])
    elif metric == "blend":
        dominant_metric = "blend"
        # Weighted: cost tends to lead Claude UI, messages lags — 60/40 empirically closer.
        pct = int(round(cost_pct * 0.6 + msg_pct * 0.4))
    elif metric in all_metrics:
        dominant_metric = metric
        pct = all_metrics[metric]
    else:
        dominant_metric = "blend"
        pct = (cost_pct + msg_pct) // 2

    # `remaining` and `limit` stay token-based for backward compatibility with
    # ESP32 firmware (rem field). Mood / display use usagePercent only.
    remaining = max(0, token_lim - tokens)
    reset_time = _parse_dt(block.get("endTime"))

    # Active model — pick the most-used model in this block (usually a single one).
    model: Optional[str] = None
    per_model = block.get("perModelStats", {})
    if per_model:
        model = max(per_model.items(), key=lambda kv: kv[1].get("input_tokens", 0) + kv[1].get("output_tokens", 0))[0]

    return {
        "usagePercent": pct,
        "limit": token_lim,
        "remaining": remaining,
        "resetTime": reset_time,
        "updatedAt": now,
        "status": _status_for(pct),
        "limitSource": token_lim_src,
        "dominantMetric": dominant_metric,
        "tokens": tokens, "tokenLimit": token_lim, "tokenPercent": token_pct,
        "cost": cost, "costLimit": cost_lim, "costPercent": cost_pct,
        "messages": messages, "messageLimit": msg_lim, "messagePercent": msg_pct,
        "model": model,
        "contextPercent": context_pct,
        "weeklyPercent": weekly_pct,
        "weeklyLimit": weekly_limit,
        "weeklyTokens": weekly_tokens,
        "weeklyResetTime": weekly_reset,
    }


if __name__ == "__main__":
    import json
    import sys

    plan_arg = sys.argv[1] if len(sys.argv) > 1 else "pro"
    snap = get_claude_snapshot(plan=plan_arg)
    print(json.dumps(snap, indent=2, default=str))
