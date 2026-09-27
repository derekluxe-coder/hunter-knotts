#!/usr/bin/env python3
"""review_ingest.py — record a blind review (check O) from the reviewer's verbatim reply.

    python scratch/_s21/dispatch_review.py PKG001_verifier opus path/to/reply.txt   (writes reply.txt.provenance.json)
    python tools/review_ingest.py --pack PKG001_verifier --transcript path/to/reply.txt --reviewer opus
The model is read from the provenance. A reply with none needs --model-id and, for opus/fable,
--no-provenance-reason "..." (written into the record); a zcode courier reply needs --model-id.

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
import argparse, datetime as dt, hashlib, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402  (record writes are atomic)
from reader_isolation import family_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")


REVIEW_FAMILIES = ("opus", "fable")          # record/policy.json assigns reviews to these two
# whole-string, ASCII-only (a third review round: re.match + "$" accepted a trailing newline,
# "\d" accepted Unicode digits, and the free tail accepted a second family word)
_CANON_ID = re.compile(r"claude-(opus|fable)-[0-9]+(?:-[0-9]+)*(?:\[[0-9a-z]+\])?", re.I | re.ASCII)
_FAILURE_MARK = re.compile(r"#\s*NOT A (?:REVIEW|READING)\s*-\s*dispatch", re.I)


def is_failure_evidence(path):
    """A dispatcher's refusal evidence (<reply>.FAILED, "# NOT A REVIEW - dispatch refused").
    Checked on the NAME and on the CONTENT, after BOMs and whitespace, in UTF-8 or UTF-16:
    a leading space or a re-encode used to walk it past a startswith() test."""
    if path.lower().rstrip(". ").endswith(".failed"):
        return True
    raw = open(path, "rb").read(4096)
    for enc in ("utf-8", "utf-16"):
        try:
            txt = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        if _FAILURE_MARK.search(txt.replace("\ufeff", "")) or (
                "--- raw stdout ---" in txt and "--- stderr ---" in txt):
            return True
    return False


def find_provenance(transcript):
    """Every provenance file that belongs to this reply: by NAME (the path as typed AND the
    canonical path of the file actually opened) and by CONTENT (a sidecar in the same folder
    whose reply_sha256 is this reply's). A third review round showed the name alone could be
    dodged by spelling the path "reply.txt." or "reply.txt::$DATA" - Windows opens the same
    file, the sidecar lookup misses, and a fable-signed reply was filed as opus."""
    real = os.path.realpath(transcript)
    seen, found = set(), []

    def add(f):
        key = os.path.normcase(os.path.realpath(f))
        if key not in seen:
            seen.add(key)
            found.append(f)
    for c in (transcript + ".provenance.json", real + ".provenance.json"):
        if os.path.isfile(c):
            add(c)
    sha = hashlib.sha256(open(transcript, "rb").read()).hexdigest()
    folder = os.path.dirname(real) or "."
    for name in os.listdir(folder):
        if name.lower().endswith(".provenance.json"):
            f = os.path.join(folder, name)
            try:
                j = json.load(open(f, encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(j, dict) and j.get("reply_sha256") == sha:
                add(f)
    return found
_CLAUDE_WORD = re.compile(r"claude|anthropic|opus|fable|sonnet|haiku", re.I)


def resolve_model(reviewer, typed, transcript, pack=None, no_prov_reason=None):
    """(model_id, answered_by, source, refusal) for the review being filed.

    27 Sep 2026: the model_id written to record/reviews.json was whatever the
    operator TYPED for --model-id; nothing checked it against the model that
    actually answered, and the dispatcher never saved that fact. RV038's id
    had to be recovered by hand from the CLI's session log. The dispatcher now
    writes <reply>.provenance.json from the CLI's own modelUsage (the same
    record a reading's transcript has carried since 15 Sep), and this reads it.
    Two adversarial review rounds found ways to file a review under a
    signature it did not earn; each is now a refusal:
      * a dispatch's FAILURE EVIDENCE (<reply>.FAILED, "# NOT A REVIEW") is
        never a review;
      * provenance present -> it must be well-formed, belong to THIS package,
        fingerprint THIS reply file (reply_sha256 of the bytes on disk), say
        which family it was dispatched to (requested_model, required) and
        that must be the reviewer's family; an answering model of that family
        must be named and NO model of the other review family; the model_id
        comes from it, and a typed --model-id must be one of those models;
      * a zcode review never carries CLI provenance - one that does was written
        by a Claude model and is not filed as zcode;
      * NO provenance for an opus/fable review is no longer a silent escape
        (delete the sidecar, type an id): it needs --no-provenance-reason,
        which is written into the record, and a well-formed id of the
        reviewer's own family (claude-opus-..., claude-fable-...);
      * a zcode courier reply (no CLI, so no provenance) needs --model-id, and
        no Claude-looking id can sign it.
    """
    def no(why, got=None):
        return None, got, None, why

    try:
        if is_failure_evidence(transcript):
            return no("this file is a dispatch's FAILURE EVIDENCE, not a review - it is never filed")
        provs = find_provenance(transcript)
    except OSError as e:
        return no(f"reply unreadable ({e})")
    if len(provs) > 1:
        return no(f"more than one provenance file claims this reply ({provs}) - "
                  "settle which is real before filing")
    prov_p = provs[0] if provs else transcript + ".provenance.json"
    if not provs:
        if not typed:
            return no(f"no provenance file ({prov_p}) and no --model-id: "
                      "which model wrote this review cannot be recorded")
        if reviewer == "zcode":
            if _CLAUDE_WORD.search(typed):
                return no(f"--model-id {typed!r} looks like a Claude id; it cannot sign a zcode review")
            return typed, None, "typed by operator (--model-id); zcode courier has no CLI provenance", None
        m = _CANON_ID.fullmatch(typed)
        if not m or m.group(1).lower() != reviewer:
            return no(f"--model-id {typed!r} is not a well-formed {reviewer} model id "
                      f"(claude-{reviewer}-<version>) - a review is filed under the family that wrote it")
        # one line (it is written into the transcript header, where a newline could plant a
        # VERDICT line), real words (12 dots used to pass), and never a verdict itself
        reason = " ".join((no_prov_reason or "").split())
        if (len(reason) < 12 or len(re.findall(r"[A-Za-z]{2,}", reason)) < 3
                or re.search(r"verdict", reason, re.I)):
            return no("an opus/fable review with NO provenance file can no longer be filed silently: "
                      "dispatch it with scratch/_s21/dispatch_review.py (which writes the provenance), "
                      "or state why there is none with --no-provenance-reason \"<a sentence of at least "
                      "three words>\" - the reason is written into the review record")
        return (typed, None, "typed by operator (--model-id); no provenance file - reason given: "
                + reason, None)
    try:
        prov = json.load(open(prov_p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return no(f"provenance file unreadable ({e})")
    got = prov.get("answered_by") if isinstance(prov, dict) else None
    if not isinstance(got, list) or not all(isinstance(g, str) and g.strip() for g in got):
        return no(f"provenance file is malformed (answered_by must be a list of model ids): {prov_p}")
    if not got:
        return no("provenance names NO answering model - unattributable, not filed", got)
    if reviewer == "zcode":
        return no(f"a zcode review has no CLI provenance, but this reply carries one answered "
                  f"by {got} - it was written by that model and is not filed as zcode", got)
    if pack is not None and prov.get("package") != pack:
        return no(f"the provenance belongs to package {prov.get('package')!r}, not {pack!r}", got)
    want = prov.get("reply_sha256")
    if not isinstance(want, str) or not want:
        return no("the provenance does not fingerprint its reply (no reply_sha256), so it "
                  "cannot vouch for this file", got)
    try:
        have = hashlib.sha256(open(transcript, "rb").read()).hexdigest()
    except OSError as e:
        return no(f"reply unreadable ({e})", got)
    if have != want:
        return no("the reply file is not the one the provenance signed (sha256 differs) - "
                  "edited or replaced after dispatch", got)
    req = prov.get("requested_model")
    if not isinstance(req, str) or not req.strip():
        return no("the provenance does not say which model the review was dispatched to "
                  "(requested_model missing or not text)", got)
    if family_of(req) != reviewer:
        return no(f"the reply was dispatched to {req!r} but is being filed as a {reviewer} review", got)
    other = [g for g in got if family_of(g) in REVIEW_FAMILIES and family_of(g) != reviewer]
    if other:
        return no(f"mixed-family reply: {got} - a review must come from one family", got)
    fam = [g for g in got if family_of(g) == reviewer]
    if not fam:
        return no(f"--reviewer {reviewer} but the answering model(s) {got} are another family - "
                  "a review is filed under the family that wrote it", got)
    if typed and typed not in fam:
        return no(f"--model-id {typed!r} is not a {reviewer} model that answered "
                  f"(provenance: {got}) - the record would carry a false signature", got)
    return (typed or fam[0]), got, "claude CLI modelUsage (provenance file)", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--reviewer", required=True, choices=["opus", "fable", "zcode"])
    ap.add_argument("--model-id", default=None,
                    help="only needed when the reply has no .provenance.json beside it; "
                         "when it has one, a --model-id that disagrees with it is refused")
    ap.add_argument("--no-provenance-reason", default=None,
                    help="required to file an opus/fable reply that has NO provenance file; "
                         "the reason is written into the review record")
    a = ap.parse_args()
    model_id, answered_by, model_source, why = resolve_model(
        a.reviewer, a.model_id, a.transcript, a.pack, a.no_provenance_reason)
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
