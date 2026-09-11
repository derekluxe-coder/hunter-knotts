#!/usr/bin/env python3
"""review_ingest.py — record a blind review (check O) from the reviewer's verbatim reply.

    python tools/review_ingest.py --pack PKG001_verifier --transcript path/to/reply.txt --reviewer opus --model-id claude-opus-5

Reads out/_tmp/review/<PKG>_key.json (the decoy) and the reply. Parses the verdict lines
    VERDICT <id>: AGREES | DISAGREES | CANNOT TELL - reason
Rules:
  * the DECOY must carry DISAGREES, or the review is VOID (decoy_caught false): it is
    written to record/reviews.json as void and covers nothing - the reviewer failed its
    control word, and the record says so;
  * an item is COVERED only with AGREES; DISAGREES / CANNOT TELL / no verdict line puts it
    in `flagged` (fix and re-review, or downgrade / withdraw the event);
  * the reply is copied verbatim to scratch/reviews/<RVid>.txt with a header line naming
    the reviewer model, the package and the time; check O demands that file exist.
"""
import argparse, datetime as dt, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402  (record writes are atomic)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--reviewer", required=True, choices=["opus", "fable", "zcode"])
    ap.add_argument("--model-id", required=True)
    a = ap.parse_args()
    keyp = os.path.join(ROOT, "out", "_tmp", "review", a.pack + "_key.json")
    if not os.path.exists(keyp):
        print("REFUSED: no key for", a.pack); return 2
    key = json.load(open(keyp, encoding="utf-8"))
    pol = json.load(open(os.path.join(REC, "policy.json"), encoding="utf-8"))
    allowed = set((pol.get("review") or {}).get("reviewer_models_allowed") or [])
    reply = open(a.transcript, encoding="utf-8", errors="replace").read()
    verdicts = {}
    for m in re.finditer(r"VERDICT\s+(E\d{4}[\w-]*)\s*:\s*(AGREES|DISAGREES|CANNOT TELL)", reply):
        verdicts[m.group(1)] = m.group(2)
    decoy = (key.get("decoy") or {}).get("decoy_id")
    decoy_caught = bool(decoy) and verdicts.get(decoy) == "DISAGREES"
    covered = [i for i in key["items"] if verdicts.get(i) == "AGREES"]
    flagged = [i for i in key["items"] if verdicts.get(i) != "AGREES"]
    reviews_p = os.path.join(REC, "reviews.json")
    reviews = json.load(open(reviews_p, encoding="utf-8")) if os.path.exists(reviews_p) else []
    n = max([int(r["review_id"][2:]) for r in reviews if str(r.get("review_id", "")).startswith("RV")] + [0]) + 1
    rid = f"RV{n:03d}"
    tdir = os.path.join(ROOT, (pol.get("review") or {}).get("transcript_dir", "scratch/reviews"))
    os.makedirs(tdir, exist_ok=True)
    tpath = os.path.join(tdir, rid + ".txt")
    header = (f"[{rid} — {key['kind']} review by {a.reviewer} ({a.model_id}) of package {a.pack}, ingested "
              f"{dt.datetime.now().isoformat(timespec='seconds')}; decoy {decoy or 'none'}: "
              f"{'CAUGHT' if decoy_caught else 'MISSED - REVIEW VOID'}; reply saved verbatim below]\n\n")
    open(tpath, "w", encoding="utf-8").write(header + reply)
    entry = {"review_id": rid, "kind": key["kind"], "reviewer": a.reviewer, "model_id": a.model_id,
             "package": a.pack, "transcript": os.path.relpath(tpath, ROOT).replace(os.sep, "/"),
             "decoy_id": decoy, "decoy_caught": decoy_caught, "decoy_alteration": (key.get("decoy") or {}).get("alteration"),
             "covered": covered if decoy_caught else [], "flagged": flagged if decoy_caught else key["items"],
             "verdicts": verdicts, "date": dt.datetime.now().isoformat(timespec="seconds")}
    if a.reviewer not in allowed:
        entry["note"] = f"reviewer {a.reviewer} is not in policy {sorted(allowed)}: recorded, covers nothing"
    reviews.append(entry)
    write_atomic(reviews_p, reviews, indent=1)
    if not decoy_caught:
        print(f"{rid} VOID: the decoy {decoy} was not flagged DISAGREES (verdict {verdicts.get(decoy)!r}). "
              f"The review covers NOTHING. Re-run with a fresh reviewer; the void stays in the record.")
        return 1
    print(f"{rid} recorded: covered {covered}; flagged {flagged}; decoy {decoy} caught ({entry['decoy_alteration']})")
    missing = [i for i in key["items"] if i not in verdicts]
    if missing:
        print("  no verdict line for:", missing, "- they are flagged until reviewed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
