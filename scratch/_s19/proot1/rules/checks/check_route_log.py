#!/usr/bin/env python3
"""Check P — ROUTE BEFORE OPEN, AS A LOG (5 Sep 2026).

RESUME rule 10b says: name the record that can answer the question BEFORE opening
anything. It was prose; on 5 Sep a session skipped the top slot for an easier one
and nothing noticed. Now the route is a timestamped line and the capture points
back at it.

  record/routes_log.jsonl — one JSON object per line, append-only:
    {"route_id": "RT0001", "ts": "2026-09-05T21:14:00",
     "slot": 94, "person_ahn": 47, "question": "parents of Margaret Birkinbine",
     "record": "her own 1935 Indiana death certificate", "holder": "Indiana State Board of Health via Ancestry 60716",
     "why_determinate": "a death certificate names the deceased's parents", "lane": "A",
     "hypothesis": false}
  A hypothesis route says so and carries confirm_if and kill_if (same law as the
  existing check_route.py for jobs).

  sources.json entry registered after the cutoff (media number > policy cutoff):
    "route_id": "RT0001", "captured": "2026-09-05T21:40:00"

THE LAW:
  1. every imaged source whose media number is above the cutoff carries route_id
     and captured;
  2. route_id resolves to a log line whose ts is EARLIER than captured;
  3. the log line has record, holder, why_determinate (or is a declared
     hypothesis with confirm_if and kill_if).

Usage: python check_route_log.py <sources.json> <routes_log.jsonl> <policy.json>
Exit 0 = clean. Exit 1 = a new document has no prior route.
"""
import json, re, sys


def _media_no(sid):
    m = re.match(r"media/(\d{3})_", str(sid or ""))
    return int(m.group(1)) if m else None


def load_routes(path):
    routes = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                routes[r.get("route_id")] = r
    except FileNotFoundError:
        pass
    return routes


def route_ok(r):
    if not r.get("record") or not r.get("holder"):
        return False, "route names no record/holder"
    if r.get("hypothesis"):
        if not r.get("confirm_if") or not r.get("kill_if"):
            return False, "hypothesis route without confirm_if/kill_if"
    elif not r.get("why_determinate"):
        return False, "route missing why_determinate"
    if not r.get("ts"):
        return False, "route has no timestamp"
    return True, ""


def evaluate(sources, routes, policy):
    cut = int((policy or {}).get("cutoffs", {}).get("media_number_after", 0))
    errors, oks = [], []
    for s in sources:
        n = _media_no(s.get("id"))
        if n is None or n <= cut or not s.get("on_server"):
            continue
        rid, cap = s.get("route_id"), s.get("captured")
        if not rid or not cap:
            errors.append(f"{s['id']}: registered after the cutoff without route_id/captured - "
                          f"the record was opened with no route named first (rule 10b)")
            continue
        r = routes.get(rid)
        if not r:
            errors.append(f"{s['id']}: route_id {rid} is not in the route log")
            continue
        ok, why = route_ok(r)
        if not ok:
            errors.append(f"{s['id']}: route {rid} is not a legal route ({why})")
            continue
        if not str(r.get("ts")) < str(cap):
            errors.append(f"{s['id']}: route {rid} was written at {r.get('ts')}, AFTER the capture at {cap} - "
                          f"a route named after the fact is a rationalisation")
            continue
        oks.append((s["id"], rid))
    return errors, oks


def main(src_path, log_path, pol_path):
    sources = json.load(open(src_path, encoding="utf-8"))
    routes = load_routes(log_path)
    policy = json.load(open(pol_path, encoding="utf-8"))
    errors, oks = evaluate(sources, routes, policy)
    for sid, rid in oks:
        print("OK      %s  route %s" % (sid, rid))
    for x in errors:
        print("REFUSED " + x)
    if errors:
        print("RESULT: %d document(s) opened without a prior route - publish refuses" % len(errors))
        return 1
    print("RESULT: every document after the cutoff points at a route written before it was opened (%d)" % len(oks))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
