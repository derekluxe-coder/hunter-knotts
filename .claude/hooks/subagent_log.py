#!/usr/bin/env python3
"""SubagentStop hook: one lineage line per finished subagent.

The observability gap (report 3.14 / Hermes-style lineage): completed
subagent work vanishes into context and is later evicted by compaction with
no durable trace. This hook appends a single jsonl line per subagent stop —
type, time, and the head of its final message — to scratch/subagent_log.jsonl
(the file is in the checkpoint hook's durable set, so lines are auto-banked).

Advisory only: never blocks, never edits the subagent's verdicts. The reading
engine's own control/answer pipeline remains the correctness authority.
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG = PROJECT_ROOT / "scratch" / "subagent_log.jsonl"


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            return 0
        last = str(payload.get("last_assistant_message") or "").strip()
        rec = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "agent_type": payload.get("agent_type", "?"),
            "agent_id": payload.get("agent_id", "?"),
            "stop_hook_active": bool(payload.get("stop_hook_active")),
            "final_head": last[:300],
        }
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[subagent_log] error ({e}); continuing", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
