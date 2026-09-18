#!/usr/bin/env python3
"""conclude.py - the FOURTH way a slot may close: a graded conclusion.

WHY THIS EXISTS
---------------
Measured on 17 Sep 2026: the chart grew for seven days, the reliability
machinery was built on 11 Sep, and record/events.json did not change again for
the next six days. queue-ledger movements over the project's whole life: ZERO.
Slots closed: ZERO. Negatives that close a slot: ZERO of 46.

The cause was not a broken tool. It was the definition of done. A slot could be
filled ONLY by a document naming the relationship for that person, and
"PROBABLE links never extend the chart". For American records before 1850 that
bar is reachable perhaps one time in five; the other four times the correct
genealogical answer is a reasoned conclusion drawn across several documents.
So the only thing the machine could still emit was a negative - and that is
exactly what it emitted, for six days.

WHAT THIS CHANGES, AND WHAT IT REFUSES TO CHANGE
------------------------------------------------
A graded conclusion may close a slot and may extend the chart at PROBABLE. It
is NOT a licence to guess. Every one of these is refused:

  * fewer than MIN_DOCS registered documents cited (default 2)
  * a cited document that is not in record/sources.json
  * no alternative candidate excluded, with its own reason
  * an argument shorter than MIN_ARGUMENT_CHARS
  * a hedge word anywhere in the argument (hedges hide gaps)
  * no statement of what would overturn it

So the standard becomes the ordinary professional one - a written argument from
cited evidence, with the alternatives addressed - instead of "a single document
says it outright, or the ancestor is unreachable forever".

A conclusion is PROVISIONAL BY CONSTRUCTION. It records what would overturn it,
it is rendered at PROBABLE and never at CONFIRMED, and withdrawing one is a
normal act, not an emergency:  conclude.py withdraw --id GC001 --why "..."

    python tools/conclude.py new --slot 128 --ahn 128 --relationship "father of ahn 64" \\
        --proposes "..." --doc media/383_... --doc media/155_... \\
        --argument "..." --excludes "candidate|why|evidence" \\
        --overturned-by "..."
    python tools/conclude.py validate [--id GC001]
    python tools/conclude.py show
    python tools/conclude.py withdraw --id GC001 --why "..."
    python tools/conclude.py --selftest
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "record"
OUT = REC / "conclusions.json"

MIN_DOCS = 2
MIN_ARGUMENT_CHARS = 400
MIN_EXCLUDED = 1

# same hedge list the coverage gate uses: a hedge in an argument hides the gap
# it is standing in for
HEDGE = re.compile(
    r"\b(essentially|virtually|substantially|broadly|mostly|most of|"
    r"nearly all|almost all|probably just|clearly the|obviously|"
    r"must be|surely|no doubt|certainly the)\b", re.I)

# a conclusion may never be dressed up as proof
BANNED_GRADES = {"CONFIRMED", "PROVEN", "CERTAIN"}


def _load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


# Where a registered media path actually resolves. There is NO media/ directory
# at the repo root; every path in sources.json is relative to one of these.
_MEDIA_BASES = ("deploy/main", "snap/main")


def _on_disk(rel):
    rel = str(rel or "").replace("\\", "/")
    return any((ROOT / b / rel).exists() for b in _MEDIA_BASES)


def _sources():
    """Registered documents that ALSO EXIST ON DISK.

    18 Sep 2026 — THIS GATE ACCEPTED A DOCUMENT THAT DOES NOT EXIST, and it was
    found by an adversarial check of a survey rather than by the gate itself.
    It compared a citation against sources.json membership only. But
    record/sources.json registers `media/census_1950_ed3442_sh24.jpg`, which is
    present under NEITHER deploy/main/media NOR snap/main/media - so a graded
    conclusion could cite a file nobody holds, validate clean, and close an
    ancestor slot on it.

    This is the same defect the orchestrator was caught on 17 Sep, when it
    invented a filename in a conflict citation and the gate passed it because
    nothing validated that citations resolve. That hole was closed in
    publish.py for conflicts; it was still open here, in the tool that performs
    the NEWEST and least-tested kind of closure. A gate that checks a name
    against a list, and never against the world, is checking spelling.

    A missing file is reported as a separate refusal from an unregistered one,
    because the two mean different things and need different fixes: one is a
    citation error, the other is a lost or never-captured image.
    """
    return {s.get("image") for s in _load(REC / "sources.json", [])
            if isinstance(s, dict) and _on_disk(s.get("image"))}


def _registered_but_absent():
    return {s.get("image") for s in _load(REC / "sources.json", [])
            if isinstance(s, dict) and s.get("image") and not _on_disk(s.get("image"))}


def _conclusions():
    return _load(OUT, [])


def _next_id(rows):
    n = 0
    for r in rows:
        m = re.match(r"GC(\d+)$", str(r.get("conclusion_id") or ""))
        if m:
            n = max(n, int(m.group(1)))
    return f"GC{n + 1:03d}"


def validate_one(row, known_docs):
    """Return a list of refusal strings. Empty list == acceptable."""
    bad = []
    cid = row.get("conclusion_id", "?")
    if row.get("withdrawn"):
        return []  # a withdrawn conclusion is inert, not invalid

    grade = str(row.get("grade") or "").upper()
    if grade in BANNED_GRADES:
        bad.append(f"{cid}: grade {grade} is not available to a conclusion - "
                   f"a reasoned inference is PROBABLE, never CONFIRMED")
    elif grade != "PROBABLE":
        bad.append(f"{cid}: grade must be PROBABLE, got {grade!r}")

    docs = [d for d in (row.get("documents") or []) if str(d).strip()]
    if len(docs) < MIN_DOCS:
        bad.append(f"{cid}: cites {len(docs)} document(s); a conclusion needs "
                   f"at least {MIN_DOCS} registered documents")
    _absent = _registered_but_absent()
    for d in docs:
        if d in _absent:
            bad.append(f"{cid}: cites {d}, which IS registered in "
                       f"record/sources.json but DOES NOT EXIST under "
                       f"deploy/main/ or snap/main/. A conclusion may not rest "
                       f"on an image nobody holds - capture it, or withdraw the "
                       f"citation. (Registration is not possession.)")
        elif d not in known_docs:
            bad.append(f"{cid}: cites {d}, which is not registered in "
                       f"record/sources.json - a conclusion may only rest on "
                       f"documents the record actually holds")

    arg = str(row.get("argument") or "")
    if len(arg) < MIN_ARGUMENT_CHARS:
        bad.append(f"{cid}: argument is {len(arg)} chars; at least "
                   f"{MIN_ARGUMENT_CHARS} are required. State the reasoning, "
                   f"not the answer")
    m = HEDGE.search(arg)
    if m:
        bad.append(f"{cid}: argument uses the hedge {m.group(0)!r}. Hedges hide "
                   f"gaps - name the gap instead")

    exc = [e for e in (row.get("alternatives_excluded") or [])
           if isinstance(e, dict) and str(e.get("candidate") or "").strip()
           and str(e.get("why") or "").strip()]
    if len(exc) < MIN_EXCLUDED:
        bad.append(f"{cid}: excludes {len(exc)} alternative(s); at least "
                   f"{MIN_EXCLUDED} must be named WITH a reason. A conclusion "
                   f"that has not addressed the competing candidate is a guess")

    if not str(row.get("overturned_by") or "").strip():
        bad.append(f"{cid}: no overturned_by. A conclusion that cannot be "
                   f"falsified is not a conclusion")

    if not str(row.get("relationship") or "").strip():
        bad.append(f"{cid}: no relationship stated")
    if row.get("slot") is None:
        bad.append(f"{cid}: no slot")
    return bad


def validate(which=None, quiet=False):
    rows = _conclusions()
    known = _sources()
    if which:
        rows = [r for r in rows if r.get("conclusion_id") == which]
        if not rows:
            print(f"no such conclusion: {which}")
            return 2
    problems = []
    for r in rows:
        problems.extend(validate_one(r, known))
    if not quiet:
        live = [r for r in rows if not r.get("withdrawn")]
        print(f"{len(rows)} conclusion(s), {len(live)} live")
        for p in problems:
            print("  REFUSED " + p)
        if not problems:
            print("  all conclusions well-formed")
    return 1 if problems else 0


def new(a):
    rows = _conclusions()
    known = _sources()
    excluded = []
    for raw in (a.excludes or []):
        parts = [p.strip() for p in raw.split("|")]
        excluded.append({
            "candidate": parts[0] if parts else "",
            "why": parts[1] if len(parts) > 1 else "",
            "evidence": parts[2] if len(parts) > 2 else "",
        })
    row = {
        "conclusion_id": _next_id(rows),
        "date": a.date or dt.date.today().isoformat(),
        "slot": a.slot,
        "ahn": a.ahn if a.ahn is not None else a.slot,
        "relationship": a.relationship,
        "proposes": a.proposes,
        "grade": "PROBABLE",
        "documents": a.doc or [],
        "events_cited": a.event or [],
        "argument": a.argument,
        "alternatives_excluded": excluded,
        "overturned_by": a.overturned_by,
        "route_ids": a.route or [],
        "negatives_relied_on": a.negative or [],
    }
    problems = validate_one(row, known)
    if problems:
        print("REFUSED - the conclusion was not written:")
        for p in problems:
            print("  " + p)
        return 2
    rows.append(row)
    write_atomic(str(OUT), rows)
    print(f"{row['conclusion_id']} written (PROBABLE) for slot {row['slot']}: "
          f"{row['relationship']}")
    print(f"  close the slot with: python tools/queue_ledger.py close "
          f"--slot {row['slot']} --via {row['conclusion_id']}")
    return 0


def withdraw(a):
    rows = _conclusions()
    for r in rows:
        if r.get("conclusion_id") == a.id:
            r["withdrawn"] = {"date": dt.date.today().isoformat(), "why": a.why}
            write_atomic(str(OUT), rows)
            print(f"{a.id} withdrawn: {a.why}")
            print("  NOTE: withdrawing does not reopen the slot by itself - "
                  "re-seed the queue ledger.")
            return 0
    print(f"no such conclusion: {a.id}")
    return 2


def show():
    rows = _conclusions()
    if not rows:
        print("no conclusions yet. This is the fourth way a slot may close; "
              "see the module docstring for why it exists.")
        return 0
    for r in rows:
        flag = " [WITHDRAWN]" if r.get("withdrawn") else ""
        print(f"{r.get('conclusion_id')}  slot {r.get('slot')}  "
              f"{r.get('grade')}{flag}  {r.get('relationship')}")
        print(f"    proposes : {str(r.get('proposes'))[:90]}")
        print(f"    documents: {len(r.get('documents') or [])} | "
              f"excluded: {len(r.get('alternatives_excluded') or [])} | "
              f"argument: {len(str(r.get('argument') or ''))} chars")
    return 0


def selftest():
    """Every refusal path is triggered deliberately."""
    known = {"media/1_a.jpg", "media/2_b.jpg"}
    good = {
        "conclusion_id": "GC001", "slot": 128, "relationship": "father of ahn 64",
        "grade": "PROBABLE", "documents": ["media/1_a.jpg", "media/2_b.jpg"],
        "argument": "x" * MIN_ARGUMENT_CHARS,
        "alternatives_excluded": [{"candidate": "A", "why": "b", "evidence": "c"}],
        "overturned_by": "a will naming another father",
    }
    cases = [
        ("well-formed", good, 0),
        ("one document only",
         dict(good, documents=["media/1_a.jpg"]), 1),
        ("unregistered document",
         dict(good, documents=["media/1_a.jpg", "media/nope.jpg"]), 1),
        ("no excluded alternative",
         dict(good, alternatives_excluded=[]), 1),
        ("excluded without a reason",
         dict(good, alternatives_excluded=[{"candidate": "A", "why": ""}]), 1),
        ("argument too short", dict(good, argument="too short"), 1),
        ("hedge in the argument",
         dict(good, argument="It is essentially certain. " + "x" * MIN_ARGUMENT_CHARS), 1),
        ("no overturned_by", dict(good, overturned_by=""), 1),
        ("graded CONFIRMED", dict(good, grade="CONFIRMED"), 1),
        ("withdrawn is inert", dict(good, documents=[], withdrawn={"why": "x"}), 0),
    ]
    fails = 0
    for label, row, expect_problems in cases:
        got = validate_one(row, known)
        ok = (len(got) > 0) == bool(expect_problems)
        if not ok:
            fails += 1
        print(f"  {'PASS' if ok else 'FAIL'} | {label}"
              + (f"  -> {got[0][:70]}" if got else ""))
    print("ALL PASS" if not fails else f"{fails} FAILURE(S)")
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    n = sub.add_parser("new")
    n.add_argument("--slot", type=int, required=True)
    n.add_argument("--ahn", type=int)
    n.add_argument("--relationship", required=True)
    n.add_argument("--proposes", required=True)
    n.add_argument("--argument", required=True)
    n.add_argument("--overturned-by", dest="overturned_by", required=True)
    n.add_argument("--doc", action="append", help="registered media id (repeatable)")
    n.add_argument("--event", action="append")
    n.add_argument("--negative", action="append")
    n.add_argument("--route", action="append")
    n.add_argument("--excludes", action="append",
                   help="candidate|why|evidence (repeatable)")
    n.add_argument("--date")

    v = sub.add_parser("validate")
    v.add_argument("--id")

    sub.add_parser("show")

    w = sub.add_parser("withdraw")
    w.add_argument("--id", required=True)
    w.add_argument("--why", required=True)

    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.cmd == "new":
        return new(a)
    if a.cmd == "validate":
        return validate(a.id)
    if a.cmd == "withdraw":
        return withdraw(a)
    if a.cmd == "show":
        return show()
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
