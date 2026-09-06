#!/usr/bin/env python3
"""night_report.py — what a run attempted and what came of it, PER LINE, from the record.

The close-out report used to be narrated. This computes it:
  * for every priority line (record/priorities.json) and for the standing dig: the routes
    written since the run began (record/routes_log.jsonl), the documents registered
    (sources with `captured` in the window), the events added, the negatives logged,
    the identity blocks and reviews recorded;
  * slots FILLED (a new chart person whose ahn was an empty slot at the start), and
    a line with NO route written in the window is printed as NOT ATTEMPTED - which is
    the finding the round-robin rule exists to expose.

    python tools/night_report.py --since 2026-09-06T01:00:00 [--persons-before out/_tmp/persons_before.json]
    python tools/night_report.py --hours 7
Read-only. Prints text for the report; writes nothing.
"""
import argparse, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")


def _load(n, default):
    p = os.path.join(REC, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def _line_of(ahn, lines):
    for i, L in enumerate(lines):
        base = L.get("ahn")
        c = ahn
        while isinstance(base, int) and c >= base:
            if c == base:
                return i
            c >>= 1
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since")
    ap.add_argument("--hours", type=float)
    ap.add_argument("--persons-before", help="a copy of record/persons.json taken at the start of the run (for FILLED slots)")
    a = ap.parse_args()
    if a.since:
        since = a.since
    elif a.hours:
        since = (dt.datetime.now() - dt.timedelta(hours=a.hours)).isoformat(timespec="seconds")
    else:
        print("need --since or --hours"); return 2
    pri = _load("priorities.json", {}) or {}
    lines = pri.get("lines", [])
    routes = []
    lp = os.path.join(REC, "routes_log.jsonl")
    if os.path.exists(lp):
        for ln in open(lp, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln)
                if str(r.get("ts", "")) >= since:
                    routes.append(r)
    sources = [s for s in _load("sources.json", []) if str(s.get("captured") or "") >= since]
    persons = _load("persons.json", [])
    before = set()
    if a.persons_before and os.path.exists(a.persons_before):
        before = {p["ahn"][0] for p in json.load(open(a.persons_before, encoding="utf-8")) if p.get("ahn")}
    now_ahn = {p["ahn"][0]: p for p in persons if p.get("ahn")}
    filled = sorted(x for x in now_ahn if before and x not in before)
    idents = [b for b in _load("identities.json", []) if str(b.get("established") or "") >= since[:10]]
    reviews = [r for r in _load("reviews.json", []) if str(r.get("date") or "") >= since[:10]]
    negs = [n for n in _load("negatives.json", []) if str(n.get("date") or "") >= since[:10]]

    print(f"NIGHT REPORT — since {since}")
    print(f"  routes written {len(routes)} · documents captured {len(sources)} · identity blocks {len(idents)} · "
          f"reviews {len(reviews)} ({sum(1 for r in reviews if r.get('decoy_caught'))} valid, {sum(1 for r in reviews if not r.get('decoy_caught'))} void) · negatives {len(negs)}")
    print(f"  slots FILLED (new chart persons): {filled if before else '(no persons_before snapshot given)'}")
    for i, L in enumerate(lines):
        rs = [r for r in routes if isinstance(r.get("person_ahn"), int) and _line_of(r["person_ahn"], lines) == i]
        fs = [x for x in filled if _line_of(x, lines) == i]
        tag = "NOT ATTEMPTED" if not rs else f"{len(rs)} route(s)"
        print(f"  line {i+1} {str(L.get('name'))[:40]:40s} {tag:14s} filled {fs if fs else '-'}")
        for r in rs:
            print(f"      {r.get('route_id')} slot {r.get('slot')} -> {str(r.get('record'))[:70]}")
    for sd in pri.get("standing", []):
        rs = [r for r in routes if r.get("slot") == sd.get("slot")]
        print(f"  standing dig slot {sd.get('slot')} ({str(sd.get('name'))[:40]}): {'NOT ATTEMPTED' if not rs else str(len(rs)) + ' route(s)'}")
    for s in sources:
        print(f"  captured {s['id']}  route {s.get('route_id')}  at {s.get('captured')}")
    for n in negs:
        print(f"  negative {n.get('negative_id')}: {str(n.get('searched_for'))[:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
