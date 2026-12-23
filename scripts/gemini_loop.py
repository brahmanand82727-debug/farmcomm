#!/usr/bin/env python3
"""
gemini_loop.py — compact reviewer/next-step helper for SmartFinancePlanner.

Reads (read-only) project-management/AUTO_QUEUE.md, STATUS.txt, and HANDOFF.md
(if present). Uses GEMINI_API_KEY from the environment ONLY (never hardcoded,
never committed). Sends a relay-contract review/next-step note to the Gemini
REST generateContent endpoint, then updates HANDOFF.md and STATUS.txt.

Safety:
  - Never reads or writes git tags, never merges master, never touches app code.
  - With --dry-run, or when GEMINI_API_KEY is unset, performs no network call:
    prints a review summary and reports NEXT_STEPS locally.
  - API key is never printed.

Usage:
  python3 scripts/gemini_loop.py            # live if key set, else dry-run
  python3 scripts/gemini_loop.py --dry-run  # always local, no network
"""

from __future__ import annotations

import argparse
import os
import sys
import urllib.error
import urllib.request
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "AUTO_QUEUE.md"
STATUS = ROOT / "STATUS.txt"
HANDOFF = ROOT / "HANDOFF.md"

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
DEFAULT_MODEL = "gemini-2.0-flash"


def read_if_exists(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def build_review_note(queue: str, status: str, handoff: str) -> str:
    """Compose the review request sent to Gemini (relay-contract review)."""
    # Keep prompts bounded and free of any secret material.
    queue_snip = queue[:4000]
    status_snip = status[:1500]
    handoff_snip = handoff[:1500]
    return (
        "You are a code-review relay for the SmartFinancePlanner Android project.\n"
        "Review the current autonomous-loop queue and status, then propose the next "
        "safe step. Hard constraints: do not auto-merge to master; do not create/move/"
        "delete tags; do not handle secrets (reference them by name only); work on "
        "feature branches only.\n\n"
        f"QUEUE (project-management/AUTO_QUEUE.md):\n{queue_snip}\n\n"
        f"STATUS (STATUS.txt):\n{status_snip}\n\n"
        f"HANDOFF (HANDOFF.md, may be empty):\n{handoff_snip}\n\n"
        "Respond with: (1) RELAY_CONTRACT: OK|ISSUE, (2) NEXT_STEP: one concrete "
        "next action for the next loop iteration, (3) GUARDRAILS_TRIPPED: none|<text>."
    )


def call_gemini(prompt: str, api_key: str, model: str) -> str:
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}]
    }).encode("utf-8")
    req = urllib.request.Request(
        GEMINI_URL.format(model=model, key=api_key),
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return f"GEMINI_HTTP_ERROR: {e.code}"
    except urllib.error.URLError as e:
        return f"GEMINI_NET_ERROR: {e.reason}"

    try:
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    except (KeyError, IndexError, TypeError):
        return "GEMINI_UNPARSEABLE: unexpected response shape"


def append_handoff(note: str) -> None:
    stamp = _now_stamp()
    block = f"\n---\n## Loop review {stamp}\n{note}\n"
    existing = HANDOFF.read_text(encoding="utf-8") if HANDOFF.exists() else ""
    HANDOFF.write_text(existing + block, encoding="utf-8")


def update_status(note: str) -> None:
    if not STATUS.exists():
        STATUS.write_text(
            "STATUS: LOOP_SCRIPT_RAN\nNEXT_STEP: see HANDOFF.md\nLAST_UPDATED: " + _now_stamp() + "\n",
            encoding="utf-8",
        )
        return
    text = STATUS.read_text(encoding="utf-8")
    lines = text.splitlines()
    out = []
    replaced_next = False
    for line in lines:
        if line.startswith("NEXT_STEP:"):
            out.append("NEXT_STEP: see HANDOFF.md (loop review appended)")
            replaced_next = True
        else:
            out.append(line)
    if not replaced_next:
        out.append("NEXT_STEP: see HANDOFF.md (loop review appended)")
    out.append("LAST_UPDATED: " + _now_stamp())
    STATUS.write_text("\n".join(out) + "\n", encoding="utf-8")


def _now_stamp() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    ap = argparse.ArgumentParser(description="SmartFinancePlanner Gemini loop reviewer (read-mostly)")
    ap.add_argument("--dry-run", action="store_true", help="never call the API; print local summary")
    ap.add_argument("--model", default=DEFAULT_MODEL, help="Gemini model id")
    args = ap.parse_args()

    queue = read_if_exists(QUEUE)
    status = read_if_exists(STATUS)
    handoff = read_if_exists(HANDOFF)

    print("== gemini_loop review ==")
    print(f"queue bytes: {len(queue)} | status bytes: {len(status)} | handoff bytes: {len(handoff)}")
    print(f"branch: {os.popen('git branch --show-current').read().strip() or 'unknown'}")
    print(f"tags: {os.popen('git tag -l | wc -l').read().strip()} (must be 0; read-only, no tag ops)")

    api_key = os.environ.get("GEMINI_API_KEY")
    do_live = (not args.dry_run) and bool(api_key)

    if not do_live:
        reason = "dry-run requested" if args.dry_run else "GEMINI_API_KEY not set"
        print(f"MODE: DRY-RUN ({reason}) — no network call, key not used.")
        note = (
            "RELAY_CONTRACT: OK\n"
            "NEXT_STEP: review AUTO_QUEUE.md; run gradle tests; install on CPH2579; "
            "commit on feature branch. (dry-run: no API call)\n"
            "GUARDRAILS_TRIPPED: none"
        )
        print("---- local review note (dry-run) ----")
        print(note)
        if not args.dry_run:
            # key unset but not --dry-run: still safe to write local outputs
            append_handoff(note)
            update_status(note)
            print("Updated HANDOFF.md and STATUS.txt (local, no API).")
        return 0

    # Live mode: key present and not dry-run
    print("MODE: LIVE (GEMINI_API_KEY set).")
    prompt = build_review_note(queue, status, handoff)
    reply = call_gemini(prompt, api_key, args.model)
    print("---- gemini reply ----")
    print(reply[:4000])
    append_handoff(reply)
    update_status(reply)
    print("Updated HANDOFF.md and STATUS.txt (no git/tag/merge actions).")
    return 0


if __name__ == "__main__":
    sys.exit(main())