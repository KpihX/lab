#!/usr/bin/env python3
"""Autonomous quota-resilient Codex CLI queue runner.

Reads tasks from Games/CODEX_QUEUE.json, runs `codex exec --json` (and
automatically resumes the exact same `thread_id` via `codex exec resume`
whenever a 5-hour quota / rate limit hits and later recovers).

Thread-store writer lock conflicts on resume are handled by archiving the
locked thread_id and immediately starting a fresh thread.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

QUEUE_PATH = Path("/home/kpihx/Labs/KpihX-Labs/Games/CODEX_QUEUE.json")
LOG_DIR = Path("/var/tmp/codex-queue")
LOG_DIR.mkdir(parents=True, exist_ok=True)
EVENTS_PATH = LOG_DIR / "events.jsonl"
NOTIFIER_SH = Path("/home/kpihx/.agents/libs/notif/notifier.sh")

QUOTA_PATTERNS = re.compile(
    r"(rate.?limit|usage.?limit|quota|too many requests|429|try again in|resets? (?:at|in)|limit reached)",
    re.IGNORECASE,
)

THREAD_LOCK_PATTERNS = re.compile(
    r"(?:already has an active writer|thread[-_ ]?store[^\n]{0,80}(?:conflict|lock)|"
    r"thread/resume failed|failed to acquire thread writer lock|active writer lock)",
    re.IGNORECASE,
)


def is_thread_lock_error(text: str) -> bool:
    """Return True if diagnostic text reports a thread-store writer lock conflict."""
    return bool(THREAD_LOCK_PATTERNS.search(text))


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def emit_event(kind: str, task_id: str, detail: str = "", *, notify: bool = False) -> None:
    rec = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "kind": kind,
        "task_id": task_id,
        "detail": detail[:1500],
    }
    try:
        with EVENTS_PATH.open("a", encoding="utf-8") as ef:
            ef.write(json.dumps(rec, ensure_ascii=False) + "\n")
            ef.flush()
    except OSError:
        pass
    if notify and NOTIFIER_SH.is_file():
        title = f"Codex Queue [{kind}] — {task_id}"
        body = (detail or kind)[:300]
        try:
            subprocess.Popen(
                [
                    "bash",
                    "-c",
                    'source "$1" && notify_send "$2" "$3"',
                    "_",
                    str(NOTIFIER_SH),
                    title,
                    body,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            pass


def load_queue() -> dict:
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))


def save_queue(data: dict) -> None:
    tmp = QUEUE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(QUEUE_PATH)


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    env["HOME"] = "/home/kpihx"
    uid = os.getuid()
    env["DBUS_SESSION_BUS_ADDRESS"] = f"unix:path=/run/user/{uid}/bus"
    # Ensure codex, uv, bun, node, browser-proxy, web, exa are on PATH
    extra = [
        "/home/kpihx/.local/share/antigravity-profiles/2/home/.npm-global/bin",
        "/home/kpihx/.npm-global/bin",
        "/home/kpihx/.local/bin",
        "/home/kpihx/.bun/bin",
    ]
    env["PATH"] = ":".join(extra) + ":" + env.get("PATH", "")
    return env


def reset_locked_thread(cfg: dict, task: dict) -> None:
    """Archive a locked thread_id and clear the active thread, persisting at once."""
    tid = task["id"]
    old_tid = task.get("thread_id")
    if old_tid:
        locked = task.setdefault("locked_threads", [])
        if old_tid not in locked:
            locked.append(old_tid)
    task["thread_id"] = None

    try:
        disk = load_queue()
    except Exception as exc:
        log(f"Warning: could not reload queue before lock reset: {exc}")
        save_queue(cfg)
        return

    for t in disk.get("tasks", []):
        if t.get("id") == tid:
            t["thread_id"] = None
            disk_locked = t.setdefault("locked_threads", [])
            if old_tid and old_tid not in disk_locked:
                disk_locked.append(old_tid)
            task["locked_threads"] = list(disk_locked)
            break
    save_queue(disk)


def run_task(cfg: dict, task: dict) -> str:
    """Run or resume a Codex task.

    Returns: 'done' | 'quota' | 'needs_elevation' | 'thread_locked' | 'error'.
    """
    tid = task["id"]
    cwd = task["cwd"]
    model = cfg.get("model", "gpt-6.2-sol")
    effort = cfg.get("reasoning_effort", "medium")
    thread_id = task.get("thread_id")
    last_msg_file = LOG_DIR / f"{tid}.last.md"
    jsonl_log = LOG_DIR / f"{tid}.jsonl"

    if thread_id:
        addendum = task.get("addendum", "")
        decision_answer = (task.get("decision_answer") or "").strip()
        if decision_answer:
            resume_msg = (
                f"User answered your NEEDS_DECISION question:\n{decision_answer}\n\n"
                "Continue executing the mission cleanly until 100% complete, verified, committed, and pushed."
            )
            task["decision_answer"] = ""
            task.pop("decision_question", None)
        elif task.get("attempts", 1) <= 1 and task.get("prompt"):
            resume_msg = task["prompt"]
        else:
            resume_msg = (
                "Quota restored / continuation turn. Review your current git status and progress, "
                "then continue executing the mission until 100% complete, verified, committed, and pushed."
            )
        if addendum:
            resume_msg += f"\n\n{addendum}"
        cmd = [
            "codex",
            "exec",
            "resume",
            "--json",
            "--web-search",
            "live",
            "--dangerously-bypass-approvals-and-sandbox",
            "-m",
            model,
            "--effort",
            effort,
            "-o",
            str(last_msg_file),
            thread_id,
            resume_msg,
        ]
        log(f"Resuming task '{tid}' on thread {thread_id} (model={model}, effort={effort})")
    else:
        cmd = [
            "codex",
            "exec",
            "--json",
            "--web-search",
            "live",
            "--dangerously-bypass-approvals-and-sandbox",
            "-m",
            model,
            "--effort",
            effort,
            "-C",
            cwd,
            "-o",
            str(last_msg_file),
            task["prompt"],
        ]
        log(f"Starting new task '{tid}' in {cwd} (model={model}, effort={effort})")

    saw_quota = False
    saw_lock = False
    captured_thread = thread_id

    with jsonl_log.open("a", encoding="utf-8") as lf:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            env=build_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            lf.write(line)
            lf.flush()
            stripped = line.strip()
            if stripped.startswith("{"):
                try:
                    ev = json.loads(stripped)
                    if ev.get("type") == "thread.started" and ev.get("thread_id"):
                        captured_thread = ev["thread_id"]
                        task["thread_id"] = captured_thread
                        save_queue(cfg)
                        log(f"Captured thread_id={captured_thread} for '{tid}'")
                    elif ev.get("type") in {"error", "turn.failed"}:
                        msg = str(ev.get("message") or ev.get("error") or "")
                        log(f"Codex event error: {msg[:200]}")
                        if QUOTA_PATTERNS.search(msg):
                            saw_quota = True
                        if is_thread_lock_error(msg):
                            saw_lock = True
                except json.JSONDecodeError:
                    if QUOTA_PATTERNS.search(stripped):
                        saw_quota = True
                    if is_thread_lock_error(stripped):
                        saw_lock = True
            else:
                if QUOTA_PATTERNS.search(stripped):
                    saw_quota = True
                if is_thread_lock_error(stripped):
                    saw_lock = True
        rc = proc.wait()

    last_text = (
        last_msg_file.read_text(encoding="utf-8", errors="ignore") if last_msg_file.exists() else ""
    )
    if saw_lock and rc != 0:
        log(
            f"WARNING: Thread-store lock conflict for task '{tid}': previous thread_id "
            f"{thread_id} is locked by another writer (rc={rc}). "
            "Archiving locked thread_id and clearing it so the next run starts a fresh thread."
        )
        reset_locked_thread(cfg, task)
        return "thread_locked"
    if "NEEDS_DECISION:" in last_text:
        idx = last_text.index("NEEDS_DECISION:")
        question = last_text[idx:].strip()
        task["decision_question"] = question
        log(f"Task '{tid}' requested user decision: {question[:200]}")
        return "needs_decision"
    if "NEEDS_ELEVATION:" in last_text:
        log(f"Task '{tid}' requested human elevation!")
        return "needs_elevation"
    if saw_quota:
        log(
            f"Task '{tid}' hit Codex quota/rate limit (rc={rc}). Will auto-resume once quota resets."
        )
        return "quota"
    if rc == 0:
        log(f"Task '{tid}' exited cleanly (rc=0).")
        return "done"
    log(f"Task '{tid}' exited with rc={rc} (non-quota). Will retry/resume.")
    return "error"


def main() -> None:
    log(f"Codex autonomous queue runner started. Watching {QUEUE_PATH}")
    while True:
        try:
            cfg = load_queue()
        except Exception as exc:
            log(f"Failed to read queue: {exc}")
            time.sleep(30)
            continue

        poll_s = int(cfg.get("poll_interval_seconds", 60))
        quota_s = int(cfg.get("quota_retry_seconds", 1200))

        next_task = next(
            (
                t
                for t in cfg.get("tasks", [])
                if t.get("status") in {"pending", "running", "quota_wait"}
            ),
            None,
        )
        if not next_task:
            time.sleep(poll_s)
            continue

        previous_attempts = int(next_task.get("attempts", 0))
        next_task["status"] = "running"
        next_task["attempts"] = previous_attempts + 1
        next_task["last_started"] = datetime.now().isoformat(timespec="seconds")
        save_queue(cfg)
        emit_event("started", next_task["id"], f"attempt={next_task['attempts']}")

        outcome = run_task(cfg, next_task)
        # Reload queue in case user/agent appended new tasks while Codex was running
        cfg = load_queue()
        last_msg_path = LOG_DIR / f"{next_task['id']}.last.md"
        last_summary = (
            last_msg_path.read_text(encoding="utf-8", errors="ignore").strip()[:800]
            if last_msg_path.is_file()
            else ""
        )
        for t in cfg.get("tasks", []):
            if t["id"] == next_task["id"]:
                t["thread_id"] = next_task.get("thread_id")
                t["last_finished"] = datetime.now().isoformat(timespec="seconds")
                if outcome == "thread_locked":
                    # External writer collisions are not task failures: keep the
                    # transient attempt budget intact and never cap lock resets.
                    t["attempts"] = previous_attempts
                    t["status"] = "running"
                    t["lock_resets"] = int(t.get("lock_resets", 0)) + 1
                    if t["lock_resets"] > 2:
                        log(
                            f"Task '{t['id']}' has {t['lock_resets']} thread lock resets; "
                            "continuing fresh-thread retries (lock conflicts do not count against retry limits)."
                        )
                else:
                    t["attempts"] = next_task["attempts"]
                    t["decision_answer"] = ""
                    if outcome == "done":
                        t["status"] = "done"
                        t.pop("decision_question", None)
                        emit_event("done", t["id"], last_summary, notify=True)
                    elif outcome == "needs_decision":
                        t["status"] = "needs_decision"
                        t["decision_question"] = next_task.get("decision_question", last_summary)
                        emit_event("needs_decision", t["id"], t["decision_question"], notify=True)
                    elif outcome == "needs_elevation":
                        t["status"] = "needs_elevation"
                        emit_event("needs_elevation", t["id"], last_summary, notify=True)
                    elif outcome == "quota":
                        t["status"] = "quota_wait"
                        emit_event(
                            "quota", t["id"], "Rate/quota limit hit; auto-resuming after cooldown"
                        )
                    else:
                        # Bounded backoff on transient error
                        t["status"] = "quota_wait" if t["attempts"] < 12 else "failed"
                        if t["status"] == "failed":
                            emit_event("failed", t["id"], last_summary, notify=True)
                break
        save_queue(cfg)

        if outcome == "thread_locked":
            log(
                f"Thread lock cleared for '{next_task['id']}': retrying immediately on a fresh thread in 3s..."
            )
            time.sleep(3)
        elif outcome == "quota":
            log(f"Sleeping {quota_s}s before auto-resuming '{next_task['id']}'...")
            time.sleep(quota_s)
        elif outcome == "error":
            log("Transient error: sleeping 120s before resume...")
            time.sleep(120)
        else:
            time.sleep(10)


if __name__ == "__main__":
    main()
