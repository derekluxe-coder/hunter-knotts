#!/usr/bin/env python3
"""Stop hook: corrections Derek gives mid-session must be absorbed into
NEXT_SESSION.md before the session may end.

THE RULE (from Derek, 11 Sep 2026, after catching the thread-following gap):
"Adding another sentence is just prose. My catches must never need catching
twice." This gate hardcodes the accounting for that rule: if the human sent
any message beyond the opening prompt during this session, then NEXT_SESSION.md
must have been modified AFTER the last such message. The judgment of WHAT to
write remains the session's; the gate only refuses to let the session close
with an unabsorbed correction.

Fail-open by design: if the transcript cannot be found, parsed, or carries no
timestamps, the gate allows the stop. It can never brick a session.

Contract (Claude Code Stop hook):
- stdin  JSON {session_id, transcript_path?, stop_hook_active, ...}
- stdout {"decision": "block", "reason": "..."} + exit 2 to block
"""

import glob
import json
import os
import sys
from datetime import datetime, timezone

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NEXT_SESSION = os.path.join(PROJECT_ROOT, "NEXT_SESSION.md")
PROJECTS_DIR = os.path.join(os.path.expanduser("~"), ".claude", "projects")
GRACE_SEC = 120  # transcript timestamps and file mtimes come from different clocks


def warn(msg):
    print("[corrections-gate] %s" % msg, file=sys.stderr)


def find_transcript(session_id, hinted):
    """Locate the session transcript jsonl: the hinted path first, then a
    project-store search keyed by session id."""
    if hinted and os.path.exists(hinted):
        return hinted
    if not session_id:
        return None
    for path in glob.glob(os.path.join(PROJECTS_DIR, "**", "%s.jsonl" % session_id),
                          recursive=True):
        return path
    return None


NOISE_MARKERS = (
    "[Request interrupted", "task-notification", "system-reminder",
    "<system-", "[Attached", "Media omitted",
    # 14 Sep recurrence: slash-command echoes, their stdout, skill loads and
    # hook feedback are user-role entries too (4 of the 5 "human messages"
    # that blocked the infra audit session were these)
    "<command-name>", "<command-message>", "<local-command-",
    "Stop hook feedback:", "[CONSTRAINT PIN",
)

# 17 Sep 2026 — A QUESTION IS NOT A CATCH.
# This gate keyed on the COUNT of real human messages, so ANY second message
# fired it: a clarifying question, an acknowledgement, even a one-word "Go."
# Recorded false fires: 22.9, 22.10, 22.12 — and three more in a single session
# on 17 Sep, one of which blocked the hand-back while the session was standing
# by for the very permission it had asked for. That is the gate defeating its
# own purpose, which is "his catches must never need catching twice."
#
# A message is treated as NON-corrective only when it is SHORT and is plainly a
# question or an acknowledgement/authorisation. Everything else — anything of
# substance, at or above the length threshold — still counts as a correction,
# so the gate fails toward recording. Checked against this session's own
# transcript: it skips "Go.", "...correct? Just making sure...", and "what can
# I expect to happen...", and still fires on the bloat/audit message.
SHORT_MSG_CHARS = 300

# 17 Sep, second pass — TWO HOLES IN THE FIRST VERSION, BOTH FOUND BY ASKING
# WHAT IT WOULD WRONGLY SKIP RATHER THAN WHAT IT WOULD CATCH.
#
# (1) "no", "nope", "stop" and "wait" were in this set. A bare "No." can be the
#     most load-bearing thing Derek ever says - it is a veto, not an
#     acknowledgement - and skipping it is precisely the failure this gate
#     exists to prevent. They are removed. An affirmation is safe to skip
#     because it adds no instruction; a refusal is not.
# (2) a SHORT QUESTION was skipped wholesale, but a challenge is usually phrased
#     as one: "Why are you still using the wrong county?" is a correction
#     wearing a question mark. So a short question is only skipped when it
#     carries no challenge marker.
ACK_OR_AUTH = {
    "go", "go ahead", "yes", "yep", "yeah", "y", "ok", "okay", "k", "sure",
    "proceed", "continue", "do it", "make it so", "confirmed", "correct",
    "thanks", "thank you", "ty", "great", "good", "nice", "perfect",
    "sounds good", "agreed", "approved",
}

