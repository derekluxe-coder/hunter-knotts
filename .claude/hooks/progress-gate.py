#!/usr/bin/env python3
"""Stop hook: a session that touched record/ must not end having resolved zero
slots, unless it files a night report. This is the PROGRESS gate that
"Claude outputs/why-i-will-not.md" section 7 says is missing: a hard stop that
does not depend on the session remembering anything.

Blocks (exit 2 + {"decision": "block", "reason": ...}) ONLY when ALL of:
  - this session changed files under record/ (working tree or committed since
    the SessionStart baseline),
  - zero slots resolved since the baseline (FILLED: new chart ahn in
    persons.json; CLOSED: negatives.json changed; BLOCKED: identities.json
    changed — the machine's own counting, tools/night_report.py),
  - no night report artifact for this session
    (.claude/session-reports/<session_id>.txt).

ALWAYS allows (exit 0) when: stop_hook_active is true (loop guard), the
session made no record/ changes, tools/night_owner.py reports ACTIVE (another
session owns the record), the baseline is missing or unreadable, or ANY
internal check errors. This gate FAILS OPEN — it must never brick a session.
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

# .claude/hooks/progress-gate.py -> project root is two levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REC = PROJECT_ROOT / "record"
STATE_DIR = PROJECT_ROOT / ".claude" / "session-state"
REPORT_DIR = PROJECT_ROOT / ".claude" / "session-reports"
NIGHT_OWNER = PROJECT_ROOT / "tools" / "night_owner.py"


def warn(msg: str) -> None:
    print(f"[progress-gate] {msg}", file=sys.stderr)


def canon_hash(obj) -> str:
    return hashlib.sha1(
        json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def load(path: Path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def sh(*cmd) -> str:
    return subprocess.run(
        cmd, cwd=str(PROJECT_ROOT), capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=60,
    ).stdout


def porcelain_names(text: str):
    """File paths from `git status --porcelain` output (both sides of a rename)."""
    names = set()
    for line in text.splitlines():
        if len(line) > 3:
            entry = line[3:]
            if " -> " in entry:
                names.update(t.strip() for t in entry.split(" -> ") if t.strip())
            else:
                names.add(entry.strip().strip(chr(34)))
    return names


def session_record_changes(baseline: dict) -> bool:
    """True if files under record/ changed since the baseline: committed
    (baseline HEAD..HEAD now) or in the working tree now but not at start."""
    now_porcelain = sh("git", "status", "--porcelain")
    changed = porcelain_names(now_porcelain) - porcelain_names(
        baseline.get("porcelain", ""))

    head_at_start = baseline.get("head", "")
    if head_at_start:
        diff = sh("git", "diff", "--name-only", head_at_start, "HEAD")
        changed |= {line.strip() for line in diff.splitlines() if line.strip()}

    return any(n.startswith("record/") or n.startswith("record" + chr(92))
               for n in changed)


def night_owner_active() -> bool:
    """True when another session owns the record (night_owner exit 1)."""
    if not NIGHT_OWNER.exists():
        return False
    try:
        proc = subprocess.run(
            [sys.executable, str(NIGHT_OWNER)],
            cwd=str(PROJECT_ROOT), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=120,
        )
        return proc.returncode == 1
    except Exception:
        return False  # cannot determine: do not let this block anything


def slots_resolved(baseline: dict):
    """Slots FILLED/CLOSED/BLOCKED since the baseline, per the machine's own
    counting (tools/night_report.py). Returns (filled_ahns, closed, blocked)."""
    persons = load(REC / "persons.json", [])
    now_ahns = {
        p["ahn"][0] for p in persons
        if isinstance(p, dict) and isinstance(p.get("ahn"), list)
        and p["ahn"] and isinstance(p["ahn"][0], int)
    }
    base_ahns = set(baseline.get("person_ahns", []))
    filled = sorted(now_ahns - base_ahns) if base_ahns else []

    closed = (canon_hash(load(REC / "negatives.json", []))
              != baseline.get("negatives_hash"))
    blocked = (canon_hash(load(REC / "identities.json", []))
               != baseline.get("identities_hash"))
    return filled, closed, blocked


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            warn(f"unparseable payload, allowing: {raw[:200]!r}")
            return 0
        if not isinstance(payload, dict):
            warn("non-object payload, allowing")
            return 0

        if payload.get("stop_hook_active"):
            return 0  # loop guard: this gate already blocked once

        sid = payload.get("session_id")
        if not isinstance(sid, str) or not sid:
            return 0
        safe_sid = re.sub(r"[^A-Za-z0-9_-]", "_", sid)[:64]

        baseline_path = STATE_DIR / f"{safe_sid}.json"
        baseline = load(baseline_path, None)
        if not isinstance(baseline, dict) or not baseline:
            warn(f"no baseline snapshot for this session; allowing")
            return 0

        if not session_record_changes(baseline):
            return 0  # nothing under record/ touched: nothing to gate

        if night_owner_active():
            warn("night_owner reports ACTIVE (another session owns the record); allowing")
            return 0

        if (REPORT_DIR / f"{safe_sid}.txt").exists():
            return 0  # the session filed its night report

        filled, closed, blocked = slots_resolved(baseline)
        if filled or closed or blocked:
            return 0  # real progress: at least one slot moved

        since = baseline.get("ts", "")
        reason = (
            "Progress gate: this session changed files under record/ but resolved "
            "zero slots (no chart person added, no negative logged, no identity "
            "block recorded) and filed no night report. To end the session, either "
            "resolve a slot (FILL a chart person, log a negative, or record an "
            "identity block), or file the night report: "
            f"python tools/night_report.py --since {since} "
            f"> .claude/session-reports/{safe_sid}.txt"
        )
        print(json.dumps({"decision": "block", "reason": reason}))
        sys.exit(2)
    except Exception as e:
        warn(f"internal error ({e}); failing open")
        return 0


if __name__ == "__main__":
    sys.exit(main())
