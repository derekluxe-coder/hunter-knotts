#!/usr/bin/env python3
"""growth_queue.py — the chart's GAPS, computed from the record (5 Sep 2026).

Why this exists: RESUME.md's "next three targets" are computed from conflicts.json,
so every session was handed PROBLEMS and never GAPS. Derek's goal is a complete
chart. This lists, from the record and nothing else:
  (1) every empty parent slot beside a person already on the chart, nearest
      generation first — with what the record already holds for the child
      (the events to work FROM) and any logged negative search for that slot;
  (2) every chart person with NO sourced event at all.
Read-only. Printed by tools/session_start.py; run alone for the full list:
    python tools/growth_queue.py            # top 25 slots + all undocumented people
    python tools/growth_queue.py --all
"""
import json, os, sys, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")

GERMAN = re.compile(r"humprechtshausen|mechenried|reichmannshausen|franconia|bavaria|bayern|"
                    r"w[üu]rzburg|matricula|eydhausen|wienenm", re.I)

def _load(name, default):
    p = os.path.join(REC, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default

def build():
    pj = _load("persons_joined.json", [])
    events = _load("events.json", [])
    negatives = _load("negatives.json", [])
    conflicts = _load("conflicts.json", [])
    chart = {}
    for p in pj:
        for a in (p.get("ahn") or []):
            try:
                chart[int(a)] = p
            except (TypeError, ValueError):
                pass
    by_ahn = {}
    for e in events:
        by_ahn.setdefault(e.get("person_ahn"), []).append(e)
    neg_by_ahn = {}
    for n in negatives:
        a = n.get("ahn")
        if isinstance(a, int):
            neg_by_ahn.setdefault(a, []).append(n)
    open_conf = {}
    for c in conflicts:
        st = str(c.get("status") or "").upper()
        if not any(w in st for w in ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED")):
            a = c.get("subject_ahn")
            if isinstance(a, int):
                open_conf.setdefault(a, []).append(c.get("conflict_id"))

    slots = []
    for a, p in sorted(chart.items()):
        evs = by_ahn.get(a, [])
        blob = " ".join(str(e.get("place") or "") + " " + str(e.get("basis") or "") for e in evs)
        side_hint = "German (Matricula)" if GERMAN.search(blob + " " + str(p.get("name"))) else "American (FamilySearch/NARA/county)"
        types = sorted({e.get("type") for e in evs if e.get("type")})
        for side, s in (("father", 2 * a), ("mother", 2 * a + 1)):
            if s in chart:
                continue
            negs = [n for n in neg_by_ahn.get(s, []) + neg_by_ahn.get(a, [])
                    if side in str(n.get("searched_for") or "").lower() + str(n.get("text") or "").lower()
                    or n.get("ahn") == s]
            slots.append({
                "slot": s, "generation": s.bit_length(), "side": side,
                "child_ahn": a, "child": p.get("name"),
                "child_events": types,
                "child_has_events": bool(evs),
                "route_hint": side_hint,
                "negatives_logged": [n.get("negative_id") for n in negs if n.get("negative_id")],
                "child_open_conflicts": open_conf.get(a, []),
            })
    # Derek's stated line priorities (record/priorities.json) come first, in his order:
    # a slot is on a priority line if its child is the named person or that person's
    # ancestor (child_ahn >> k == named ahn for some k >= 0).
    pri = [x.get("ahn") for x in (_load("priorities.json", {}) or {}).get("lines", []) if isinstance(x.get("ahn"), int)]
    def _rank(r):
        for i, a in enumerate(pri):
            c = r["child_ahn"]
            while c >= a:
                if c == a:
                    return i
                c >>= 1
        return len(pri)
    for r in slots:
        r["priority_rank"] = _rank(r)
        r["priority_line"] = r["priority_rank"] < len(pri)
    slots.sort(key=lambda r: (r["priority_rank"], r["generation"], r["slot"]))
    def _urank(a):
        for i, x in enumerate(pri):
            c = a
            while c >= x:
                if c == x:
                    return i
                c >>= 1
        return len(pri)
    undocumented = [{"ahn": a, "name": p.get("name"), "generation": a.bit_length(),
                     "living": bool(p.get("living")), "priority_line": _urank(a) < len(pri)}
                    for a, p in sorted(chart.items(), key=lambda kv: (_urank(kv[0]), kv[0])) if not by_ahn.get(a)]
    return {"chart_persons": len(chart), "empty_slots": slots, "undocumented_chart_persons": undocumented}

def print_queue(q, limit=25):
    print(f"GROWTH QUEUE — computed from record/ (chart persons {q['chart_persons']}; "
          f"empty parent slots beside them {len(q['empty_slots'])}; "
          f"chart persons with no sourced event {len(q['undocumented_chart_persons'])})")
    print("  slot  gen side    child ahn  child                          route              child's events on file / negatives   (* = Derek's priority lines, record/priorities.json)")
    for r in q["empty_slots"][:limit]:
        ev = ",".join(r["child_events"]) if r["child_events"] else "NONE"
        neg = (" neg:" + ",".join(r["negatives_logged"])) if r["negatives_logged"] else ""
        conf = (" conflict:" + ",".join(r["child_open_conflicts"])) if r["child_open_conflicts"] else ""
        print(("* " if r.get("priority_line") else "  ") + f"{r['slot']:5d}  {r['generation']:2d} {r['side']:7s} {r['child_ahn']:5d}      "
              f"{str(r['child'])[:30]:30s} {r['route_hint'][:18]:18s} {ev[:40]}{neg}{conf}")
    if len(q["empty_slots"]) > limit:
        print(f"  ... {len(q['empty_slots']) - limit} more (python tools/growth_queue.py --all)")
    print("  UNDOCUMENTED chart persons (no sourced event; document them or they stay UNVERIFIED):")
    print("  " + "; ".join(("* " if u.get("priority_line") else "") + f"{u['ahn']} {u['name']}" + (" (living)" if u["living"] else "")
                           for u in q["undocumented_chart_persons"]))

if __name__ == "__main__":
    q = build()
    if "--json" in sys.argv:
        print(json.dumps(q, ensure_ascii=False, indent=1))
    else:
        print_queue(q, limit=(10**6 if "--all" in sys.argv else 25))
