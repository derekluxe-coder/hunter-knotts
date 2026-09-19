#!/usr/bin/env python3
"""Check O — THE SECOND OPINION IS A RECORD, NOT A HABIT (5 Sep 2026).

"Ask the Fable helper if you're unsure" cannot be checked: only the model knows it
was unsure. So "unsure" is replaced by CONDITIONS THE MACHINE CAN SEE, and the
second opinion by a FILE it can find:

  record/reviews.json entry:
    {"review_id": "RV001", "kind": "verifier" | "second_opinion",
     "reviewer": "opus" | "fable",  "model_id": "claude-opus-5",
     "transcript": "scratch/reviews/RV001.txt",     # the reviewer's verbatim reply, on disk
     "decoy_id": "E0299", "decoy_caught": true,     # the planted altered item, and whether it was flagged
     "covered": ["E0267", "E0268"],                 # items the reviewer marked AGREES
     "flagged": ["E0269"],                          # items marked DISAGREES / CANNOT TELL
     "date": "2026-09-05"}

THE LAW (record/policy.json → review):
  1. every event registered after the cutoff that carries a quote must be in the
     `covered` list of a VALID verifier review;
  2. a CONFIRMED event after the cutoff whose type is a link type, or which meets
     an escalation condition (thin identity, unresolved letters in one of its
     readings, a single source, an open conflict on the person), must ALSO be in
     the `covered` list of a VALID second_opinion review;
  3. a review is VALID only if: decoy_caught is true; the reviewer is an allowed
     model; the transcript file exists on disk.  A review that missed its decoy
     is VOID and covers nothing - the same law that voids a reader who fails a
     control word;
  4. an event in `flagged` is not covered until it is fixed and re-reviewed, or
     downgraded / withdrawn.

Usage: python check_review.py <events.json> <reviews.json> <readings.json> <conflicts.json>
                              <identities.json> <sources.json> <policy.json> <root_dir>
Exit 0 = clean. Exit 1 = a required review is missing or void.
evaluate() is used by integrity.py; nothing here writes.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_identity  # noqa: E402

SETTLED = ("RESOLVED", "CLOSED", "SETTLED", "EXPLAINED")


def _after(eid, cutoff):
    return check_identity._after(eid, cutoff)


def _valid_reviews(reviews, policy, root):
    pol = policy.get("review") or {}
    allowed = set(pol.get("reviewer_models_allowed") or ["opus", "fable"])
    # THE LOOPHOLE THIS CLOSES (18 Sep 2026). `reviewer_models_allowed` is a flat
    # list, so BOTH kinds of review passed if they came from EITHER model - and
    # two reviews by the SAME model would satisfy the check while being one
    # family wearing two hats. That is not a second opinion; it is the same
    # reader agreeing with itself, which is the exact failure the decoy and the
    # two-family rule exist to prevent. It became reachable the moment the other
    # family hit a spend limit mid-session and the tempting shortcut was to run
    # opus twice. record/policy.json already names WHICH model does WHICH job
    # (review.verifier_model, review.second_opinion_model); the check simply
    # never read those fields. Now it does, and a review by the wrong model for
    # its kind is VOID rather than silently accepted.
    kind_model = {"verifier": pol.get("verifier_model"),
                  "second_opinion": pol.get("second_opinion_model")}
    valid, void = [], []
    for r in reviews or []:
        rid = r.get("review_id", "?")
        why = []
        if r.get("decoy_caught") is not True:
            why.append("decoy not caught (or not recorded) - the reviewer failed its control")
        if str(r.get("reviewer")) not in allowed:
            why.append(f"reviewer '{r.get('reviewer')}' not in policy {sorted(allowed)}")
        want = kind_model.get(r.get("kind"))
        if want and str(r.get("reviewer")) != str(want):
            why.append(
                f"reviewer '{r.get('reviewer')}' is not the model policy assigns to a "
                f"'{r.get('kind')}' review (policy says '{want}') - a review by the wrong "
                f"model family is not the independent opinion this kind is for")
        t = r.get("transcript")
        if not t or not os.path.exists(os.path.join(root, t)):
            why.append(f"transcript '{t}' not on disk")
        if r.get("kind") not in ("verifier", "second_opinion"):
            why.append(f"kind '{r.get('kind')}' unknown")
        (void if why else valid).append((rid, r, why))
    return valid, void


def evaluate(events, reviews, readings, conflicts, identities, sources, policy, root):
    cut = (policy or {}).get("cutoffs", {}).get("event_id_after", "E0000")
    pol = (policy or {}).get("review") or {}
    link_types = set(pol.get("link_types") or ["parentage", "marriage", "identity_statement", "index_entry"])
    esc = pol.get("escalate_when") or {}
    valid, void = _valid_reviews(reviews, policy, root)
    covered_by = {"verifier": {}, "second_opinion": {}}
    reviewer_of = {}
    flagged = set()
    for rid, r, _ in valid:
        reviewer_of[rid] = str(r.get("reviewer"))
        for eid in r.get("covered") or []:
            covered_by[r["kind"]].setdefault(eid, []).append(rid)
        for eid in r.get("flagged") or []:
            flagged.add(eid)

    # SECOND LAYER, deliberately independent of the policy fields above. Even if
    # verifier_model / second_opinion_model are later removed or blanked, an
    # event's two covering reviews must still come from DIFFERENT model
    # families. One model reviewing its own work twice is not two opinions no
    # matter what the configuration says, so this rule is enforced structurally
    # rather than by naming models.
    same_family = []
    for eid, vids in (covered_by.get("verifier") or {}).items():
        sids = (covered_by.get("second_opinion") or {}).get(eid) or []
        if not sids:
            continue
        vmods = {reviewer_of.get(i) for i in vids}
        smods = {reviewer_of.get(i) for i in sids}
        if vmods and smods and vmods == smods:
            same_family.append(
                f"{eid}: its verifier and its second opinion are BOTH "
                f"'{sorted(vmods)[0]}' - the same model reviewing its own work twice "
                f"is one opinion, not two")

    # escalation inputs
    _, thin, _ = check_identity.evaluate(events, identities, sources, policy)
    unresolved = set()
    for rd in readings or []:
        if "[" in str(rd.get("text_read") or ""):
            unresolved.add(str(rd.get("reading_id", "")).split("-")[0])
    open_conf = set()
    for c in conflicts or []:
        st = str(c.get("status") or "").upper()
        if not any(w in st for w in SETTLED) and isinstance(c.get("subject_ahn"), int):
            open_conf.add(c["subject_ahn"])

    errors, notes = [], []
    errors.extend(same_family)
    for eid_, r, why in void:
        notes.append(f"review {eid_} is VOID: " + "; ".join(why))
    for e in events:
        eid = e.get("event_id")
        if not _after(eid, cut):
            continue
        conf = str(e.get("confidence", ""))
        if e.get("quote") and eid not in covered_by["verifier"]:
            errors.append(f"{eid}: no VALID verifier review covers it" + (" (it is FLAGGED by a reviewer)" if eid in flagged else ""))
        if not conf.startswith("CONFIRMED"):
            continue
        reasons = []
        if e.get("type") in link_types:
            reasons.append(f"link type '{e.get('type')}'")
        if esc.get("identity_thin", True) and eid in thin:
            reasons.append("thin identity block")
        if esc.get("reading_has_unresolved_letters", True) and eid in unresolved:
            reasons.append("a reading carries unresolved letters")
        if esc.get("single_source", True) and len(e.get("source_ids") or []) < 2:
            reasons.append("single source")
        if esc.get("open_conflict_on_person", True) and e.get("person_ahn") in open_conf:
            reasons.append("open conflict on this person")
        if reasons and eid not in covered_by["second_opinion"]:
            errors.append(f"{eid}: CONFIRMED with {', '.join(reasons)} but no VALID second-opinion review covers it")
    return errors, notes, covered_by, flagged


def main(ev, rv, rd, cf, idp, src, pol, root):
    L = lambda p: json.load(open(p, encoding="utf-8"))
    events, reviews, readings, conflicts = L(ev), L(rv), L(rd), L(cf)
    identities, sources, policy = L(idp), L(src), L(pol)
    errors, notes, covered_by, flagged = evaluate(events, reviews, readings, conflicts, identities, sources, policy, root)
    for n in notes:
        print("VOID    " + n)
    for kind, m in covered_by.items():
        for eid, rids in sorted(m.items()):
            print("OK      %s  %s by %s" % (eid, kind, ",".join(rids)))
    for x in errors:
        print("REFUSED " + x)
    if errors:
        print("RESULT: %d event(s) lack a required valid review - publish refuses" % len(errors))
        return 1
    print("RESULT: every event after the cutoff carries the reviews policy requires")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:9]))
