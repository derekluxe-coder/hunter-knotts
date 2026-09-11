#!/usr/bin/env python3
"""preflight_routing.py — refuse record work under non-Anthropic routing.

The night runner and any record session MUST verify, at launch time, that
requests go to Anthropic. Under Z.ai every subagent alias maps to GLM, so the
two reader families are the same model and any registered reading would carry
fake independence. Sources checked, in order:
  1. ANTHROPIC_BASE_URL in this process's environment
  2. ~/.claude/settings.json -> env.ANTHROPIC_BASE_URL (what a NEW Claude Code
     window will inherit; open windows keep their launch-time routing)

Exit codes: 0 = Anthropic-direct (safe), 1 = non-Anthropic (abort), 2 = usage.

    python tools/preflight_routing.py            # print + exit
    python tools/preflight_routing.py --quiet    # exit code only
"""

import json
import os
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
SETTINGS = Path.home() / ".claude" / "settings.json"


def current_routing():
    env_url = os.environ.get("ANTHROPIC_BASE_URL", "")
    file_url = ""
    try:
        file_url = str(json.loads(SETTINGS.read_text(encoding="utf-8"))
                       .get("env", {}).get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        pass
    return env_url, file_url


def main() -> int:
    quiet = "--quiet" in sys.argv
    env_url, file_url = current_routing()
    env_bad = "z.ai" in env_url
    file_bad = "z.ai" in file_url
    bad = env_bad or file_bad
    if not quiet:
        print("routing preflight")
        print(f"  env  ANTHROPIC_BASE_URL : {env_url or '(anthropic-direct)'}"
              f"{'  <-- Z.AI' if env_bad else ''}")
        print(f"  file ~/.claude/settings : {file_url or '(anthropic-direct)'}"
              f"{'  <-- Z.AI' if file_bad else ''}")
        if bad:
            print("  VERDICT: NON-ANTHROPIC ROUTING — record work ABORTS.")
            print("           (under Z.ai every reader is GLM: two-family")
            print("            consensus would be fake; deploys/collection may)")
            print("            continue, registrations may not.)")
        else:
            print("  VERDICT: anthropic-direct — record work may proceed.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
