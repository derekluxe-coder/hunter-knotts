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


def claude_exe() -> str | None:
    """Resolve the CLI to a real file BEFORE spawning it.

    15 Sep 2026: every dispatch through this script died on Windows with
    "[WinError 2] The system cannot find the file specified". The reader was
    never asked and no reply was ever possible, yet the failure looked
    nothing like a reader problem. CAUSE: the npm shim on this machine is
    claude.CMD (plus an extensionless shell script), and CreateProcess --
    unlike a shell -- does NOT apply PATHEXT, so argv[0]="claude" resolves to
    nothing. shutil.which DOES apply PATHEXT and finds claude.CMD.
    Diagnosed while dispatching the step-1 second reader; without this the
    credit-blocked Fable lane and a broken spawn path are indistinguishable.
    """
    return shutil.which("claude")


# Reply bodies that prove the reader never read anything. A transcript
# carrying one of these is a dispatch failure wearing a reading's clothes --
# collect would score it as a control failure and scar the reader in
# reliability.json for a reason that has nothing to do with its eyes
# (the 13 Sep incident recorded as 22.13(8)).
FAILURE_SIGNATURES = (
    "out of usage credits",
    "rate_limit",
    "may not exist or you may not have access",
    "not logged in",
    "invalid api key",
    "authentication_error",
    "credit balance is too low",
)


def reply_is_unusable(reply: str, returncode: int, require: str | None):
    """Return a refusal reason, or None if the reply may be saved.

    22.13(8) left this OWED: reader_isolation must refuse to write
    transcript.txt on a non-zero reader exit or on a reply that never read an
    image. Until it did, the standing mitigation was "EYE EVERY TRANSCRIPT
    BEFORE collect" -- a human step that only works while a human is looking.
    """
    if returncode != 0:
        return f"reader exited {returncode}"
    if not reply.strip():
        return "reader returned an empty reply"
    low = reply.lower()
    for sig in FAILURE_SIGNATURES:
        if sig in low:
            return f"reply is an error body, not a reading ({sig!r})"
    if require and not re.search(require, reply):
        return (f"reply does not match the protocol the caller requires "
                f"(--require-regex {require!r}) — it did not answer the ask")
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?", default=None)
    # 13 Sep 2026: --image repeats. The certification conveyor's runs are
    # THREE images (two control words, then the target) and the engine's own
    # prompt.txt names them c1/c2/t1 and dictates the FINAL CONTROLS line the
    # answer parser reads back. A single-image reader could not carry that
    # protocol, so certify reads were being dispatched outside this harness --
    # i.e. outside the temp-dir isolation and the Z.ai refusal that are the
    # whole point of it. Engine folder names (c1/c2/t1) are already neutral,
    # so they are copied across unchanged and prompt.txt stays valid verbatim.
    ap.add_argument("--image", required=True, action="append")
    ap.add_argument("--prompt-file", default=None,
                    help="use this file's text VERBATIM as the prompt (the "
                         "reading engine's prompt.txt); mutually exclusive "
                         "with a positional question")
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=None, help="save reply to this path")
    a = ap.parse_args()

    if not a.question and not a.prompt_file:
        print("REFUSE: need a question or --prompt-file")
        return 1

    if routing_is_zai():
        print("REFUSE: model routing is Z.ai — every reader would be GLM and "
              "two-family independence would be fake. Reader work waits for "
              "Anthropic routing (run tools/preflight_routing.py).")
        return 1

    imgs = [Path(p) for p in a.image]
    for img in imgs:
        if not img.exists():
            print(f"REFUSE: no image at {img}")
            return 1

    if a.prompt_file:
        pf = Path(a.prompt_file)
        if not pf.exists():
            print(f"REFUSE: no prompt file at {pf}")
            return 1
        question = pf.read_text(encoding="utf-8")
    else:
        question = a.question

    # a question may not carry the answer (rule 26a, word-boundary aware —
    # engineering debt 24 was the naive substring version)
    leak = re.findall(r"\b(expected|should read|probably reads|we think|"
                      r"the name is)\b", question, re.I)
    if leak:
        print(f"REFUSE: the question pre-states an answer ({leak[0]!r}). "
              "Blind means blind.")
        return 1

    with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
        # An engine run folder ships its key OUTSIDE the folder, but copy
        # defensively: only the images named on the command line cross over.
        names = []
        for img in imgs:
            dest = Path(d) / (img.name if len(imgs) > 1 else neutral_name(img))
            shutil.copy2(img, dest)
            names.append(dest.name)
        if a.prompt_file:
            # verbatim: the engine wrote this prompt and parses the reply it asks for
            prompt = (f"{question}\n\nThe image file(s) {', '.join(names)} are in "
                      f"the current directory. Read them at full resolution. You "
                      f"have no other context about this document; that is "
                      f"intentional.")
        else:
            prompt = (
                f"{question}\n\nThe image {names[0]} is open in the current "
                f"directory. Read it at full resolution. Transcribe exactly what "
                f"is written. If a word is uncertain, mark it [?] — never guess. "
                f"You have no other context about this document; that is "
                f"intentional.")
        # NOTE: no --bare — on claude 2.1.221 --bare skips credential loading
        # entirely ("Not logged in", measured). The temp-dir cwd alone removes
        # the repo context (no .git, no CLAUDE.md, no project hooks/settings).
        # --allowedTools Read: without it the reader cannot open the crops it
        # was spawned to read (reading_engine's own spawn path passes the same).
        cmd = ["claude", "-p", prompt,
               "--allowedTools", "Read",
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
