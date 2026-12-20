#!/usr/bin/env python3
"""Check T — NO DISPUTE WITHOUT AN EXHAUSTION RECORD (8 Sep 2026, Derek: "you gave up").

A reading that says UNRESOLVED / DISPUTED / illegible is a claim: "the evidence does
not settle this." Until 8 Sep 2026 nothing tested that claim, so a reading could be
parked as disputed the moment two readers disagreed, written up as a finding, and
handed on. That happened to the word before 'Saml Hunter' in Samuel Hunter Senior's
1848 will: it was recorded UNRESOLVED and reported as settled-negative while the
obvious next move - find the same clerk writing the same word on a neighbouring page -
had never been made. It was made afterwards, on the user's insistence, and it changed
the finding.

Recording a dispute is not the same as exhausting the evidence. This check makes the
difference machine-visible.

THE LAW:
  A reading registered after the cutoff (media number > `cutoff_media`, matching the
  N/O/P/Q cutoff) whose text_read or note carries a dispute marker must also carry an
  `exhausted` object with three non-empty fields:

    same_hand_search   which other pages in the SAME HAND were searched for the same
                       word or letterform, and what was found. "None exists" is a
                       legal answer; not having looked is not.
    second_instance    whether the same word occurs elsewhere in THIS document, and
                       what it shows.
    independent_route  the route (an RT id, or a plain statement) that would settle
                       the underlying question WITHOUT the disputed word - because a
                       stuck word is only a blocker if nothing else can answer it.

  Any missing or empty field fails the publish.

Usage: python check_exhaustion.py <readings.json> [cutoff_media]
Exit 0 = clean. Exit 1 = at least one disputed reading with no exhaustion record.
The module exposes evaluate() for publish.py and integrity.py; it never writes.
"""
import json, re, sys

MARKERS = ("unresolved", "unresolvable", "disputed", "illegible", "cannot be resolved",
           "will not resolve", "does not resolve")
FIELDS = ("same_hand_search", "second_instance", "independent_route")
CUTOFF_MEDIA = 341


def _media_no(image):
    m = re.match(r"media/(\d+)_", str(image or ""))
    return int(m.group(1)) if m else None


def _is_disputed(r):
    blob = " ".join(str(r.get(k) or "") for k in ("text_read", "note")).lower()
    return any(m in blob for m in MARKERS)


def evaluate(readings, cutoff_media=CUTOFF_MEDIA):
    """Return a list of human-readable problems. Empty list = clean."""
    problems = []
    for r in readings:
        rid = r.get("reading_id", "<no id>")
        n = _media_no(r.get("image"))
        if n is None or n <= cutoff_media:
            continue                      # grandfathered, same line as checks N/O/P/Q
        if not _is_disputed(r):
            continue
        ex = r.get("exhausted")
        if not isinstance(ex, dict):
            problems.append(
                f"{rid}: records a dispute but carries no `exhausted` block. A dispute is a claim "
                f"that the evidence does not settle the word; it has to survive a search first. "
                f"Give same_hand_search, second_instance and independent_route.")
            continue
        missing = [f for f in FIELDS if not str(ex.get(f) or "").strip()]
        if missing:
            problems.append(f"{rid}: `exhausted` is missing or empty for: {', '.join(missing)}.")
    return problems


def main():
    readings = json.load(open(sys.argv[1], encoding="utf-8"))
    cutoff = int(sys.argv[2]) if len(sys.argv) > 2 else CUTOFF_MEDIA
    problems = evaluate(readings, cutoff)
    for p in problems:
        print("[T] " + p)
    print(f"check T: {len(problems)} disputed reading(s) without an exhaustion record")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
