#!/usr/bin/env python3
"""Check S - ATTRIBUTION (7 Sep 2026).

Every document that renders on a person's card must be attributed to that person
in the source's own `people` list, and a placement claimed `named` must have that
person's name in the document. This is the gate that stops a record landing on
the wrong person - the failure that put an 1935 Adam Bouse article on Alexis Bouse.

  record/sources.json entry:
    "people": [{"id": "P0062", "basis": "event"|"named"|"context"}, ...]
    - the complete set of people this document is attributed to, each with why:
      event   = an event on that person cites this document (verified reading);
      named   = the person is named in the document itself;
      context = deliberately attached though not named (spouse, household,
                cemetery, negative evidence, research candidate).

THE LAW (checked against the built persons_joined.json):
  1. every (person, document) that renders is in that document's people list;
  2. every person in a document's people list actually renders it (no stale);
  3. a `named` attribution has that person's name present in caption/transcription;
  4. every source_id a person renders resolves to a real source.

Usage: python check_attribution.py <persons_joined.json> <sources.json>
Exit 0 = clean. Exit 1 = a document sits on a person it is not attributed to.
"""
import json, re, sys, html


def _toks(name):
    n = re.sub(r"[^A-Za-z ]", " ", name or "")
    return [t.lower() for t in n.split() if len(t) >= 3]


def name_present(name, s):
    txt = html.unescape((s.get("caption") or "") + " " + (s.get("transcription") or "")).lower()
    tk = _toks(name)
    if not tk:
        return False
    sur, giv = tk[-1], tk[:-1]
    return (sur in txt) and (any(g in txt for g in giv) if giv else True)


def evaluate(persons, sources):
    src_by_id = {s["id"]: s for s in sources}
    name_by_id = {p["id"]: p.get("name", "?") for p in persons}
    rendered = {}
    errors = []
    for p in persons:
        for sid in (p.get("source_ids") or []):
            rendered.setdefault(sid, set()).add(p["id"])
            s = src_by_id.get(sid)
            if s is None:
                errors.append("%s: person %s (%s) renders it but NO such source exists in sources.json"
                              % (sid, p["id"], p.get("name", "?")))
                continue
            if p["id"] not in {e.get("id") for e in (s.get("people") or [])}:
                errors.append("%s: renders on %s (%s) who is NOT in the document's people list - "
                              "a document on a person it is not attributed to"
                              % (sid, p["id"], p.get("name", "?")))
    for s in sources:
        for e in (s.get("people") or []):
            pid, basis = e.get("id"), e.get("basis")
            if pid not in rendered.get(s["id"], set()):
                errors.append("%s: people lists %s (%s) but that person does not render it (stale attribution)"
                              % (s["id"], pid, name_by_id.get(pid, "unknown")))
            if basis == "named":
                nm = name_by_id.get(pid)
                if nm is None:
                    errors.append("%s: named attribution to %s but no such person on the chart" % (s["id"], pid))
                elif not name_present(nm, s):
                    errors.append("%s: attributed to %s (%s) as NAMED, but that name is not in the document - "
                                  "reclassify basis as context or remove" % (s["id"], pid, nm))
    return errors


def main(persons_path, sources_path):
    persons = json.load(open(persons_path, encoding="utf-8"))
    sources = json.load(open(sources_path, encoding="utf-8"))
    errors = evaluate(persons, sources)
    for x in errors:
        print("REFUSED " + x)
    if errors:
        print("RESULT: %d attribution violation(s) - publish refuses" % len(errors))
        return 1
    npl = sum(len(s.get("people") or []) for s in sources)
    print("RESULT: every rendered document is attributed to the person it names or contextualises (%d placements)" % npl)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
