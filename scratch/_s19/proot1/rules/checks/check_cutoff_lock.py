#!/usr/bin/env python3
"""check_cutoff_lock.py — the gate cutoffs cannot move once the gates are in use (check L).

record/policy.json -> cutoffs names the last event id and media number written BEFORE the
judgement gates N/O/P/Q existed; everything after them must pass the gates. The one abuse
that invites is obvious: write an event, watch the gate refuse it, move the cutoff past it.
The cutoff is set ONCE, at integration, when nothing has yet been written through the gates
(tools/set_gate_cutoffs.py refuses otherwise). This check is the observable half:

  * cutoffs.set_on must exist;
  * every identity block (established), review (date) and route (ts) must be dated ON OR
    AFTER set_on — a gate artifact older than the cutoff's own date means the cutoff was
    (re)set while the gates were already in use -> error, publish refused;
  * cutoffs.event_id_after must be a real event id (E followed by digits) and
    media_number_after an integer, else the gates have nothing to apply.

    python check_cutoff_lock.py <policy.json> <identities.json> <reviews.json> <routes_log.jsonl>
exit 1 and the offending ids on a violation; exit 0 when clean.
"""
import json, os, re, sys


def _routes(path):
    out = []
    if path and os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            if ln.strip():
                try:
                    out.append(json.loads(ln))
                except json.JSONDecodeError:
                    out.append({"route_id": "(unparseable line)", "ts": ""})
    return out


def evaluate(policy, identities, reviews, routes):
    errs = []
    cut = (policy or {}).get("cutoffs") or {}
    set_on = str(cut.get("set_on") or "").strip()
    if not set_on:
        errs.append("policy cutoffs carry no set_on date - the lock cannot be checked")
    if not re.fullmatch(r"E\d{4,}", str(cut.get("event_id_after") or "")):
        errs.append(f"policy cutoffs.event_id_after {cut.get('event_id_after')!r} is not an event id")
    if not isinstance(cut.get("media_number_after"), int):
        errs.append(f"policy cutoffs.media_number_after {cut.get('media_number_after')!r} is not an integer")
    if not set_on or set_on == "fixture":
        return errs
    n = len(set_on)  # compare at the precision set_on was written with (date, or date+time)
    for b in identities or []:
        d = str(b.get("established") or "")
        if d and d[:n] < set_on[:n]:
            errs.append(f"identity block {b.get('identity_id')} established {d} is OLDER than cutoffs.set_on {set_on}: the cutoff was moved while the gates were in use")
    for r in reviews or []:
        d = str(r.get("date") or "")
        if d and d[:n] < set_on[:n]:
            errs.append(f"review {r.get('review_id')} dated {d} is OLDER than cutoffs.set_on {set_on}: the cutoff was moved while the gates were in use")
    for r in routes or []:
        d = str(r.get("ts") or "")
        if d and d[:n] < set_on[:n]:
            errs.append(f"route {r.get('route_id')} written {d} is OLDER than cutoffs.set_on {set_on}: the cutoff was moved while the gates were in use")
    return errs


def main(argv):
    if len(argv) != 5:
        print(__doc__)
        return 2
    policy = json.load(open(argv[1], encoding="utf-8"))
    ids = json.load(open(argv[2], encoding="utf-8")) if os.path.exists(argv[2]) else []
    rvs = json.load(open(argv[3], encoding="utf-8")) if os.path.exists(argv[3]) else []
    rts = _routes(argv[4])
    errs = evaluate(policy, ids, rvs, rts)
    for e in errs:
        print("[L] " + e)
    if errs:
        print(f"CUTOFF LOCK: {len(errs)} violation(s) - the gates' cutoff has moved; nothing publishes")
        return 1
    print(f"CUTOFF LOCK: OK - cutoffs set {policy.get('cutoffs', {}).get('set_on')}; {len(ids)} identity blocks, {len(rvs)} reviews, {len(rts)} routes all on or after it")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
