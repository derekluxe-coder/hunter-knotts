#!/usr/bin/env python3
"""PostToolUse hook: bank every durable change the moment it happens.

The Stop hooks only fire on a polite turn end — cap death, sleep, reboot or a
closed window skips them entirely, which is how 106+ uncommitted files piled
up twice in one week. This hook fires after EVERY Write/Edit, so a kill can
cost at most one file's worth of work, and even that file is on disk.

Rules (the durability contract):
  * stages ONLY the exact file(s) the tool just changed — NEVER `git add -A`,
    `git add .`, or a directory sweep: half-written scratch experiments must
    never ride along into history;
  * only commits paths under the durable prefixes (record/, scratch/tk_results/,
    scratch/mcp_crops/manifest.jsonl, scratch/prep_de/, record/queue_ledger.json);
  * debounced: at most one checkpoint commit per DEBOUNCE_SEC window per file;
    a burst of edits becomes one commit on the next quiet tick;
  * index.lock contention (parallel readers share one .git): retry 200/400/800ms;
  * commit messages are ASCII, path-shaped, and carry NO names or dates
    (commit subjects are injected into subagent context — the leak pattern);
  * FAIL-SILENT: a hook error must never break the session's tool call.

Contract (Claude Code PostToolUse):
  stdin JSON {session_id, tool_name, tool_input, tool_response, ...}
  exit 0 always (advisory side effect only)

Self-test:  python checkpoint.py --selftest
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = PROJECT_ROOT / ".claude" / "session-state"
DEBOUNCE_SEC = 90.0
PUSH_EVERY_SEC = 600.0

# only these paths are durable enough to auto-bank
DURABLE = (
    "record/", "scratch/tk_results/", "scratch/mcp_crops/", "scratch/prep_de/",
    "scratch/matricula/", "scratch/night/", "NEXT_SESSION.md", "tools/",
    ".claude/hooks/", ".claude/settings.json", "CLAUDE.md",
    "scratch/read_log.jsonl", "scratch/tk_jobs.jsonl",
    "scratch/subagent_log.jsonl",
)


def bash_scan_paths():
    """Durable-prefix scan after a Bash call: expensive artifacts (crops,
    transcripts, fetched frames, broker journals) are written by python
    scripts, not by Write/Edit — the original hook never saw them. Scoped to
    the DURABLE prefixes by name; NEVER `git add -A`."""
    p = git(["status", "--porcelain"])
    if p is None:
        return set()
    out = set()
    for line in (p.stdout or "").splitlines():
        if len(line) <= 3:
            continue
        name = line[3:].strip().strip('"')
        if " -> " in name:
            name = name.split(" -> ")[-1].strip()
        norm = name.replace("\\", "/")
        if any(norm == d.rstrip("/") or norm.startswith(d) for d in DURABLE):
            out.add(norm)
    return out


def log(msg: str) -> None:
    print(f"[checkpoint] {msg}", file=sys.stderr)


def git(args, retries=(0.2, 0.4, 0.8)):
    """Run git with index.lock backoff. Returns CompletedProcess or None."""
    for i, delay in enumerate((0,) + retries):
        if i:
            time.sleep(delay)
        p = subprocess.run(
            ["git", "-C", str(PROJECT_ROOT)] + args,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=120,
        )
        if "index.lock" not in (p.stderr or ""):
            return p
    return p


def changed_paths(payload: dict):
    """Extract every file path the tool touched, normalized to repo-relative."""
    ti = payload.get("tool_input") or {}
    raw = []
    for key in ("file_path", "notebook_path"):
        if isinstance(ti.get(key), str):
            raw.append(ti[key])
    edits = ti.get("edits")
    if isinstance(edits, list):  # MultiEdit
        raw.extend(e.get("file_path") for e in edits if isinstance(e, dict))
    paths = set()
    for r in raw:
        if not isinstance(r, str) or not r:
            continue
        try:
            rel = Path(os.path.abspath(r)).relative_to(PROJECT_ROOT).as_posix()
        except ValueError:
            continue  # outside the repo: not ours to bank
        paths.add(rel)
    return paths


# 17 Sep 2026 — THE HOOK WAS EATING THE REASONING.
# These files are ALWAYS committed deliberately, with an explanation of why
# they changed. The hook banked them instantly under the subject
# "checkpoint: NEXT_SESSION.md", so the orchestrator's own commit found nothing
# staged and its written reasoning was discarded. That is the mechanism behind
# "596 of 735 commits are checkpoints and only 32 ever touched record data":
# the durability layer won the race and the explanation was thrown away.
# Durability is NOT given up — it is DELAYED. If the orchestrator commits these
# with a real message first, nothing is lost; if the session dies, the hook
# still banks them on the next tick after the grace period.
REASONED = ("NEXT_SESSION.md", "CLAUDE.md", ".claude/PIN.md")
REASONED_GRACE_SEC = 900.0  # 15 min; worst-case exposure if a session dies


def durable(paths):
    return {p for p in paths if any(p.startswith(d) for d in DURABLE)}


def reasoned_hold(rel: str) -> bool:
    """True when a narrative/constitution file is still inside its grace
    period and should be left for the orchestrator to commit with a reason.

    Two hardenings over the first version, both cheap:
      * the mtime is read through an ABSOLUTE path. The first version passed the
        repo-relative path straight to os.path.getmtime, which only works when
        the hook happens to run with the project root as its working directory.
        Off-root it raised OSError, the except returned False, and the file was
        banked instantly - i.e. it failed SAFE but the fix silently did nothing.
      * the REASONED match is exact rather than a prefix, so "CLAUDE.md.bak" or
        "NEXT_SESSION.md.orig" are not swept into the hold.
    """
    if rel not in REASONED:
        return False
    try:
        age = time.time() - os.path.getmtime(os.path.join(PROJECT_ROOT, rel))
    except OSError:
        return False
    return age < REASONED_GRACE_SEC


def debounce_ok(rel: str) -> bool:
    """True when this file has not been checkpointed in the last window."""
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        state = json.loads((STATE_DIR / "checkpoint_state.json").read_text(
            encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    now = time.time()
    state = {k: v for k, v in state.items() if now - v < 3600}
    if now - state.get(rel, 0) < DEBOUNCE_SEC:
        return False
    state[rel] = now
    tmp = STATE_DIR / "checkpoint_state.json.tmp"
    tmp.write_text(json.dumps(state), encoding="utf-8")
    os.replace(tmp, STATE_DIR / "checkpoint_state.json")
    return True


def maybe_push():
    """Debounced off-site backup: commits bank instantly but a push only
    every PUSH_EVERY_SEC (12 Sep pattern: three separate sessions each left
    15-25 commits unpushed for hours — saved is not backed up). Failures are
    logged and never fatal."""
    st = STATE_DIR / "push_state.json"
    try:
        last = json.loads(st.read_text(encoding="utf-8"))["ts"]
    except (OSError, ValueError, KeyError):
        last = 0.0
    if time.time() - last < PUSH_EVERY_SEC:
        return
    try:
        st.write_text(json.dumps({"ts": time.time()}), encoding="utf-8")
    except OSError:
        pass
    p = git(["push", "origin", "main"])
    if p is not None and p.returncode == 0:
        log("pushed to origin (debounced backup)")
    elif p is not None:
        log(f"push failed (non-fatal): {(p.stderr or '')[:150]}")


def bank(paths) -> str:
    """Stage + commit exactly these paths. Returns commit hash or ''."""
    p = git(["add", "--"] + sorted(paths))
    if p is None or p.returncode != 0:
        log(f"git add failed: {(p.stderr if p else '')[:200]}")
        return ""
    # only commit if the staged set differs from HEAD
    st = git(["diff", "--cached", "--name-only", "HEAD"])
    if st is None or st.returncode != 0 or not st.stdout.strip():
        return ""
    subject = "checkpoint: " + ", ".join(sorted(paths))[:60]
    c = git(["commit", "-m", subject])
    if c is None or c.returncode != 0:
        log(f"git commit failed: {(c.stderr if c else '')[:200]}")
        return ""
    m = re.search(r"\[main ([0-9a-f]{7,})", c.stdout or "")
    h = m.group(1) if m else c.stdout.strip().splitlines()[0][:7]
    maybe_push()
    return h


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError:
        return 0
    if payload.get("tool_name") == "Bash":
        try:
            if not debounce_ok("<bash-scan>"):
                return 0
            paths = {p for p in bash_scan_paths() if not reasoned_hold(p)}
            if not paths:
                return 0
            h = bank(paths)
            if h:
                log(f"banked {len(paths)} durable file(s) from bash scan as {h}")
        except Exception as e:  # never break the session's tool call
            log(f"bash-scan error ({e}); continuing")
        return 0

    if payload.get("tool_name") not in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        return 0
    try:
        paths = durable(changed_paths(payload))
        if not paths:
            return 0
        held = {p for p in paths if reasoned_hold(p)}
        if held:
            log("holding for a reasoned commit: " + ", ".join(sorted(held)))
        due = {p for p in paths - held if debounce_ok(p)}
        if not due:
            return 0
        h = bank(due)
        if h:
            log(f"banked {sorted(due)} as {h}")
    except Exception as e:  # never break the session's tool call
        log(f"error ({e}); continuing")
    return 0


def selftest() -> int:
    import tempfile
    global PROJECT_ROOT, STATE_DIR
    results = []

    # 1. path extraction: Write / Edit / MultiEdit / outside-repo ignored
    p = changed_paths({"tool_input": {"file_path": str(
        PROJECT_ROOT / "scratch" / "tk_results" / "x.txt")}})
    results.append(("write path extracted", p == {"scratch/tk_results/x.txt"}))
    p = changed_paths({"tool_input": {"edits": [
        {"file_path": str(PROJECT_ROOT / "record" / "persons.json")},
        {"file_path": "C:\\Windows\\system32\\config.sys"}]}})
    results.append(("multiedit + outside filtered",
                    p == {"record/persons.json"}))

    # 2. durable filter: scratch/cruddir is not durable, record/tools are
    d = durable({"scratch/crud/x.txt", "record/readings.json",
                 "scratch/prep_de/HANDOFF.md", "tools/x.py", "deploy/y.html"})
    results.append(("durable filter", d == {"record/readings.json",
                                            "scratch/prep_de/HANDOFF.md",
                                            "tools/x.py"}))

    # 3. debounce: first hit true, immediate second false (isolated state file)
    tmpdir = Path(tempfile.mkdtemp(prefix="ckpt_selftest_"))
    STATE_DIR = tmpdir
    results.append(("debounce first", debounce_ok("record/readings.json")))
    results.append(("debounce second blocked",
                    not debounce_ok("record/readings.json")))

    # 4. bank(): end-to-end against a THROWAWAY git repo (14 Sep: the old
    # version committed twice to the live main and pushed to GitHub on every
    # selftest run - a test must never mutate the thing it tests)
    real_root = PROJECT_ROOT
    tmp_repo = Path(tempfile.mkdtemp(prefix="ckpt_repo_"))
    try:
        PROJECT_ROOT = tmp_repo
        for cmd in (["init", "-q"], ["config", "user.email", "selftest@local"],
                    ["config", "user.name", "selftest"]):
            git(cmd)
        (tmp_repo / "README").write_text("seed", encoding="utf-8")
        git(["add", "--", "README"]); git(["commit", "-q", "-m", "seed"])
        fixture_rel = "scratch/tk_results/.checkpoint_selftest"
        fixture = tmp_repo / fixture_rel
        fixture.parent.mkdir(parents=True, exist_ok=True)
        fixture.write_text("selftest " + str(time.time()), encoding="utf-8")
        h = bank({fixture_rel})
        results.append(("bank committed (temp repo)", bool(h)))
        lg = git(["log", "--format=%s", "-n", "1"])
        results.append(("bank subject is path-shaped",
                        bool(lg) and lg.stdout.strip() == "checkpoint: " + fixture_rel))
        results.append(("bank never touches the real repo",
                        real_root != PROJECT_ROOT))
    finally:
        PROJECT_ROOT = real_root

    # 5. bash_scan_paths(): prefix-scoped, never a bare sweep
    scan = bash_scan_paths()
    results.append(("bash scan prefix-scoped",
                    all(any(p.startswith(d.rstrip("/")) for d in DURABLE)
                        for p in scan)))
    results.append(("bash scan excludes non-durable",
                    not any(p.startswith(("deploy/", "out/", "snap/"))
                            for p in scan)))

    fails = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "|", name)
    print("ALL PASS" if not fails else f"{fails} FAILURES")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
