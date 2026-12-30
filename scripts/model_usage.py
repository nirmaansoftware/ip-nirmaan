#!/usr/bin/env python3
"""How many tokens of which model were used on this machine (M92, docs/OTHER_MODELS.md).

    python3 scripts/model_usage.py              # the last 7 days, as a table
    python3 scripts/model_usage.py --html PATH  # and as a page

Reads only model names, times and token counts, from Claude Code's and Codex's own session files and from the log
the M92 runtimes write. Nothing is sent anywhere. Not counted: chats in the ChatGPT, Claude and Antigravity apps,
which keep no token counts here, and claude-code seats, which leave no session (their run records hold the counts).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import time
from collections import defaultdict
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
#: (time, source, model, fresh input, cached input, output)
Use = tuple[datetime, str, str, int, int, int]


def _lines(root: Path, since: datetime, marker: str) -> Iterator[dict]:
    """Every JSON line holding ``marker`` in the ``.jsonl`` files under ``root`` written since ``since``."""
    for path in root.rglob("*.jsonl") if root.is_dir() else ():
        try:
            if path.stat().st_mtime < since.timestamp():
                continue
            with path.open(encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    if marker in line:
                        try:
                            data = json.loads(line)
                        except ValueError:
                            continue
                        if isinstance(data, dict):
                            yield data
        except OSError:
            continue


def _when(text: object) -> datetime | None:
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None


def claude(since: datetime, root: Path) -> Iterator[Use]:
    """Claude Code writes one message over several lines with the same ID: the last line has the final counts."""
    last: dict[str, Use] = {}
    for data in _lines(root, since, '"usage"'):
        message = data.get("message")
        at = _when(data.get("timestamp"))
        if data.get("type") != "assistant" or not isinstance(message, dict) or at is None or at < since:
            continue
        usage, model = message.get("usage") or {}, str(message.get("model") or "")
        if not model.startswith("claude"):
            continue
        last[str(message.get("id"))] = (
            at, "Claude Code", model, (usage.get("input_tokens") or 0) + (usage.get("cache_creation_input_tokens") or 0),
            usage.get("cache_read_input_tokens") or 0, usage.get("output_tokens") or 0)
    yield from last.values()


def codex(since: datetime, root: Path) -> Iterator[Use]:
    seen: set[str] = set()
    for data in _lines(root, since, '"token_usage_record"'):
        record, at = data.get("payload"), _when(data.get("timestamp"))
        if data.get("type") != "token_usage_record" or not isinstance(record, dict) or at is None or at < since:
            continue
        if record.get("response_id") in seen:
            continue
        seen.add(record.get("response_id"))
        usage = record.get("usage") or {}
        cached = usage.get("cached_input_tokens") or 0
        yield (at, "Codex", str(record.get("model")), (usage.get("input_tokens") or 0) - cached, cached,
               usage.get("output_tokens") or 0)


def seats(since: datetime, log: Path) -> Iterator[Use]:
    """The calls the M92 runtimes made, failed ones included: a refused call may still count against a limit."""
    try:
        lines = log.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for line in lines:
        try:
            data = json.loads(line)
        except ValueError:
            continue
        at = _when(data.get("at"))
        if at is not None and at >= since:
            yield (at, f"{data.get('provider')} seat", str(data.get("model")), data.get("input") or 0,
                   data.get("cached") or 0, data.get("output") or 0)


def limits(root: Path) -> list[str]:
    """What the plans say is left: Codex's last recorded figure, and ``agy usage``. Claude records none on disk."""
    out, newest = [], None
    since = datetime.now(timezone.utc) - timedelta(days=7)
    for data in _lines(root, since, '"rate_limits"'):
        found = (data.get("payload") or {}).get("rate_limits")
        at = _when(data.get("timestamp"))
        if isinstance(found, dict) and at and (newest is None or at > newest[0]):
            newest = (at, found)
    for key in ("primary", "secondary") if newest else ():
        part = newest[1].get(key)
        if isinstance(part, dict) and part.get("used_percent") is not None:
            hours = (part.get("window_minutes") or 0) / 60
            name = "weekly" if hours >= 168 else f"{hours:g}-hour"
            reset = part.get("resets_at") or 0
            left = 100.0 if reset and reset < time.time() else 100 - part["used_percent"]
            out.append(f"Codex, {name} limit: {left:.0f}% left (as of {newest[0].astimezone():%d %b %H:%M})")
    agy = shutil.which("agy") or str(HOME / ".gemini" / "bin" / "agy")
    try:
        text = subprocess.run([agy, "usage"], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL).stdout
    except (OSError, subprocess.TimeoutExpired):
        text = ""
    out += [f"Antigravity, {name.lower()} limit: {left} left"
            for name, left in re.findall(r"(Weekly|Five Hour) Limit Remaining\s+(\d+%)", text)]
    return out


