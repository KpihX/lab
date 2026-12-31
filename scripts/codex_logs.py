#!/usr/bin/env python3
"""Human-readable live log viewer for Codex autonomous queue tasks.

Usage:
  python3 ~/Labs/Explore/lab/scripts/codex_logs.py         # show last 40 events
  python3 ~/Labs/Explore/lab/scripts/codex_logs.py -f      # follow live
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

DEFAULT_LOG = Path("/var/tmp/codex-queue/mame-ultimate-arcade.jsonl")


def fmt_event(raw: str) -> str | None:
    raw = raw.strip()
    if not raw:
        return None
    if not raw.startswith("{"):
        return f"[RAW] {raw[:180]}"
    try:
        ev = json.loads(raw)
    except json.JSONDecodeError:
        return None
    t = ev.get("type", "")
    item = ev.get("item", {}) if isinstance(ev.get("item"), dict) else {}
    if t == "thread.started":
        return f"[THREAD] started id={ev.get('thread_id')}"
    if t == "error":
        return f"[ERROR] {ev.get('message', '')}"
    if t == "item.completed":
        it = item.get("type", "")
        if it == "agent_message":
            txt = str(item.get("text", "")).strip().replace("\n", " ")
            return f"[CODEX] {txt[:240]}"
        if it == "command_execution":
            cmd = str(item.get("command", "")).strip()
            rc = item.get("exit_code")
            return f"[SHELL rc={rc}] {cmd[:180]}"
        if it == "file_change":
            changes = item.get("changes", [])
            paths = (
                ", ".join(c.get("path", "") for c in changes[:4])
                if isinstance(changes, list)
                else ""
            )
            return f"[FILE] {paths or 'modified'}"
        if it == "reasoning":
            txt = str(item.get("text", "")).strip().replace("\n", " ")
            return f"[THINK] {txt[:160]}"
    return None


def main() -> None:
    p = argparse.ArgumentParser(description="Live human-readable Codex queue log viewer")
    p.add_argument("log_file", nargs="?", type=Path, default=DEFAULT_LOG)
    p.add_argument("-n", "--lines", type=int, default=40)
    p.add_argument("-f", "--follow", action="store_true")
    args = p.parse_args()

    if not args.log_file.exists():
        raise SystemExit(f"Log file not found yet: {args.log_file}")

    with args.log_file.open("r", encoding="utf-8", errors="ignore") as fh:
        all_lines = fh.readlines()
        rendered = [m for line in all_lines if (m := fmt_event(line))]
        for m in rendered[-args.lines :]:
            print(m, flush=True)
        if not args.follow:
            return
        while True:
            line = fh.readline()
            if not line:
                time.sleep(0.5)
                continue
            m = fmt_event(line)
            if m:
                print(m, flush=True)


if __name__ == "__main__":
    main()
