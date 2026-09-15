#!/usr/bin/env python3
"""PreToolUse hook (GLOBAL): refuse to run ANY tool when the session was
launched outside the hunter-knotts project folder.

WHY (Derek, 11 Sep 2026, ~1 AM): a session launched from C:\\Users\\derek loads
no project hooks - no guard, no gates - while Claude can still cd into the
project and work. The harness protects the project only once inside it; the
front door was ungated. This hook IS the front door.

Contract: stdin JSON {tool_name, tool_input, cwd, ...}; stdout deny JSON on
wrong cwd; silent exit 0 otherwise. Fails open on anything unparseable.

STAGED COPY, 13 Sep 2026 — install over C:\\Users\\derek\\.claude\\hooks\\launch-guard.py.
Written here because the project guard (correctly) refuses writes outside the
project root, and routing around a guard denial with another tool is not a
thing this session does. Verified by tools/launch_guard_selftest.py.
"""

import json
import os
import sys
import tempfile

PROJECT = r"C:\Users\derek\hunter-knotts"

# 13 Sep 2026 — the ONE hole punched in this guard, and it is a pinhole.
# tools/reader_isolation.py spawns blind readers from a system temp dir ON
# PURPOSE: a reader that can see the repo inherits CLAUDE.md and the last five
# commit subjects, which is the contamination vector the reliability build
# exists to remove. This guard (added the same day) then denied those readers
# every tool, so the sanctioned blind-reader path could not read a single
# pixel - measured 13 Sep, when a blind opus reader returned "unresolvable"
# for every control because Read was refused in its own temp folder.
# The exception is therefore: the Read tool ONLY, from a temp directory named
# hk_blind_* ONLY. No Bash, no Write, no Edit, no other tool, and nothing at
# all from any other folder outside the project. A blind reader may look at
# the crops copied in beside it, and may do nothing else, anywhere.
BLIND_PREFIX = "hk_blind_"
BLIND_TOOLS = {"Read"}


def _temp_roots():
    roots = []
    for r in (tempfile.gettempdir(), os.environ.get("TEMP"), os.environ.get("TMP")):
        if r:
            try:
                roots.append(os.path.abspath(r).casefold())
            except (OSError, ValueError):
                pass
    return roots


def in_blind_temp_dir(cwd):
    """True for a reader_isolation temp folder, whatever the tool."""
    try:
        full = os.path.abspath(cwd)
    except (OSError, ValueError):
        return False
    if not os.path.basename(full).casefold().startswith(BLIND_PREFIX):
        return False
    low = full.casefold()
    return any(low.startswith(r + os.sep) for r in _temp_roots())


def is_blind_reader_dir(cwd, tool_name):
    """True only for the Read tool inside a reader_isolation temp folder."""
    if tool_name not in BLIND_TOOLS:
        return False
    return in_blind_temp_dir(cwd)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))
    return 0


def main():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError:
        return 0  # unparseable: fail open
    if not isinstance(payload, dict):
        return 0
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd.strip():
        return 0  # no cwd in payload: nothing to judge, fail open
    try:
        inside = os.path.abspath(cwd).casefold().startswith(
            os.path.abspath(PROJECT).casefold() + os.sep) or \
            os.path.abspath(cwd).casefold() == os.path.abspath(PROJECT).casefold()
    except (OSError, ValueError):
        return 0
    if inside:
        return 0
    if is_blind_reader_dir(cwd, payload.get("tool_name")):
        return 0
    # 15 Sep 2026 — SAME DECISION, DIFFERENT WORDS, AND THE WORDS WERE THE BUG.
    # A blind reader typically reaches for Bash or Glob before Read. It then
    # met the message below: "the project harness is NOT armed, and no work may
    # happen from here. Close this window and start correctly." A careful
    # reader obeys that - it concluded it was in the wrong place, reported "no
    # images reached me" and "no file paths were given" (while three absolute
    # paths sat in its own prompt) and declined the reading entirely. Proved by
    # controlled comparison: the identical briefing with this guard inactive
    # (cwd inside the project) completes the read and transcribes both
    # controls. Briefing the reader harder did NOT fix it; the denial text
    # outranks the prompt. So the blind sandbox gets told the truth about
    # itself instead. NOTHING IS PERMITTED HERE THAT WAS NOT PERMITTED BEFORE:
    # Read is still the only allowed tool, still only in an hk_blind_* temp
    # dir, and launch_guard_selftest.py pins every DENY case unchanged.
    if in_blind_temp_dir(cwd):
        return deny(
            "You are in a BLIND-READER SANDBOX and this is expected, not a "
            "misconfiguration. Read is the ONLY tool available here, and it "
            "WORKS - the files you were asked to read are already on disk in "
            "this directory. Use Read on them and answer the question you were "
            "given. Do NOT relaunch, do NOT change directory, do NOT try to "
            "diagnose this, and do NOT decline the task: the empty surroundings "
            "and this denial are deliberate, so that your reading is not "
            "influenced by any other context. Only '{}' was refused.".format(
                payload.get("tool_name") or "that tool"))
    return deny(
        "WRONG LAUNCH FOLDER ({}). This session started outside "
        "C:\\Users\\derek\\hunter-knotts, so the project harness - guard, "
        "gates, everything - is NOT armed, and no work may happen from here. "
        "Close this window and start correctly: double-click "
        "'START HUNTER-KNOTTS' on the Desktop, or run: "
        "cd C:\\Users\\derek\\hunter-knotts; claude --dangerously-skip-permissions. "
        "If you genuinely intended a different project, this guard is why "
        "nothing runs; say so and it can be adjusted.".format(cwd)
    )


if __name__ == "__main__":
    sys.exit(main())
