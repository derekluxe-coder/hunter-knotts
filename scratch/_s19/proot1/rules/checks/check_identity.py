#!/usr/bin/env python3
"""Check N — IDENTITY IS DATA, NOT PROSE (5 Sep 2026, Derek: "hard code it").

The judgement "this document is about OUR person" used to live in a paragraph
(the `basis` field). A gate cannot weigh a paragraph. It can weigh a block:

  record/identities.json entry:
    {"identity_id": "ID001", "person_ahn": 46,
     "source_ids": ["media/322_..."],                # the document(s) being tied to the person
     "facts": [{"type": "name",         "claim": "Nathaniel Birkinbine", "from": ["media/322_..."]},
               {"type": "relationship", "claim": "wife Margaret, born North Carolina", "from": ["media/227_...", "..."]},
               {"type": "place",        "claim": "Madison County, Indiana", "from": ["media/227_...", "media/322_..."]},
               {"type": "date",         "claim": "born 1848", "from": ["media/227_...", "media/322_..."]}],
     "established": "2026-09-05", "by": "E0255", "note": "..."}

THE LAW (numbers from record/policy.json → identity):
  1. every CONFIRMED event registered after the cutoff that cites an imaged
     document (media/...) for a chart person needs a block covering that
     (person, document) pair — an exempt type (method_finding etc.) needs none;
  2. a block has at least `min_facts` facts and at least `min_non_name_facts`
     whose type is not "name"  — SAME NAME IS NOT SAME PERSON, as arithmetic;
  3. every fact names at least one source in `from`, every such source exists
     in sources.json, and the fact's claim shares a distinctive word (>= 4
     letters or a 4-digit year) with the caption/transcription of at least one
     of them — a fact nobody can find in the cited document is not a fact;
  4. a block with fewer than `thin_below_*` facts is THIN: legal, but check O
     then requires a second-model review before the link publishes.

Usage: python check_identity.py <events.json> <identities.json> <sources.json> <policy.json>
Exit 0 = clean. Exit 1 = at least one CONFIRMED event without a legal block.
The module exposes evaluate() for integrity.py and tools; it never writes.
"""
import json, re, sys, unicodedata

EXEMPT_DEFAULT = ("method_finding", "date_correction", "CORRECTION", "identity_statement")


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def _tokens(s):
    return {t for t in re.findall(r"[a-z]{4,}|\d{4}", _norm(s))}


def _after(eid, cutoff):
    m1, m2 = re.match(r"E(\d+)", str(eid or "")), re.match(r"E(\d+)", str(cutoff or ""))
    return bool(m1 and m2 and int(m1.group(1)) > int(m2.group(1)))


def _is_media(sid):
    return str(sid or "").startswith("media/")


def evaluate(events, identities, sources, policy):
    """Return (errors, thin, covered) —
    errors : list of strings, each a CONFIRMED event without a legal identity block
    thin   : set of event_ids whose identity block is legal but thin (check O escalates)
    covered: dict event_id -> identity_id used"""
    pol = (policy or {}).get("identity", {})
    cut = (policy or {}).get("cutoffs", {}).get("event_id_after", "E0000")
    min_facts = int(pol.get("min_facts", 3))
    min_nn = int(pol.get("min_non_name_facts", 1))
    thin_f = int(pol.get("thin_below_facts", 4))
    thin_nn = int(pol.get("thin_below_non_name_facts", 2))
    exempt = set(pol.get("exempt_event_types") or EXEMPT_DEFAULT)
    src = {s["id"]: s for s in sources if isinstance(s, dict) and s.get("id")}

    # index identity blocks by (person, source)
    blocks = {}
    block_problems = {}
    for b in identities or []:
        bid = b.get("identity_id", "?")
        facts = b.get("facts") or []
        problems = []
        if len(facts) < min_facts:
            problems.append(f"only {len(facts)} fact(s), policy wants {min_facts}")
        nn = [f for f in facts if str(f.get("type")) != "name"]
        if len(nn) < min_nn:
            problems.append(f"only {len(nn)} non-name fact(s) - same name is not same person")
        for i, f in enumerate(facts):
            frm = f.get("from") or []
            if not frm:
                problems.append(f"fact {i+1} names no source")
                continue
            missing = [x for x in frm if x not in src]
            if missing:
                problems.append(f"fact {i+1} cites unknown source(s) {missing}")
            claim_t = _tokens(f.get("claim"))
            hay = set()
            for x in frm:
                s = src.get(x) or {}
                hay |= _tokens((s.get("caption") or "") + " " + (s.get("transcription") or "") + " " + x)
            if claim_t and not (claim_t & hay):
                problems.append(f"fact {i+1} '{str(f.get('claim'))[:40]}' shares no word with its cited source(s)")
        block_problems[bid] = problems
        is_thin = (len(facts) < thin_f) or (len(nn) < thin_nn)
        for sid in b.get("source_ids") or []:
            blocks[(b.get("person_ahn"), sid)] = (bid, problems, is_thin)

    errors, thin, covered = [], set(), {}
    bad = set()
    for e in events:
        eid = e.get("event_id")
        if not _after(eid, cut):
            continue
        if not str(e.get("confidence", "")).startswith("CONFIRMED"):
            continue
        if e.get("type") in exempt or e.get("subject_is_not_a_person"):
            continue
        a = e.get("person_ahn")
        if a is None:
            continue
        for sid in e.get("source_ids") or []:
            if not _is_media(sid):
                continue
            hit = blocks.get((a, sid))
            if not hit:
                errors.append(f"{eid}: CONFIRMED and cites {sid} for ahn {a}, but no identity block ties that "
                              f"document to that person (record/identities.json) - same name is not same person")
                bad.add(eid)
                continue
            bid, problems, is_thin = hit
            if problems:
                errors.append(f"{eid}: identity block {bid} is not legal: " + "; ".join(problems))
                bad.add(eid)
                continue
            covered[eid] = bid
            if is_thin:
                thin.add(eid)
    for eid in bad:
        covered.pop(eid, None)
        thin.discard(eid)
    return errors, thin, covered


def main(ev_path, id_path, src_path, pol_path):
    events = json.load(open(ev_path, encoding="utf-8"))
    identities = json.load(open(id_path, encoding="utf-8"))
    sources = json.load(open(src_path, encoding="utf-8"))
    policy = json.load(open(pol_path, encoding="utf-8"))
    errors, thin, covered = evaluate(events, identities, sources, policy)
    for eid, bid in sorted(covered.items()):
        print("OK      %s  identity %s%s" % (eid, bid, "  (THIN - check O escalates)" if eid in thin else ""))
    for x in errors:
        print("REFUSED " + x)
    if errors:
        print("RESULT: %d CONFIRMED event(s) without a legal identity block - publish refuses" % len(errors))
        return 1
    print("RESULT: identity blocks legal for %d event(s) after the cutoff (%d thin)" % (len(covered), len(thin)))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
