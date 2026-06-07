"""Calibration helper: enter the % you see in Claude Code's /usage panel,
this script reads the current usage and suggests session-limit / message-limit /
weekly-limit values that make poll_loop.py match.

The metric we tune depends on which one Claude UI is showing — typically
`messages` for chat use of Opus. tune.py picks the right one for you based on
the active block + your `--metric` flag.

Usage:
    python tune.py 89                 # session 89% (uses default metric=messages)
    python tune.py 89 22              # session 89%, weekly 22%
    python tune.py 89 22 --apply      # rewrite defaults in claude_poller.py
    python tune.py 89 --metric tokens # tune the token limit instead
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from claude_monitor.data.analysis import analyze_usage  # noqa: E402


POLLER_PATH = HERE / "pollers" / "claude_poller.py"


def current_metrics() -> dict:
    """Returns {tokens, cost, messages, weekly_tokens} for the active block."""
    r = analyze_usage(hours_back=168)
    blocks = r.get("blocks", [])
    active = [b for b in blocks if b.get("isActive")]
    if not active:
        return {"tokens": 0, "cost": 0.0, "messages": 0, "weekly_tokens": 0}
    b = active[0]
    return {
        "tokens": int(b.get("totalTokens", 0)),
        "cost": float(b.get("costUSD", 0)),
        "messages": int(b.get("sentMessagesCount", 0)),
        "weekly_tokens": sum(
            int(x.get("totalTokens", 0)) for x in blocks if not x.get("isGap")
        ),
    }


def suggest_limit(value: float, ui_pct: float) -> float:
    if ui_pct <= 0:
        return 0
    return value / (ui_pct / 100.0)


# Maps the user's --metric choice to (snapshot key, dict name in poller, label)
METRIC_INFO = {
    "tokens":   ("tokens",   "PLAN_TOKEN_LIMITS",   "--session-limit"),
    "messages": ("messages", "PLAN_MESSAGE_LIMITS", "--message-limit"),
    "cost":     ("cost",     "PLAN_COST_LIMITS",    "--cost-limit"),
}


def rewrite_default(plan: str, dict_name: str, new_value) -> None:
    """Rewrite the per-plan default in claude_poller.py. Touches one line
    `"<plan>": <number>,` inside the named dict."""
    src = POLLER_PATH.read_text(encoding="utf-8")

    # Locate the dict — accept Dict[str, int] or Dict[str, float] etc.
    marker_re = re.compile(rf"{re.escape(dict_name)}: Dict\[str, [\w.]+\]")
    m = marker_re.search(src)
    if not m:
        raise SystemExit(f"could not find {dict_name} in {POLLER_PATH}")
    dict_start = m.start()
    dict_end = src.find("}", dict_start)
    block = src[dict_start:dict_end]

    # Format the new value: int → "44_000" style, float → "$X.Y" plain.
    if isinstance(new_value, float):
        formatted = f"{new_value:.2f}"
    else:
        formatted = f"{int(new_value):_}"

    new_block, n = re.subn(
        rf'("{plan}":\s*)[\d_.]+',
        rf"\g<1>{formatted}",
        block,
    )
    if n == 0:
        raise SystemExit(f"no `{plan}` entry inside {dict_name}")
    POLLER_PATH.write_text(src[:dict_start] + new_block + src[dict_end:], encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Tune poll_loop limits to match Claude UI")
    parser.add_argument("session_pct", type=float, help="Session pct from Claude UI")
    parser.add_argument("weekly_pct", type=float, nargs="?", default=None,
                        help="Weekly pct from Claude UI (optional)")
    parser.add_argument("--plan", default="team", choices=["pro", "team", "max5", "max20"])
    parser.add_argument("--metric", default="messages",
                        choices=["messages", "tokens", "cost"],
                        help="Which metric to tune (must match poll_loop's --metric).")
    parser.add_argument("--apply", action="store_true",
                        help="Rewrite the default values in pollers/claude_poller.py")
    args = parser.parse_args()

    metrics = current_metrics()
    snap_key, dict_name, flag_name = METRIC_INFO[args.metric]
    current_value = metrics[snap_key]
    new_limit = suggest_limit(current_value, args.session_pct)
    new_limit_typed = float(new_limit) if args.metric == "cost" else int(round(new_limit))

    week_limit = (
        int(round(suggest_limit(metrics["weekly_tokens"], args.weekly_pct)))
        if args.weekly_pct else None
    )

    print(f"current  : tokens={metrics['tokens']:,}  cost=${metrics['cost']:.2f}  "
          f"messages={metrics['messages']}  weekly_tokens={metrics['weekly_tokens']:,}")
    print(f"target UI: session={args.session_pct}%  weekly={args.weekly_pct}%  metric={args.metric}")
    print()

    suggestion = f"  {flag_name} {new_limit_typed}"
    if week_limit:
        suggestion += f" --weekly-limit {week_limit}"
    print(suggestion)
    print()
    print("run:")
    print(f"  python poll_loop.py --plan {args.plan} --metric {args.metric} {flag_name.lstrip('-')} {new_limit_typed}",
          end="")
    if week_limit:
        print(f" --weekly-limit {week_limit}")
    else:
        print()

    if args.apply:
        rewrite_default(args.plan, dict_name, new_limit_typed)
        if week_limit:
            rewrite_default(args.plan, "PLAN_WEEKLY_TOKEN_LIMITS", week_limit)
        print()
        print(f"updated defaults for plan '{args.plan}' in {POLLER_PATH.name}")
        print(f"  {dict_name}['{args.plan}'] = {new_limit_typed}")
        if week_limit:
            print(f"  PLAN_WEEKLY_TOKEN_LIMITS['{args.plan}'] = {week_limit:_}")
        print("restart poll_loop.py to pick them up (Ctrl+C and rerun).")

    return 0


if __name__ == "__main__":
    sys.exit(main())