# a short question containing any of these is a CHALLENGE, and challenges are
# corrections however politely they are punctuated
CHALLENGE = (
    "why are you", "why did you", "why is", "why isn't", "why aren't",
    "why would you", "why not", "aren't you", "arent you", "shouldn't you",
    "shouldnt you", "didn't you", "didnt you", "don't you", "dont you",
    "are you sure", "is that right", "really?", "what happened to",
    "instead of", "thought you", "said you", "i asked", "again?",
    "still ", "wrong", "mistake", "no doubt", "respect",
)


def is_corrective(text):
    """True when a human message plausibly carries a correction to absorb.

    Fails SAFE in three ways: an unknown shape counts; anything at or above the
    length threshold counts; and a short question counts if it challenges.
    """
    t = " ".join(text.split())
    low = t.lower()
    bare = t.strip().strip(".!,").lower()
    if bare in ACK_OR_AUTH:
        return False
    if any(c in low for c in CHALLENGE):
        return True  # a challenge is a correction, question mark or not
    if len(t) < SHORT_MSG_CHARS and "?" in t:
        return False  # a short question that asks rather than challenges
    return True


def human_messages(path):
    """(count, last_epoch_or_None) of REAL human messages in the transcript:
    user-role entries whose content is plain text, not tool results AND not
    harness noise (task notifications / system reminders / attachments —
    12 Sep defect: the gate counted 17 'human messages' of which 16 were
    system noise, forcing a fake corrections sweep)."""
    count, last = 0, None
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user":
                    continue
                msg = d.get("message") or {}
                if msg.get("role") != "user":
                    continue
                if d.get("isMeta"):
                    continue  # harness-injected turn (skill body, caveat)
                c = msg.get("content")
                if isinstance(c, list) and any(
                        isinstance(b, dict) and b.get("type") == "tool_result"
                        for b in c):
                    continue
                text = ""
                if isinstance(c, str):
                    text = c
                elif isinstance(c, list):
                    text = " ".join(b.get("text", "") for b in c
                                    if isinstance(b, dict)
                                    and b.get("type") == "text")
                if not text.strip():
                    continue
                if any(m in text for m in NOISE_MARKERS):
                    continue  # harness noise, not Derek
                if not is_corrective(text):
                    continue  # a question/ack/authorisation is not a catch
                count += 1
                ts = d.get("timestamp")
                if ts:
                    try:
                        dt = datetime.fromisoformat(
                            str(ts).replace("Z", "+00:00"))
                        epoch = dt.timestamp() if dt.tzinfo else dt.replace(
                            tzinfo=timezone.utc).timestamp()
                        last = epoch if last is None else max(last, epoch)
                    except ValueError:
                        pass
    except OSError as e:
        warn("could not read transcript (%s); gate skipped" % e)
        return 0, None
    return count, last


def main():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError:
        warn("unparseable payload, letting turn complete")
        return 0
    if not isinstance(payload, dict):
        return 0
    if payload.get("stop_hook_active"):
        return 0  # loop guard: never block twice in one turn

    transcript = find_transcript(payload.get("session_id"),
                                 payload.get("transcript_path"))
    if not transcript:
        warn("no transcript found; gate skipped")
        return 0

    count, last = human_messages(transcript)
    if count <= 1 or last is None:
        # opener only, or no usable timestamps: nothing to enforce
        return 0

    try:
        absorbed_at = os.path.getmtime(NEXT_SESSION)
    except OSError:
        absorbed_at = 0.0

    if absorbed_at + GRACE_SEC >= last:
        return 0  # the standing file was written after the last correction

    reason = (
        "Corrections were given during this session ({} human messages; the "
        "latest after the standing file was last written). DEREK'S CATCHES ARE "
        "LOAD-BEARING: write every correction and clarification from this "
        "session into NEXT_SESSION.md - recorded AND weighed against the "
        "standing order and the gates. If a correction conflicts with the "
        "gates or the record's rules, record the conflict and the reasoning; "
        "the gates win. His input is evidence, not law, and his catches must "
        "never need catching twice.".format(count)
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 2


if __name__ == "__main__":
    sys.exit(main())
