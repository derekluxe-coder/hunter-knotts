#!/usr/bin/env python3
"""set_gate_cutoffs.py — set record/policy.json -> cutoffs ONCE, at integration, from the record.

The judgement gates (integrity.py N/O/P/Q) apply to events and documents registered AFTER
the cutoffs. The cutoffs must be the LAST event id and media number written before the
gates went live, so the grandfathered debt is exactly what predates them and nothing more.
This computes both from the record and writes them, with set_on, and it REFUSES when:

  * any identity block, review or route already exists (the gates are in use; moving the
    cutoff now would skip them - rules/checks/check_cutoff_lock.py would then refuse the
    publish anyway);
  * the computed cutoff is LOWER than the current one (never move backward blindly);
  * --confirm is missing (the cutoff moves only on a deliberate command).

    python tools/set_gate_cutoffs.py            # show current and computed; write nothing
    python tools/set_gate_cutoffs.py --confirm  # write, if allowed
"""
import argparse, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")


def _load(n, default):
    p = os.path.join(REC, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def computed():
    events = _load("events.json", [])
    ids = sorted((str(e.get("event_id")) for e in events if re.fullmatch(r"E\d{4,}", str(e.get("event_id") or ""))),
                 key=lambda s: int(s[1:]))
    max_event = ids[-1] if ids else "E0000"
    max_media = 0
    for s in _load("sources.json", []):
        m = re.match(r"media/(\d{3,})_", str(s.get("id") or ""))
        if m:
            max_media = max(max_media, int(m.group(1)))
    nids = sorted(int(m.group(1)) for m in (re.fullmatch(r"N(\d+)", str(n.get("negative_id") or "")) for n in _load("negatives.json", [])) if m)
    return max_event, max_media, (f"N{nids[-1]:03d}" if nids else "N000")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--confirm", action="store_true", help="actually write the cutoffs")
    a = ap.parse_args()
    pol_path = os.path.join(REC, "policy.json")
    pol = json.load(open(pol_path, encoding="utf-8"))
    cur = pol.get("cutoffs") or {}
    ev, md, ng = computed()
    print(f"current  : event_id_after {cur.get('event_id_after')}  media_number_after {cur.get('media_number_after')}  negative_id_after {cur.get('negative_id_after')}  set_on {cur.get('set_on')}")
    print(f"computed : event_id_after {ev}  media_number_after {md}  negative_id_after {ng}   (max ids in record/)")
    in_use = []
    if _load("identities.json", []):
        in_use.append("identities.json is not empty")
    if _load("reviews.json", []):
        in_use.append("reviews.json is not empty")
    rp = os.path.join(REC, "routes_log.jsonl")
    if os.path.exists(rp) and any(ln.strip() for ln in open(rp, encoding="utf-8")):
        in_use.append("routes_log.jsonl is not empty")
    if in_use:
        print("REFUSED: the gates are already in use (" + "; ".join(in_use) + "). The cutoff never moves after that.")
        return 2
    try:
        if int(ev[1:]) < int(str(cur.get("event_id_after", "E0000"))[1:]) or md < int(cur.get("media_number_after") or 0):
            print("REFUSED: computed cutoff is LOWER than the current one; the record is missing events or media, or this is the wrong workspace.")
            return 2
    except ValueError:
        pass
    if not a.confirm:
        print("(dry run - add --confirm to write)")
        return 0
    if (ev, md, ng) == (cur.get("event_id_after"), cur.get("media_number_after"), cur.get("negative_id_after")):
        print("unchanged - nothing written")
        return 0
    now = dt.datetime.now().isoformat(timespec="seconds")
    hist = list(cur.get("history") or [])
    hist.append({"event_id_after": cur.get("event_id_after"), "media_number_after": cur.get("media_number_after"), "negative_id_after": cur.get("negative_id_after"), "set_on": cur.get("set_on")})
    pol["cutoffs"] = {"_comment": cur.get("_comment"), "event_id_after": ev, "media_number_after": md, "negative_id_after": ng, "set_on": now,
                      "set_by": "tools/set_gate_cutoffs.py --confirm (integration; gates not yet in use)", "history": hist}
    json.dump(pol, open(pol_path, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(pol_path, "a", encoding="utf-8", newline="\n").write("\n")
    print(f"WRITTEN: cutoffs -> {ev} / {md} / {ng}, set_on {now}. Everything at or before them is grandfathered debt (tools/build_ledger.py counts it).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
