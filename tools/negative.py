#!/usr/bin/env python3
"""negative.py — the verdict of a negative search is computed, then written (5 Sep 2026).

Companion to rules/checks/check_negatives.py (integrity check R). A session records WHAT it
read (coverage units with read_by engine runs, roi, evidence files); this tool computes the
verdict from the engine ledger and stamps it as the first thing in `result`, so the prose can
never say more than the strong controlled reads support.

    python tools/negative.py show  --id N041          # strength, per-unit problems, nothing written
    python tools/negative.py stamp --id N041          # (re)write the computed header into result
    python tools/negative.py stamp --all              # re-stamp every negative after the cutoff
    python tools/negative.py template                 # print a JSON skeleton with the required fields
    python tools/negative.py open-routes              # every negative whose strength is below STRONG,
                                                      #   as the re-read it still owes (the queue prints these)
Writes ONLY record/negatives.json, ONLY the result header. Refuses to stamp a negative whose
units have problems the ledger cannot resolve (fix the coverage, then stamp).
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
import check_negatives as CN  # noqa: E402

TEMPLATE = {
    "negative_id": "N0xx",
    "date": "YYYY-MM-DD",
    "searched_for": "what, for whom (ahn), in which record series",
    "where": "holder / repository / URL pattern; every query or frame enumerated below, not here",
    "result": "(leave empty - tools/negative.py stamp writes the computed header; add prose after it)",
    "source_ids": ["media/NNN_... (the image of what was searched, rule J)"],
    "route_id": "RTnnnn (tools/route.py, written BEFORE the search)",
    "reopen_when": ["a concrete condition, e.g. 'frames 17-18 read by a strong reader at native resolution'"],
    "closes_slot": None,
    "coverage": {
        "kind": "images | queries",
        "unit": "frame of Matricula 03161 fiche 03  |  query",
        "range_declared": [16, 18],
        "units": {
            "16": {"status": "read", "image": "media/254_....jpg", "roi": [1800, 0, 600, 2400],
                   "read_by": ["<engine run_id by a strong reader, controls passed>", "..."], "evidence_file": "..."},
            "17": {"status": "scanned", "image": "...", "roi": [1800, 0, 600, 2400], "read_by": ["<sonnet/ocr run_id>"]},
            "18": {"status": "not_read"}
        }
    }
}


def _load():
    negs = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    pol = json.load(open(os.path.join(REC, "policy.json"), encoding="utf-8"))
    rp = os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json")
    runs = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else []
    return negs, pol, {r.get("run_id"): r for r in runs}


def _show(n, st):
    print(f"{n.get('negative_id')}  {st['header']}")
    for p in st["problems"]:
        print("   problem:", p)
    for u, rs in st["per_unit_readers"].items():
        print(f"   unit {u}: strong readers {sorted(rs)}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("show", "stamp"):
        s = sub.add_parser(c); s.add_argument("--id"); s.add_argument("--all", action="store_true")
    sub.add_parser("template")
    sub.add_parser("open-routes")
    a = ap.parse_args()
    if a.cmd == "template":
        print(json.dumps(TEMPLATE, indent=1, ensure_ascii=False)); return 0
    negs, pol, runs_by_id = _load()
    npol = pol.get("negatives") or {}
    cut = CN._neg_no((pol.get("cutoffs") or {}).get("negative_id_after")) or 0
    if a.cmd == "open-routes":
        n_open = 0
        for n in negs:
            st = CN.strength(n, runs_by_id, npol)
            if st["label"] != "STRONG":
                n_open += 1
                owed = [u for u, r in (n.get("coverage") or {}).get("units", {}).items()
                        if isinstance(r, dict) and r.get("status") != "not_applicable" and (r.get("status") != "read" or u in st["per_unit_readers"] and len(st["per_unit_readers"][u]) < int(npol.get("min_strong_readers_per_unit", 1)))]
                print(f"{n.get('negative_id')} {st['header']}  ahn {n.get('ahn') or n.get('closes_slot') or '-'}  owes a strong read of units {owed[:10]}{'...' if len(owed) > 10 else ''}  | {str(n.get('searched_for'))[:80]}")
        print(f"{n_open} negative(s) below STRONG - each is an open route, not a closed door")
        return 0
    targets = [n for n in negs if (a.all and (CN._neg_no(n.get("negative_id")) or 0) > cut) or n.get("negative_id") == a.id]
    if not targets:
        print("no such negative (or none after the cutoff with --all)"); return 2
    changed = 0
    for n in targets:
        st = CN.strength(n, runs_by_id, npol)
        _show(n, st)
        if a.cmd == "stamp":
            if st["problems"]:
                print("   REFUSED to stamp: fix the coverage problems above first (a unit that cannot prove its reads is not read)")
                continue
            body = CN.HEADER_RE.sub("", str(n.get("result") or "")).lstrip()
            new = st["header"] + (" " + body if body else "")
            if new != n.get("result"):
                n["result"] = new; changed += 1
                print("   stamped")
    if changed:
        json.dump(negs, open(os.path.join(REC, "negatives.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
        open(os.path.join(REC, "negatives.json"), "a", encoding="utf-8", newline="\n").write("\n")
        print(f"record/negatives.json written ({changed} result header(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
