"""Link the slot-128 negatives to slot 128 so the queue can see them.

tools/growth_queue.py builds each slot's `negatives_logged` from a negative's
own `ahn` field (or from the words father/mother in searched_for). None of the
Jessamine Hunter negatives carries either, so record/queue_ledger.json shows
"negatives_logged": [] for slot 128 while four STRONG coverage negatives for
that exact slot sit on file. The queue view was therefore understating the work
already done, and any decision taken from it was taken on a false picture.

This adds nothing and claims nothing: each negative's `ahn` is copied from the
slot its OWN route_id records in record/routes_log.jsonl. N038 is deliberately
left alone -- it predates the route discipline and carries no route_id, so
there is no recorded slot to derive from, and asserting one would be exactly
the kind of unbacked link this project refuses.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

routes = {}
for ln in open("record/routes_log.jsonl", encoding="utf-8"):
    d = json.loads(ln)
    routes[d.get("route_id")] = d.get("slot")

P = "record/negatives.json"
N = json.load(open(P, encoding="utf-8"))

changed = []
for r in N:
    if not isinstance(r, dict):
        continue
    rt = r.get("route_id")
    slot = routes.get(rt)
    if not rt or slot is None:
        continue
    if r.get("ahn") == slot:
        continue
    if r.get("negative_id") not in ("N044", "N045", "N046", "N047"):
        continue
    r["ahn"] = slot
    r["ahn_basis"] = (
        f"slot {slot} as recorded by this negative's own route {rt} in "
        "record/routes_log.jsonl; added 17 Sep 2026 so tools/growth_queue.py can "
        "surface this negative against the slot it was worked for. Not a new claim."
    )
    changed.append((r["negative_id"], rt, slot))

if changed:
    write_atomic(P, N)
for nid, rt, slot in changed:
    print(f"  {nid}: ahn <- {slot} (from {rt})")
print(f"{len(changed)} negative(s) linked")
