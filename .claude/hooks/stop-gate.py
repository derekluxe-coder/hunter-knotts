#!/usr/bin/env python3
"""Stop hook: block the turn from completing while pre-commit fails on changed files.

Contract (Claude Code Stop hook):
- stdin:  JSON payload. stop_hook_active=true means this hook already blocked once
          and Claude is stopping again; exiting 0 prevents an infinite loop.
- stdout: {"decision": "block", "reason": "..."} to feed the reason back to Claude.
- stderr: the exact pre-commit output (the errors to fix).
- exit 2: physically blocks the Stop event.
"""

import json
import subprocess
import sys
from pathlib import Path

# .claude/hooks/stop-gate.py -> project root is two levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]

BLOCK_REASON = "Tests failing. Fix them before completing."

# pre-commit's first run in a repo installs hook environments, which can take
# several minutes; a normal run should finish well inside this. The Stop hook
# entry in settings.json sets "timeout": 960 so Claude Code does not kill the
# process before this internal timeout fires.
PRE_COMMIT_TIMEOUT_SEC = 900

# Windows CreateProcess command lines are capped at 32767 chars; stay well
# under it by batching very large changed-file lists.
MAX_CMDLINE_CHARS = 30000


def warn(msg: str) -> None:
    print(f"[stop-gate] {msg}", file=sys.stderr)


def pre_commit_python() -> str:
    """The interpreter that runs pre-commit: the project's isolated venv
    (.claude/venv) when present, else the interpreter running this hook."""
    for candidate in (
        PROJECT_ROOT / ".claude" / "venv" / "Scripts" / "python.exe",  # Windows
        PROJECT_ROOT / ".claude" / "venv" / "bin" / "python",          # POSIX
    ):
        if candidate.exists():
            return str(candidate)
    return sys.executable


def run_pre_commit(files: list):
    """Run the project's pre-commit framework against `files` in batches.
    Returns (exit code, stdout, stderr) of the first failing batch, or of the
    last batch if all pass."""
    combined_out, combined_err = "", ""
    runner = pre_commit_python()
    base_len = len(runner) + 64
    batch, batch_len = [], base_len
    batches = []
    for f in files:
        if batch and batch_len + len(f) + 1 > MAX_CMDLINE_CHARS:
            batches.append(batch)
            batch, batch_len = [], base_len
        batch.append(f)
        batch_len += len(f) + 1
    if batch:
        batches.append(batch)

    rc = 0
    for batch in batches:
        cmd = [runner, "-m", "pre_commit", "run", "--files", *batch]
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=PRE_COMMIT_TIMEOUT_SEC,
            )
        except subprocess.TimeoutExpired:
            return None, combined_out, \
                combined_err + f"[stop-gate] pre-commit timed out after {PRE_COMMIT_TIMEOUT_SEC}s\n"
        except OSError as e:
            return None, combined_out, \
                combined_err + f"[stop-gate] could not launch pre-commit: {e}\n"
        combined_out += proc.stdout
        combined_err += proc.stderr
        rc = proc.returncode
        if rc != 0:
            break  # first failing batch blocks; no need to run the rest
    return rc, combined_out, combined_err


def main() -> int:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        # Malformed payload: nothing we can gate on. Fail open rather than
        # crashing the Stop event.
        warn(f"could not parse stdin payload, letting turn complete: {raw[:200]!r}")
        return 0
    if not isinstance(payload, dict):
        warn(f"non-object payload, letting turn complete: {raw[:200]!r}")
        return 0

    # Already blocked once this turn — do not loop.
    if payload.get("stop_hook_active"):
        return 0

    # No pre-commit config in this project: the framework cannot run. Say so
    # loudly but do not block the turn on missing tooling.
    if not (PROJECT_ROOT / ".pre-commit-config.yaml").exists():
        warn("no .pre-commit-config.yaml in project root; pre-commit gate skipped")
        return 0

    # Sanity-check that pre-commit is actually importable before running it:
    # `python -m pre_commit` also exits 1 when the module is missing, which
    # must not be confused with failing tests.
    try:
        probe = subprocess.run(
            [pre_commit_python(), "-m", "pre_commit", "--version"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as e:
        warn(f"could not launch python to probe pre-commit ({e}); gate skipped")
        return 0
    if probe.returncode != 0:
        warn("pre-commit is not installed in the gate's interpreter "
             f"({pre_commit_python()}); gate skipped. Install it to enable the Stop gate.")
        return 0

    # Files changed since the last commit, excluding deletions (they cannot be
    # passed to pre-commit). -z gives NUL-delimited, never-quoted paths, so
    # non-ASCII filenames (core.quotepath) survive intact.
    try:
        diff = subprocess.run(
            ["git", "-c", "core.quotepath=false", "diff", "--name-only", "-z",
             "--diff-filter=d", "HEAD"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as e:
        warn(f"could not launch git ({e}); gate skipped")
        return 0
    if diff.returncode != 0:
        first_line = diff.stderr.strip().splitlines()[0] if diff.stderr.strip() else ""
        warn(f"git diff failed (rc={diff.returncode}): {first_line}")
        return 0

    files = [f for f in diff.stdout.split("\x00") if f]
    if not files:
        # Nothing changed since the last commit: nothing to gate on.
        return 0

    rc, stdout, stderr = run_pre_commit(files)

    if rc is None:
        # Timeout or launch failure: the stderr tail carries the warn() line.
        print(stderr, file=sys.stderr)
        return 0

    if rc == 0:
        return 0

    # Tests failed: block the turn, show the exact errors on stderr.
    print(json.dumps({"decision": "block", "reason": BLOCK_REASON}))
    if stdout:
        print(stdout, file=sys.stderr)
    if stderr:
        print(stderr, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    sys.exit(main())
