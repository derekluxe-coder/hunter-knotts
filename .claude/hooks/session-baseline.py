#!/usr/bin/env python3
"""SessionStart hook: snapshot the record's state as the progress baseline.

Writes .claude/session-state/<session_id>.json — the baseline the Stop-time
progress-gate.py compares against. Slot semantics come from the machine's own
counting (tools/night_report.py): FILLED = a new chart ahn in persons.json,
CLOSED = a negatives.json change, BLOCKED = an identities.json change.

Fail-safe by design: on ANY error this exits 0 without writing, and a missing
baseline makes progress-gate allow. Never blocks a session.
"""

import datetime as dt
import hashlib
import json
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


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
        sid = payload.get("session_id")
        if not isinstance(sid, str) or not sid:
            return 0
        safe_sid = re.sub(r"[^A-Za-z0-9_-]", "_", sid)[:64]

        persons = load(REC / "persons.json", [])
        snapshot = {
            "ts": dt.datetime.now().isoformat(timespec="seconds"),
            "head": sh("git", "rev-parse", "HEAD").strip(),
            "porcelain": sh("git", "status", "--porcelain"),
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
        print(f"[session-baseline] could not snapshot ({e}); "
              f"progress gate will allow", file=sys.stderr)
    return 0  # a SessionStart hook must never block


if __name__ == "__main__":
    sys.exit(main())
