#!/usr/bin/env python3
"""reader_isolation.py — spawn a BLIND reader with no repo context.

Two contamination vectors, one harness (report sections 3.5/3.6):
  * context leak — Claude Code injects the last five commit subjects into
    every non-Explore subagent; commit subjects once named a target person
    and a whole route's reads were quarantined. Fix: run the reader from a
    TEMP directory (no git metadata to inherit) with --bare (no hooks, no
    CLAUDE.md, no MCP discovery).
  * fake independence — under Z.ai routing every alias maps to GLM, so the
    two reader families would be one model. Fix: refuse to spawn unless the
    routing config is Anthropic-direct (checked at spawn time, both env var
    and ~/.claude/settings.json).

    python tools/reader_isolation.py "question for the blind reader" \\
        --image C:\\...\\crop.jpg [--model opus]

The image is COPIED into the temp dir under a neutral name (run-folder names
and media filenames are injected context too — engineering debt 23).
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
SETTINGS = Path.home() / ".claude" / "settings.json"


def routing_is_zai() -> bool:
    if "z.ai" in os.environ.get("ANTHROPIC_BASE_URL", ""):
        return True
    try:
        env = json.loads(SETTINGS.read_text(encoding="utf-8")).get("env", {})
        return "z.ai" in str(env.get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        return False


def neutral_name(src: Path) -> str:
    ext = src.suffix or ".jpg"
    return "item" + ext.lower()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--image", required=True)
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=None, help="save reply to this path")
    a = ap.parse_args()

    if routing_is_zai():
        print("REFUSE: model routing is Z.ai — every reader would be GLM and "
              "two-family independence would be fake. Reader work waits for "
              "Anthropic routing (run tools/preflight_routing.py).")
        return 1

    img = Path(a.image)
    if not img.exists():
        print(f"REFUSE: no image at {img}")
        return 1

    # a question may not carry the answer (rule 26a, word-boundary aware —
    # engineering debt 24 was the naive substring version)
    leak = re.findall(r"\b(expected|should read|probably reads|we think|"
                      r"the name is)\b", a.question, re.I)
    if leak:
        print(f"REFUSE: the question pre-states an answer ({leak[0]!r}). "
              "Blind means blind.")
        return 1

    with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
        dest = Path(d) / neutral_name(img)
        shutil.copy2(img, dest)
        prompt = (
            f"{a.question}\n\nThe image {dest.name} is open in the current "
            f"directory. Read it at full resolution. Transcribe exactly what "
            f"is written. If a word is uncertain, mark it [?] — never guess. "
            f"You have no other context about this document; that is "
            f"intentional.")
        # NOTE: no --bare — on claude 2.1.221 --bare skips credential loading
        # entirely ("Not logged in", measured). The temp-dir cwd alone removes
        # the repo context (no .git, no CLAUDE.md, no project hooks/settings).
        cmd = ["claude", "-p", prompt,
               "--append-system-prompt",
               "You are a blind reader. You never receive target answers. "
               "Transcribe only what is visibly written; mark uncertainty "
               "as [?]. Do not speculate about names or dates."]
        if a.model:
            cmd += ["--model", a.model]
        p = subprocess.run(cmd, cwd=d, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
        reply = p.stdout
        if a.out:
            Path(a.out).write_text(reply, encoding="utf-8")
            print(f"reply saved to {a.out}")
        else:
            print(reply)
        return p.returncode


if __name__ == "__main__":
    sys.exit(main())
