#!/usr/bin/env python3
"""identity.py — write an IDENTITY BLOCK (check N) and refuse an illegal one.

"This document is about our person" becomes facts the gate can count and trace:

    python tools/identity.py --person 46 --source media/322_... [--source media/324_...] \\
        --by E0255 \\
        --fact name "Nathaniel Birkinbine" media/322_... media/227_... \\
        --fact relationship "wife Margaret born North Carolina" media/227_... familysearch:ark:/61903/1:1:MKPV-46G \\
        --fact place "Madison County Indiana" media/227_... media/322_... \\
        --fact date "born 1848" media/322_... media/227_... \\
        --note "one man, one wife, one county 1880-1912; the surname is rare"

Each --fact is: TYPE CLAIM SOURCE [SOURCE ...]. TYPE is one of record/policy.json ->
identity.fact_types. The block is validated with rules/checks/check_identity.py
against the live sources.json BEFORE it is written; an illegal block is refused
with the reason, nothing is written. THIN blocks (fewer facts than the policy's
thin_below_*) are written but flagged: check O will demand a second-opinion
review before any CONFIRMED link on them publishes.

    python tools/identity.py --list [ahn]
"""
import argparse, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
import check_identity  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402  (record writes are atomic)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--person", type=int)
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--by", help="event id that establishes/uses this identity")
    ap.add_argument("--fact", nargs="+", action="append", default=[], metavar="F",
                    help="TYPE CLAIM SOURCE [SOURCE ...]")
    ap.add_argument("--note", default="")
    ap.add_argument("--list", nargs="?", const=-1, type=int)
    a = ap.parse_args()
    ids_p = os.path.join(REC, "identities.json")
    ids = json.load(open(ids_p, encoding="utf-8")) if os.path.exists(ids_p) else []
    if a.list is not None:
        for b in ids:
            if a.list in (-1, b.get("person_ahn")):
                print(json.dumps(b, ensure_ascii=False))
        return 0
    if a.person is None or not a.source or not a.fact:
        print("REFUSED: --person, at least one --source and at least one --fact are required"); return 2
    pol = json.load(open(os.path.join(REC, "policy.json"), encoding="utf-8"))
    types = set((pol.get("identity") or {}).get("fact_types") or [])
    facts = []
    for f in a.fact:
        if len(f) < 3:
            print(f"REFUSED: fact {f} needs TYPE CLAIM SOURCE"); return 2
        t, claim, frm = f[0], f[1], f[2:]
        if types and t not in types:
            print(f"REFUSED: fact type '{t}' not in policy {sorted(types)}"); return 2
        facts.append({"type": t, "claim": claim, "from": frm})
    n = max([int(b["identity_id"][2:]) for b in ids if str(b.get("identity_id", "")).startswith("ID")] + [0]) + 1
    block = {"identity_id": f"ID{n:03d}", "person_ahn": a.person, "source_ids": a.source, "facts": facts,
             "established": dt.date.today().isoformat(), "by": a.by, "note": a.note}
    # validate against the live sources with a synthetic CONFIRMED event per source
    sources = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    cut = (pol.get("cutoffs") or {}).get("event_id_after", "E0000")
    probe = [{"event_id": f"E{int(cut[1:]) + 1:04d}", "type": "attribute", "person_ahn": a.person,
              "confidence": "CONFIRMED", "source_ids": [s]} for s in a.source]
    errors, thin, covered = check_identity.evaluate(probe, ids + [block], sources, pol)
    if errors:
        print("REFUSED - the block is not legal:")
        for x in errors:
            print("  " + x)
        return 1
    ids.append(block)
    write_atomic(ids_p, ids, indent=1)
    print(block["identity_id"], "written for ahn", a.person, "x", ", ".join(a.source),
          "(THIN - check O will require a second-opinion review)" if thin else "(not thin)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