def table(uses: list[Use], by_day: bool) -> list[tuple[str, ...]]:
    total: dict[tuple[str, ...], list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for at, source, model, fresh, cached, output in uses:
        key = ((f"{at.astimezone():%Y-%m-%d}",) if by_day else ()) + (model, source)
        for i, n in enumerate((1, fresh, cached, output)):
            total[key][i] += n
    rows = sorted(total.items(), key=lambda kv: (kv[0][0] if by_day else "", kv[1][3]), reverse=True)
    return [(*key, *(f"{n:,}" for n in counts)) for key, counts in rows]


COLUMNS = ("Model", "Used through", "Calls", "New input", "Cached input", "Output")


def text_table(head: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    widths = [max(len(r[i]) for r in (head, *rows)) for i in range(len(head))]
    words = len(head) - 4
    return "\n".join("  ".join(c.ljust(w) if i < words else c.rjust(w) for i, (c, w) in enumerate(zip(r, widths)))
                     for r in (head, *rows))


def page(days: int, uses: list[Use], left: list[str]) -> str:
    def rows(head, body):
        cells = lambda tag, r: "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r)  # noqa: E731
        return (f"<div class=t><table><thead><tr>{cells('th', head)}</tr></thead><tbody>"
                + "".join(f"<tr>{cells('td', r)}</tr>" for r in body) + "</tbody></table></div>")

    items = "".join(f"<li>{html.escape(x)}</li>" for x in left) or "<li>None reported</li>"
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Model usage</title><style>
:root{{color-scheme:light dark}} body{{font:16px/1.5 system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem}}
.t{{overflow-x:auto}} table{{border-collapse:collapse;width:100%}} th,td{{padding:.45rem .7rem;text-align:right;
border-bottom:1px solid #8884;white-space:nowrap;font-variant-numeric:tabular-nums}}
th:nth-child(-n+2),td:nth-child(-n+2),.d th:nth-child(3),.d td:nth-child(3){{text-align:left}}</style>
<h1>Model usage</h1><p>Last {days} days on this Mac. Updated {datetime.now():%d %b %Y, %H:%M}.</p>
<h2>What is left</h2><ul>{items}<li>Claude: type /usage in Claude Code</li></ul>
<h2>By model</h2>{rows(COLUMNS, table(uses, False))}
<h2>By day</h2><div class=d>{rows(("Day", *COLUMNS), table(uses, True))}</div>
<p>Cached input is text a model had already read; plans count it for much less than new input. Chats in the ChatGPT,
Claude and Antigravity apps are not counted: they keep no token counts on this Mac.</p></html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tokens used on this machine, by model.")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--html", type=Path, help="also write a page here")
    args = parser.parse_args(argv)
    since = datetime.now(timezone.utc) - timedelta(days=args.days)
    log = Path(os.environ.get("NIRMAAN_USAGE_LOG") or HOME / ".nirmaan" / "model-usage.jsonl")
    sessions = HOME / ".codex" / "sessions"
    uses = [*claude(since, HOME / ".claude" / "projects"), *codex(since, sessions), *seats(since, log)]
    left = limits(sessions)
    print(text_table(COLUMNS, table(uses, False)))
    print("\n" + "\n".join(left))
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(page(args.days, uses, left), encoding="utf-8")
        print(f"\npage: {args.html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
