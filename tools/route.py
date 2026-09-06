#!/usr/bin/env python3
"""route.py — name the route BEFORE opening anything (RESUME rule 10b, as a log).

Appends one line to record/routes_log.jsonl and prints the route_id. Every document
registered afterwards carries that route_id and a `captured` time; check P refuses a
document whose route was written after its capture.

    python tools/route.py --slot 94 --person 47 --question "parents of Margaret Birkenbine" \\
        --record "her own 1935 Indiana death certificate (as Margaret E. Williams)" \\
        --holder "Indiana State Board of Health via Ancestry 60716" \\
        --why "a death certificate names the deceased's parents" --lane A
    python tools/route.py --slot 128 --person 64 --question "parents of Thomas Hunter" \\
        --record "Jessamine Co. KY marriage bond, Hunter x Rentfroe, c. 1820" --holder "Jessamine County clerk via FamilySearch 'Kentucky, County Marriages'" \\
        --hypothesis --confirm-if "the bond names a Hunter as surety or gives consent by a parent" \\
        --kill-if "no Hunter-Rentfroe bond exists in Jessamine 1815-1830 (enumerated)" --lane A
    python tools/route.py --list [N]           # the last N routes

The record's own time (ISO, local) is stamped; do not backdate.
"""
import argparse, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "record", "routes_log.jsonl")


def _load():
    rows = []
    if os.path.exists(LOG):
        for line in open(LOG, encoding="utf-8"):
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int)
    ap.add_argument("--person", type=int, help="ahn of the person whose record this is (the child)")
    ap.add_argument("--question")
    ap.add_argument("--record")
    ap.add_argument("--holder")
    ap.add_argument("--why", help="why this record can answer the question (determinate route)")
    ap.add_argument("--lane", choices=["A", "B", "C"], default="A")
    ap.add_argument("--hypothesis", action="store_true")
    ap.add_argument("--confirm-if")
    ap.add_argument("--kill-if")
    ap.add_argument("--vein", help="vein_id if this route works a vein (record/veins.json)")
    ap.add_argument("--list", nargs="?", const=10, type=int)
    a = ap.parse_args()
    rows = _load()
    if a.list is not None:
        for r in rows[-a.list:]:
            print(json.dumps(r, ensure_ascii=False))
        return 0
    missing = [k for k in ("question", "record", "holder") if not getattr(a, k)]
    if a.hypothesis:
        missing += [k for k in ("confirm_if", "kill_if") if not getattr(a, k)]
    elif not a.why:
        missing.append("why (or --hypothesis with --confirm-if/--kill-if)")
    if missing:
        print("REFUSED: a route needs " + ", ".join(missing)); return 2
    n = max([int(r["route_id"][2:]) for r in rows if str(r.get("route_id", "")).startswith("RT")] + [0]) + 1
    row = {"route_id": f"RT{n:04d}", "ts": dt.datetime.now().isoformat(timespec="seconds"),
           "slot": a.slot, "person_ahn": a.person, "question": a.question, "record": a.record,
           "holder": a.holder, "why_determinate": a.why, "lane": a.lane, "hypothesis": bool(a.hypothesis)}
    if a.hypothesis:
        row["confirm_if"], row["kill_if"] = a.confirm_if, a.kill_if
    if a.vein:
        row["vein_id"] = a.vein
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(row["route_id"], row["ts"])
    print("  register the capture with: \"route_id\": \"%s\", \"captured\": \"<ISO time of the capture>\"" % row["route_id"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
