#!/usr/bin/env python3
"""SessionStart hook: snapshot the record's state as the progress baseline.

Writes .claude/session-state/<session_id>.json — the baseline the Stop-time
progress-gate.py compares against. Slot semantics come from the machine's own
counting (tools/night_report.py): FILLED = a new chart ahn in persons.json,
CLOSED = a negatives.json change, BLOCKED = an identities.json change.

This hook never blocks a session START: on ANY error it exits 0 without
writing. But a missing baseline no longer lets a session STOP clean - since
27 Sep progress_gate_v2 treats it as "scope unknown" and asks for a session
report or BREAK_GLASS (fail closed). LIMIT, stated so it is not overclaimed:
if a later SessionStart for the same session (compact, resume) succeeds, it
writes the first snapshot THEN, and changes made before that point are not
counted - a failure here is visible at stop only until such a restart.

One snapshot per session (27 Sep): a later SessionStart for the same session
id (compact, resume) KEEPS the first one. KNOWN TRADE-OFF, chosen on purpose:
a session resumed after a pause is compared against its FIRST start, so
record/ commits other sessions made while it was paused are charged to it
(the escape is a session report); the alternative - re-baselining - silently
forgave the session's own edits from before the compaction.
"""

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# .claude/hooks/session-baseline.py -> project root is two levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REC = PROJECT_ROOT / "record"
STATE_DIR = PROJECT_ROOT / ".claude" / "session-state"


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
    try:
        return subprocess.run(
            cmd, cwd=str(PROJECT_ROOT), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=60,
        ).stdout
    except Exception:
        return ""


def file_sha256(path: Path):
    """Content fingerprint of a working-tree file, None if absent/unreadable.
    MUST stay identical to progress_gate_v2.file_sha256: the two are compared."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def record_dirty_fingerprints(root: Path = PROJECT_ROOT) -> dict:
    """{path: sha256} for every record/ file already uncommitted at session start.

    27 Sep 2026: the progress gate blamed a session for record/ edits made by
    an EARLIER session - they sat uncommitted when this session started, and
    the checkpoint hook committed them on this session's first Bash call, so
    they appeared in the baseline-head..HEAD diff. The gate cannot tell
    pre-existing dirt from this session's work by NAME (a pre-dirty file may
    also be edited again), so it gets the CONTENT at session start: a pre-dirty
    file counts as this session's change only if its content moved since.
    Paths come NUL-separated and unquoted (-z, core.quotepath=false): git
    otherwise escapes a non-ASCII name into octal, a path that names no file,
    and its fingerprint was always None. --no-renames lists both sides of a
    rename. Returns None (not {}) if git fails, so the gate falls back to its
    legacy path instead of reading an empty list as "nothing was dirty".
    """
    try:
        p = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--porcelain=v1",
             "-z", "-uall", "--no-renames", "--", "record"],
            cwd=str(root), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=60)
        if p.returncode != 0:
            return None
    except Exception:
        return None
    return {e[3:]: file_sha256(root / e[3:])
            for e in p.stdout.split("\0") if len(e) > 3}


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
        sid = payload.get("session_id")
        if not isinstance(sid, str) or not sid:
            return 0
        safe_sid = re.sub(r"[^A-Za-z0-9_-]", "_", sid)[:64]

        # 27 Sep 2026: SessionStart fires again on compact / resume with the
        # SAME session_id, and this used to OVERWRITE the snapshot - so every
        # record/ edit the session made before a compaction became
        # "pre-existing" and the progress gate stopped counting it (fail open,
        # found by an adversarial review). The FIRST snapshot of a session is
        # the baseline; a later SessionStart for the same id keeps it.
        if (STATE_DIR / f"{safe_sid}.json").exists():
            try:  # still in use: keep it clear of the 7-day sweep below
                os.utime(STATE_DIR / f"{safe_sid}.json", None)
            except OSError:
                pass
            print(f"[session-baseline] keeping the first snapshot for this session "
                  f"({payload.get('source', 'restart')}); not re-baselining", file=sys.stderr)
            return 0

        persons = load(REC / "persons.json", [])
        snapshot = {
            "ts": dt.datetime.now().isoformat(timespec="seconds"),
            "ts_epoch": dt.datetime.now().timestamp(),
            "head": sh("git", "rev-parse", "HEAD").strip(),
            "porcelain": sh("git", "status", "--porcelain"),
            "record_dirty_sha256": record_dirty_fingerprints(PROJECT_ROOT),
            "person_ahns": sorted({
                p["ahn"][0] for p in persons
                if isinstance(p, dict) and isinstance(p.get("ahn"), list)
                and p["ahn"] and isinstance(p["ahn"][0], int)
            }),
            "negatives_hash": canon_hash(load(REC / "negatives.json", [])),
            "identities_hash": canon_hash(load(REC / "identities.json", [])),
            "routes_count": sum(
                1 for line in open(REC / "routes_log.jsonl", encoding="utf-8")
                if line.strip()
            ) if (REC / "routes_log.jsonl").exists() else 0,
        }

        STATE_DIR.mkdir(parents=True, exist_ok=True)
        # pre-create the night-report dir so the progress gate's satisfy-step
        # is a single redirect, not a mkdir plus a redirect
        (PROJECT_ROOT / ".claude" / "session-reports").mkdir(parents=True, exist_ok=True)
        tmp = STATE_DIR / f".{safe_sid}.tmp"
        tmp.write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
        tmp.replace(STATE_DIR / f"{safe_sid}.json")

        # keep the dir from growing forever: drop baselines older than 7 days
        cutoff = dt.datetime.now() - dt.timedelta(days=7)
        for old in STATE_DIR.glob("*.json"):
            try:
                if dt.datetime.fromtimestamp(old.stat().st_mtime) < cutoff:
                    old.unlink()
            except OSError:
                pass
    except Exception as e:
        print(f"[session-baseline] could not snapshot ({e}); the progress gate will "
              f"ask for a session report or BREAK_GLASS at stop", file=sys.stderr)
    return 0  # a SessionStart hook must never block


if __name__ == "__main__":
    sys.exit(main())
