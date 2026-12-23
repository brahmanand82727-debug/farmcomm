#!/usr/bin/env python3
"""
watch_downloads_prompt.py — watch an inbox folder for new Gemini prompt files.

Stdlib only. No secrets. Safe to run with --once/--dry-run/--seed-existing.

Matches files named:
  - gemini-code-*.txt
  - farmcomm_prompt_*.txt / .md
whose FIRST 5 LINES contain the marker "PROJECT: farmcomm".

Ignores temp/in-progress suffixes (.crdownload, .part, .tmp) and any file already
listed in inbox/seen.json.

On a NEW matching file:
  1. wait 1s for size to stabilize
  2. copy to inbox/processed/<timestamp>_<filename> and record in seen.json
  3. save latest prompt text to inbox/ACTIVE_PROMPT.txt
  4. log ">>> NEW PROMPT PICKED UP: <filename>" to /tmp/agent-live.log
  5. execute via the verified local Hermes CLI and save final output to
     inbox/LATEST_REPORT.txt, and append a pointer to HANDOFF.md.
  If Hermes CLI cannot be invoked, flag the exact reason and print the exact
  one-line run command instead of guessing.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

INBOX_DIR = Path("/home/pummy/Downloads/Farmcomm")
WORKSPACE = Path("/home/pummy/farmcomm-clean")
INBOX_PROCESSED = WORKSPACE / "inbox" / "processed"
SEEN_JSON = WORKSPACE / "inbox" / "seen.json"
ACTIVE_PROMPT = WORKSPACE / "inbox" / "ACTIVE_PROMPT.txt"
LATEST_REPORT = WORKSPACE / "inbox" / "LATEST_REPORT.txt"
LIVE_LOG = Path("/tmp/agent-live.log")
HANDOFF = WORKSPACE / "HANDOFF.md"

MARKER = "PROJECT: farmcomm"
IGNORE_SUFFIXES = (".crdownload", ".part", ".tmp")
NAME_PREFIXES = ("gemini-code-", "farmcomm_prompt_")


def log(msg: str) -> None:
    """Append a line to the live log (and echo to stdout)."""
    line = f">>> {msg}" if not msg.startswith(">>>") else msg
    print(line)
    try:
        with LIVE_LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def load_seen() -> set:
    if SEEN_JSON.exists():
        try:
            data = json.loads(SEEN_JSON.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return set(data)
            if isinstance(data, dict) and "seen" in data:
                return set(data["seen"])
        except (json.JSONDecodeError, OSError):
            pass
    return set()


def save_seen(seen: set) -> None:
    INBOX_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    SEEN_JSON.write_text(json.dumps(sorted(seen), indent=2), encoding="utf-8")


def is_candidate(name: str) -> bool:
    if name.lower().endswith(IGNORE_SUFFIXES):
        return False
    return name.startswith(NAME_PREFIXES) or name.startswith("gemini-code-")


def has_marker(path: Path) -> bool:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            head = "".join(fh.readline() for _ in range(5))
        return MARKER in head
    except OSError:
        return False


def wait_stable(path: Path, wait: float = 1.0, polls: int = 5) -> bool:
    """Return True if size is stable across `wait` seconds (sampled `polls` times)."""
    last = -1
    stable = 0
    for _ in range(polls):
        try:
            size = path.stat().st_size
        except OSError:
            return False
        if size == last and size > 0:
            stable += 1
            if stable >= 2:
                return True
        else:
            stable = 0
        last = size
        time.sleep(wait / polls)
    return last == last and last > 0


def hermes_cli_available() -> bool:
    exe = shutil.which("hermes")
    return exe is not None


def run_hermes(prompt_path: Path) -> tuple:
    """Run the verified local Hermes CLI in one-shot mode using the prompt file."""
    exe = shutil.which("hermes")
    if not exe:
        return False, "HERMES_CLI_NOT_FOUND (shutil.which('hermes') returned None)"
    cmd = [exe, "chat", "--query-file", str(prompt_path), "--oneshot"]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=1800,
        )
    except subprocess.TimeoutExpired:
        return False, "HERMES_TIMEOUT (1800s exceeded)"
    except OSError as exc:
        return False, f"HERMES_LAUNCH_ERROR: {exc}"
    if proc.returncode != 0:
        return False, f"HERMES_EXIT_{proc.returncode}: {proc.stderr.strip()[:500]}"
    return True, proc.stdout


def process_file(path: Path, seen: set, dry_run: bool) -> None:
    name = path.name
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if not wait_stable(path):
        log(f"SKIP (size not stable): {name}")
        return

    INBOX_PROCESSED.mkdir(parents=True, exist_ok=True)
    dest = INBOX_PROCESSED / f"{stamp}_{name}"

    if dry_run:
        log(f"[DRY-RUN] would process: {name} -> {dest}")
        seen.add(name)
        save_seen(seen)
        return

    # 2. copy + record
    shutil.copy2(path, dest)
    seen.add(name)
    save_seen(seen)

    # 3. latest prompt
    ACTIVE_PROMPT.write_text(path.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")

    # 4. log
    log(f"NEW PROMPT PICKED UP: {name}")

    # 5. execute via Hermes CLI
    ok, out = run_hermes(dest)
    if ok:
        LATEST_REPORT.write_text(out, encoding="utf-8")
        log(f"Hermes OK; report saved to {LATEST_REPORT} ({len(out)} bytes)")
        # append pointer to HANDOFF.md
        try:
            with HANDOFF.open("a", encoding="utf-8") as fh:
                fh.write(
                    f"\n## Inbox run {stamp}\n"
                    f"- prompt: inbox/processed/{dest.name}\n"
                    f"- report: inbox/LATEST_REPORT.txt ({len(out)} bytes)\n"
                )
        except OSError as exc:
            log(f"HANDOFF append failed: {exc}")
    else:
        log(f"Hermes CLI could not run: {out}")
        log(f"Exact one-line run command: hermes chat --query-file {dest} --oneshot")


def main() -> int:
    ap = argparse.ArgumentParser(description="Watch inbox for new farmcomm prompts.")
    ap.add_argument("--once", action="store_true", help="process currently-new files once, then exit")
    ap.add_argument("--dry-run", action="store_true", help="detect only; do not execute")
    ap.add_argument("--seed-existing", action="store_true",
                    help="mark already-present matching files as seen WITHOUT executing")
    ap.add_argument("--interval", type=float, default=2.0, help="poll interval seconds (default 2)")
    args = ap.parse_args()

    if not INBOX_DIR.exists():
        log(f"INBOX_MISSING: {INBOX_DIR}")
        return 2

    seen = load_seen()

    if args.seed_existing:
        seeded = 0
        for entry in sorted(INBOX_DIR.iterdir()):
            if not entry.is_file():
                continue
            if not is_candidate(entry.name):
                continue
            if not has_marker(entry):
                continue
            if entry.name in seen:
                continue
            seen.add(entry.name)
            seeded += 1
            log(f"[SEED] marked seen (not executed): {entry.name}")
        save_seen(seen)
        log(f"SEED_DONE seeded={seeded} total_seen={len(seen)}")
        return 0

    if args.once:
        processed = 0
        for entry in sorted(INBOX_DIR.iterdir()):
            if not entry.is_file():
                continue
            if not is_candidate(entry.name) or not has_marker(entry):
                continue
            if entry.name in seen:
                continue
            process_file(entry, seen, args.dry_run)
            processed += 1
        log(f"ONCE_DONE processed={processed} dry_run={args.dry_run} total_seen={len(seen)}")
        return 0

    # continuous watcher
    log(f"WATCH_START dir={INBOX_DIR} interval={args.interval}s dry_run={args.dry_run}")
    try:
        while True:
            for entry in sorted(INBOX_DIR.iterdir()):
                if not entry.is_file():
                    continue
                if not is_candidate(entry.name) or not has_marker(entry):
                    continue
                if entry.name in seen:
                    continue
                process_file(entry, seen, args.dry_run)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        log("WATCH_STOP (KeyboardInterrupt)")
    return 0


if __name__ == "__main__":
    sys.exit(main())