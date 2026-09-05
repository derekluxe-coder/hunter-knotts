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

    ledger = {
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "summary": {"chart_persons": chart_persons, "events_total": len(events),
                    "single_witness": single, "two_docs_plus": multi,
                    "readings_recorded": len(readings), "imageless_citations": imageless},
        "events": ev_map,
        "audit_overrides": overrides,
        "grandfathered_single_source": sorted(grandfathered),
        "note": "statuses are BASELINES computed from the record; the tiered audit "
                "(plan v2 workstream C) upgrades them via audit_overrides with engine "
                "run references. Grandfathered ids existed before the 3 Sep 2026 gate.",
    }
    json.dump(ledger, open(LEDGER, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    s = ledger["summary"]
    print(f"ledger written: {s['events_total']} events | single-witness {s['single_witness']} | "
          f"multi-source {s['two_docs_plus']} | readings {s['readings_recorded']} | "
          f"chart persons {s['chart_persons']} | grandfathered {len(ledger['grandfathered_single_source'])}")


if __name__ == "__main__":
    main()
