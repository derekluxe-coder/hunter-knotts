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
from reader_isolation import family_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")


def resolve_model(reviewer, typed, transcript):
    """(model_id, answered_by, source, refusal) for the review being filed.

    27 Sep 2026: the model_id written to record/reviews.json was whatever the
    operator TYPED for --model-id; nothing checked it against the model that
    actually answered, and the dispatcher never saved that fact. RV038's id
    had to be recovered by hand from the CLI's session log. The dispatcher now
    writes <reply>.provenance.json from the CLI's own modelUsage (the same
    record a reading's transcript has carried since 15 Sep), and this reads it:
      * provenance present -> the model comes from it; a typed --model-id that
        is not among the answering models is REFUSED, and so is a reviewer
        whose family did not answer (an opus review signed by fable is not a
        verifier review);
      * no provenance (older replies; the zcode courier, which has no CLI) ->
        --model-id is still required, and the entry says it was typed.
    """
    prov_p = transcript + ".provenance.json"
    if not os.path.exists(prov_p):
        if not typed:
            return None, None, None, (f"no provenance file ({prov_p}) and no --model-id: "
                                      "which model wrote this review cannot be recorded")
        return typed, None, "typed by operator (--model-id); no provenance file", None
    try:
        got = list(json.load(open(prov_p, encoding="utf-8")).get("answered_by") or [])
    except (OSError, ValueError) as e:
        return None, None, None, f"provenance file unreadable ({e})"
    if not got:
        return None, got, None, "provenance names NO answering model - unattributable, not filed"
    if typed and typed not in got:
        return None, got, None, (f"--model-id {typed!r} is not the model that answered "
                                 f"(provenance: {got}) - the record would carry a false signature")
    fam = [g for g in got if family_of(g) == reviewer]
    if reviewer != "zcode" and not fam:
        return None, got, None, (f"--reviewer {reviewer} but the answering model(s) {got} are "
                                 "another family - a review is filed under the family that wrote it")
    return (typed or (fam or got)[0]), got, "claude CLI modelUsage (provenance file)", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--reviewer", required=True, choices=["opus", "fable", "zcode"])
    ap.add_argument("--model-id", default=None,
                    help="only needed when the reply has no .provenance.json beside it; "
                         "when it has one, a --model-id that disagrees with it is refused")
    a = ap.parse_args()
    model_id, answered_by, model_source, why = resolve_model(a.reviewer, a.model_id, a.transcript)
    if why:
        print("REFUSED:", why); return 2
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
    header = (f"[{rid} — {key['kind']} review by {a.reviewer} ({model_id}; model {model_source}) of package {a.pack}, ingested "
              f"{dt.datetime.now().isoformat(timespec='seconds')}; decoy {decoy or 'none'}: "
              f"{'CAUGHT' if decoy_caught else 'MISSED - REVIEW VOID'}; reply saved verbatim below]\n\n")
    open(tpath, "w", encoding="utf-8").write(header + reply)
    entry = {"review_id": rid, "kind": key["kind"], "reviewer": a.reviewer, "model_id": model_id,
             "model_source": model_source,
             "package": a.pack, "transcript": os.path.relpath(tpath, ROOT).replace(os.sep, "/"),
             "decoy_id": decoy, "decoy_caught": decoy_caught, "decoy_alteration": (key.get("decoy") or {}).get("alteration"),
             "covered": covered if decoy_caught else [], "flagged": flagged if decoy_caught else key["items"],
             "verdicts": verdicts, "date": dt.datetime.now().isoformat(timespec="seconds")}
    if answered_by:
        entry["answered_by"] = answered_by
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
