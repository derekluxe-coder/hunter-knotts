"""audit_targets — build the Tier-1 audit work list (make the tree TRUE).

For every chart person (ahn set), enumerate the LINK events that attach them
to the tree (the documents establishing parentage / marriage / identity that
carry their quote), and emit one fan_out job per event: a controlled strong-reader (opus) read of
the cited document asking "is the quoted text actually on this page, and do
the load-bearing names/dates read as recorded?" Mismatches become follow-up
decisive jobs (opus, one vote) for the orchestrator.

Output: scratch/vision_test/engine/audit_jobs.json + printed summary.
"""
from __future__ import annotations

import json
import os

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(WORKSPACE, "record")
ENG = os.path.join(WORKSPACE, "scratch", "vision_test", "engine")

LINK_TYPES = {"birth", "baptism", "marriage", "death", "burial", "census", "lead",
              "method_finding", "probate", "military", "immigration", "residence"}

QUESTION = ("This document is cited for a family-tree link. Transcribe any names, "
            "dates and ages you can read, then answer: does it contain a record "
            "consistent with: {claim}? State MATCH / MISMATCH / UNREADABLE and the "
            "words you actually see. Do not guess at unclear strokes.")


def main():
    persons = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    events = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
    sources = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    src_list = sources if isinstance(sources, list) else sources.get("sources", [])
    by_id = {s.get("source_id") or s.get("id"): s for s in src_list if isinstance(s, dict)}

    chart_ahns = set()
    for p in persons:
        a = p.get("ahn")
        for v in (a if isinstance(a, list) else [a]):
            if isinstance(v, int):
                chart_ahns.add(v)
    jobs, no_image, done = [], 0, 0
    for e in events:
        ahn = e.get("person_ahn")
        ahns = ahn if isinstance(ahn, list) else [ahn]
        if not any(isinstance(v, int) and v in chart_ahns for v in ahns):
            continue
        if e.get("type") not in LINK_TYPES:
            continue
        sid = (e.get("source_ids") or [None])[0]
        src = by_id.get(sid)
        img = (src or {}).get("image") or (src or {}).get("file")
        if not img or not str(img).startswith("media/"):
            no_image += 1
            continue
        path = None
        for root in (WORKSPACE,
                     os.path.join(WORKSPACE, "deploy", "main"),
                     os.path.join(WORKSPACE, "snap", "main")):
            cand = os.path.join(root, str(img))
            if os.path.exists(cand):
                path = cand
                break
        if not path:
            no_image += 1
            continue
        done += 1
        jobs.append({
            "id": f"audit1-{e.get('event_id')}",
            "image": path,
            "scale": 2,
            "question": QUESTION.format(claim=(e.get("quote") or e.get("basis") or "")[:220]),
            "controls": [],
        })

    os.makedirs(ENG, exist_ok=True)
    out = os.path.join(ENG, "audit_jobs.json")
    json.dump(jobs, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"tier-1 audit jobs: {len(jobs)} (chart-person link events with images on disk)")
    print(f"skipped, no usable image: {no_image}")
    print(f"-> {out}")
    print("run: python tools/fan_out.py scratch/vision_test/engine/audit_jobs.json --workers 3 --tier scan")


if __name__ == "__main__":
    main()
