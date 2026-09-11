"""build_ledger — generates record/verification_ledger.json (the audit C0 base).

Computed from events.json + readings.json, idempotent; preserves the
audit_overrides map (the audit's hand-set statuses) across rebuilds.

Ledger shape:
{
  "generated": "<ts>",
  "summary": {chart_persons, events_total, single_witness, two_docs_plus,
              readings_recorded, imageless_citations},
  "events": { "<event_id>": {"sources": N, "confidence": ..., "status": "single_witness|two_docs_plus|<override>" } },
  "audit_overrides": { "<event_id>": {"status": "verified_two_ways|corrected|unresolved", "by": "<run_id/date>", "note": "..."} },
  "grandfathered_single_source": [event_ids existing before the gate (3 Sep 2026)]
}

The publish gate (publish.py verification section) fails any NEW CONFIRMED
single-source event that has no reading_id into record/readings.json and is
not in grandfathered_single_source — the plan's hard rule, enforced.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402  (record writes are atomic)

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(WORKSPACE, "record")
LEDGER = os.path.join(REC, "verification_ledger.json")


def load(name):
    p = os.path.join(REC, name)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def main():
    events = load("events.json") or []
    readings = load("readings.json") or []
    sources = load("sources.json") or {}
    if isinstance(sources, dict):
        src_list = sources.get("sources", sources) if isinstance(sources.get("sources", None), list) else []
    else:
        src_list = sources
    prev = {}
    if os.path.exists(LEDGER):
        prev = json.load(open(LEDGER, encoding="utf-8"))
    overrides = prev.get("audit_overrides", {})
    grandfathered = set(prev.get("grandfathered_single_source", []))

    reading_event_ids = {r.get("reading_id", "").split("-")[0] for r in readings}
    ev_map, single, multi = {}, 0, 0
    for e in events:
        eid = e.get("event_id")
        n = len(e.get("source_ids") or [])
        if n >= 2:
            multi += 1
            status = "two_docs_plus"
        else:
            single += 1
            status = "single_witness"
        if eid in overrides:
            status = overrides[eid].get("status", status)
        ev_map[eid] = {"sources": n, "confidence": e.get("confidence", "?"), "status": status,
                       "has_reading": eid in reading_event_ids}
        # 4 Sep 2026: this added EVERY unbacked CONFIRMED single-source event to the
        # grandfather set on EVERY rebuild, so the verification gate in publish.py
        # could never catch a new one once the ledger was rebuilt. The set is
        # frozen: it fills only when no ledger exists yet.
        if (not prev and e.get("confidence") == "CONFIRMED" and n < 2
                and eid not in reading_event_ids):
            grandfathered.add(eid)

    imageless = sum(1 for s in src_list
                    if isinstance(s, dict) and (s.get("image_pending") or not (s.get("image") or s.get("file"))))

    persons = load("persons.json") or []
    chart_persons = sum(1 for p in persons if p.get("ahn"))

    # 5 Sep 2026: the judgement gates (N/O/P/Q) apply after record/policy.json cutoffs; count
    # the grandfathered debt they leave behind so it is visible, never silent.
    pol = load("policy.json") or {}
    cut = str((pol.get("cutoffs") or {}).get("event_id_after") or "E0000")
    idents = load("identities.json") or []
    reviews = load("reviews.json") or []
    routes_n = 0
    rp = os.path.join(REC, "routes_log.jsonl")
    if os.path.exists(rp):
        routes_n = sum(1 for ln in open(rp, encoding="utf-8") if ln.strip())
    pre_cut_confirmed = sum(1 for e in events if str(e.get("event_id", "")) <= cut and str(e.get("confidence", "")).startswith("CONFIRMED"))
    # 5 Sep 2026: Sonnet removed on Derek's word. Anything in the record whose evidence text still leans
    # on a banned reader is debt: it owes a strong re-read before it may be called settled.
    banned = [b.lower() for b in ((pol.get("readers") or {}).get("banned_readers") or [])]
    banned_words = set(w.split("-")[-1] for w in banned) | set(banned)
    def _leans(obj):
        blob = json.dumps(obj, ensure_ascii=False).lower()
        return any(w in blob for w in banned_words)
    banned_deps = {
        "events": sorted(e.get("event_id") for e in events if _leans(e)),
        "readings": sorted(str(r.get("reading_id")) for r in readings if _leans(r)),
        "negatives": sorted(str(n.get("negative_id")) for n in (load("negatives.json") or []) if _leans(n)),
    } if banned else {}
    # 5 Sep 2026 (check R): negatives by computed strength, and the legacy ones whose prose overclaims
    neg_strength, overclaims = {}, []
    try:
        sys.path.insert(0, os.path.join(WORKSPACE, "rules", "checks"))
        import check_negatives as _cn
        _rp = os.path.join(WORKSPACE, "scratch", "vision_test", "engine", "runs.json")
        _runs = json.load(open(_rp, encoding="utf-8")) if os.path.exists(_rp) else []
        _e, _w, _rep = _cn.evaluate(load("negatives.json") or [], _runs, pol)
        for v in _rep.values():
            neg_strength[v["label"]] = neg_strength.get(v["label"], 0) + 1
        overclaims = sorted(w.split(":")[0] for w in _w if "LEGACY OVERCLAIM" in w)
    except Exception as _x:
        overclaims = [f"(unavailable: {_x!r})"]
    ledger = {
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "summary": {"chart_persons": chart_persons, "events_total": len(events),
                    "single_witness": single, "two_docs_plus": multi,
                    "readings_recorded": len(readings), "imageless_citations": imageless,
                    "identity_blocks": len(idents), "reviews": len(reviews), "reviews_void": sum(1 for r in reviews if not r.get("decoy_caught")),
                    "routes_logged": routes_n,
                    "grandfathered_confirmed_before_gates": pre_cut_confirmed, "gates_cutoff_event": cut,
                    "negatives_by_strength": neg_strength, "legacy_negative_overclaims": overclaims,
                    "banned_reader_dependencies": banned_deps},
        "events": ev_map,
        "audit_overrides": overrides,
        "grandfathered_single_source": sorted(grandfathered),
        "note": "statuses are BASELINES computed from the record; the tiered audit "
                "(plan v2 workstream C) upgrades them via audit_overrides with engine "
                "run references. Grandfathered ids existed before the 3 Sep 2026 gate.",
    }
    write_atomic(LEDGER, ledger, indent=1)
    s = ledger["summary"]
    print(f"ledger written: {s['events_total']} events | single-witness {s['single_witness']} | "
          f"multi-source {s['two_docs_plus']} | readings {s['readings_recorded']} | "
          f"chart persons {s['chart_persons']} | grandfathered {len(ledger['grandfathered_single_source'])} | "
          f"identity blocks {s['identity_blocks']} | reviews {s['reviews']} ({s['reviews_void']} void) | routes {s['routes_logged']} | "
          f"CONFIRMED before the judgement gates {s['grandfathered_confirmed_before_gates']} (cutoff {s['gates_cutoff_event']}) | "
          f"negatives by strength {s['negatives_by_strength']} | legacy overclaims {s['legacy_negative_overclaims']} | "
          f"leans on a banned reader: {s['banned_reader_dependencies']}")


if __name__ == "__main__":
    main()
