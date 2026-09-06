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
    # 5 Sep 2026 (check R): a negative is only as closed as its strong controlled reads. Every
    # negative carries a computed strength label here; anything below STRONG is an open route,
    # and the legacy ones whose prose overclaims are listed by name so no session trusts them.
    neg_strength, overclaims = {}, []
    try:
        sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
        import check_negatives as _cn
        _rp = os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json")
        _runs = json.load(open(_rp, encoding="utf-8")) if os.path.exists(_rp) else []
        _pol = _load("policy.json", {}) or {}
        _e, _w, _rep = _cn.evaluate(negatives, _runs, _pol)
        neg_strength = {k: v["label"] for k, v in _rep.items()}
        overclaims = [w.split(":")[0] for w in _w if "LEGACY OVERCLAIM" in w]
    except Exception as _x:  # the queue must still print without the engine ledger
        neg_strength, overclaims = {}, [f"(strength unavailable: {_x!r})"]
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
                "negatives_logged": [f"{n.get('negative_id')}[{neg_strength.get(n.get('negative_id'), '?')}]" for n in negs if n.get("negative_id")],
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
    # ROUND-ROBIN across Derek's lines (5 Sep 2026 PM: "the Knotts side is being neglected,
    # as is my direct paternal line"): the top open slot of EVERY line comes before the
    # second slot of any line, so no line waits behind another line's easy records.
    # Within a line: nearest generation first. Non-priority slots follow, generation order.
    # record/policy.json -> schedule.round_robin turns this off (then: line order).
    rr = bool(((_load("policy.json", {}) or {}).get("schedule") or {}).get("round_robin", True))
    if rr and pri:
        lanes = [sorted([r for r in slots if r["priority_rank"] == i], key=lambda r: (r["generation"], r["slot"])) for i in range(len(pri))]
        ordered = []
        depth = 0
        while any(len(l) > depth for l in lanes):
            for i, l in enumerate(lanes):
                if len(l) > depth:
                    l[depth]["round"] = depth + 1
                    ordered.append(l[depth])
            depth += 1
        rest = sorted([r for r in slots if not r["priority_line"]], key=lambda r: (r["generation"], r["slot"]))
        slots = ordered + rest
    else:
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
    standing = (_load("priorities.json", {}) or {}).get("standing", [])
    veins = (_load("veins.json", {}) or {}).get("veins", [])
    open_veins = []
    for v in veins:
        if str(v.get("status", "open")).lower() != "open":
            continue
        units = v.get("units") or {}
        todo = [u for u, rec in units.items() if isinstance(rec, dict) and rec.get("status") == "not_read"]
        open_veins.append({"vein_id": v.get("vein_id"), "name": v.get("name"), "units_total": len(units),
                           "units_not_read": len(todo), "next_units": todo[:6], "targets": v.get("targets", [])})
    strength_counts = {}
    for v in neg_strength.values():
        strength_counts[v] = strength_counts.get(v, 0) + 1
    return {"chart_persons": len(chart), "empty_slots": slots, "undocumented_chart_persons": undocumented,
            "standing": standing, "open_veins": open_veins, "line_names": [x.get("name") for x in (_load("priorities.json", {}) or {}).get("lines", [])],
            "negatives_by_strength": strength_counts, "legacy_overclaims": overclaims}

def print_queue(q, limit=25):
    print(f"GROWTH QUEUE — computed from record/ (chart persons {q['chart_persons']}; "
          f"empty parent slots beside them {len(q['empty_slots'])}; "
          f"chart persons with no sourced event {len(q['undocumented_chart_persons'])})")
    for sd in q.get("standing") or []:
        print(f"  STANDING DIG (first {sd.get('minutes')} min of every run): slot {sd.get('slot')} — {sd.get('name')}")
        for rt in sd.get("routes") or []:
            print(f"      route: {rt}")
    for v in q.get("open_veins") or []:
        print(f"  VEIN {v['vein_id']} {v['name']}: {v['units_not_read']} of {v['units_total']} units not read; next {v['next_units']}")
    if q.get("line_names"):
        print("  ROUND-ROBIN across lines: " + " | ".join(f"{i+1}. {str(n)[:34]}" for i, n in enumerate(q["line_names"])))
    if q.get("negatives_by_strength") is not None:
        print("  NEGATIVES by strength (check R; only STRONG closes anything): " + ", ".join(f"{k} {v}" for k, v in sorted(q["negatives_by_strength"].items())))
        if q.get("legacy_overclaims"):
            print("  LEGACY OVERCLAIMS - prose says 'negative', the ledger does not; treat each as an OPEN route: " + ", ".join(q["legacy_overclaims"]))
        print("  (python tools/negative.py open-routes lists the strong re-reads each negative still owes)")
    print("     slot  gen side    child ahn  child                          route              child's events on file / negatives   (* = Derek's priority lines; rN = round-robin round)")
    for r in q["empty_slots"][:limit]:
        ev = ",".join(r["child_events"]) if r["child_events"] else "NONE"
        neg = (" neg:" + ",".join(r["negatives_logged"])) if r["negatives_logged"] else ""
        conf = (" conflict:" + ",".join(r["child_open_conflicts"])) if r["child_open_conflicts"] else ""
        print(("* " if r.get("priority_line") else "  ") + (f"r{r['round']}" if r.get("round") else "  ").ljust(3) + f"{r['slot']:5d}  {r['generation']:2d} {r['side']:7s} {r['child_ahn']:5d}      "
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
