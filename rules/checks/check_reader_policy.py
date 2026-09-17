#!/usr/bin/env python3
"""Check Q — THE MODEL TABLE IS ENFORCED WHERE THE LEDGER CAN SEE IT (5 Sep 2026).

Who read a handwritten word is not a matter of trust: the reading engine's ledger
(scratch/vision_test/engine/runs.json) records every run, its reader, and whether
its controls passed. A reading registered after the cutoff says which HAND it
came from and, for handwriting, which engine targets carried the blind reads:

  record/readings.json entry (new fields, required after the cutoff):
    "hand": "handwritten" | "typed" | "printed" | "mixed"
    "engine_targets": ["m322-father-name-fullres"]      # required when hand is handwritten or mixed

THE LAW (record/policy.json → readers):
  1. every reading after the cutoff carries `hand`;
  2. a handwritten/mixed reading carries at least one engine target, and for each
     target the ledger shows a PASSING run (controls_ok) by EVERY required reader
     (policy: one cowork-opus + one cowork-fable) — two model voices, both proven
     on control words in that run;
  3. a passing run by a forbidden reader (the bulk tier) counts for nothing on a
     decisive word;
  4. a typed/printed reading needs no target: the orchestrator reads it at
     magnification and the OCR cross-check in publish.py is its second reader.

Usage: python check_reader_policy.py <readings.json> <runs.json> <policy.json>
Exit 0 = clean. Exit 1 = a handwritten reading lacks its two proven readers.
"""
import json, re, sys


def _after(rid, cutoff):
    m1 = re.match(r"E(\d+)", str(rid or ""))
    m2 = re.match(r"E(\d+)", str(cutoff or ""))
    return bool(m1 and m2 and int(m1.group(1)) > int(m2.group(1)))


def passing_readers(runs):
    ok = {}
    for r in runs or []:
        if r.get("controls_ok") and r.get("status") == "OK":
            ok.setdefault(r.get("target_id"), set()).add(r.get("reader"))
    return ok


def evaluate(readings, runs, policy):
    pol = (policy or {}).get("readers") or {}
    cut = (policy or {}).get("cutoffs", {}).get("event_id_after", "E0000")
    required = list(pol.get("required_readers_handwriting") or ["cowork-opus", "cowork-fable"])
    banned = set(pol.get("banned_readers") or [])          # 5 Sep 2026: Derek removed Sonnet
    banned_on = str(pol.get("banned_on") or "")
    forbidden = set(pol.get("forbidden_readers_decisive") or []) | banned
    hands = set(pol.get("hand_values") or ["handwritten", "typed", "printed", "mixed"])
    ok_by_target = passing_readers(runs)
    errors, oks = [], []
    # a banned reader's run cited by ANY reading after the cutoff is refused by name, whatever
    # else the target has; a banned run dated after the ban that nothing cites is history
    cited = {t for rd in readings or [] if _after(str(rd.get("reading_id", "?")).split("-")[0], cut) for t in (rd.get("engine_targets") or [])}
    for r in runs or []:
        if r.get("reader") in banned and r.get("target_id") in cited:
            ts = str(r.get("ts") or "")
            iso = f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]}T{ts[9:11]}:{ts[11:13]}:{ts[13:15]}" if len(ts) >= 15 else ts
            errors.append(f"run {r.get('run_id')}: BANNED reader {r.get('reader')} (removed on Derek's word, {banned_on[:10]}) is cited by a reading after the cutoff"
                          + (" and was run AFTER the ban" if iso and iso > banned_on else "") + " - it counts for nothing and may not be cited")
    for rd in readings or []:
        rid = rd.get("reading_id", "?")
        if not _after(rid.split("-")[0], cut):
            continue
        hand = rd.get("hand")
        if hand not in hands:
            errors.append(f"{rid}: no legal 'hand' field (one of {sorted(hands)}) - the gate cannot tell handwriting from type")
            continue
        if hand in ("typed", "printed"):
            oks.append((rid, hand, "orchestrator + OCR cross-check"))
            continue
        targets = rd.get("engine_targets") or []
        if not targets:
            errors.append(f"{rid}: {hand} reading with no engine_targets - a handwritten word without blind controlled readers is a guess")
            continue
        for t in targets:
            got = {x for x in ok_by_target.get(t, set()) if x not in forbidden}
            missing = [x for x in required if x not in got]
            if missing:
                errors.append(f"{rid}: engine target {t} lacks a passing run by {missing} (has {sorted(got) or 'none'})")
            else:
                # 17 Sep 2026: control cards became OPTIONAL by policy, because
                # they are unobtainable on printed forms and on dense
                # interleaved hands (measured on two Indiana certificates and
                # one Kentucky will book). all({}) was already True, so
                # control-free runs had ALWAYS satisfied this check silently.
                # They are now surfaced: still accepted, never invisible. The
                # two-reader requirement above is untouched and is what this
                # check exists to enforce.
                unc = sorted({x.get("reader") for x in (runs or [])
                              if x.get("target_id") == t and x.get("uncontrolled")
                              and x.get("status") == "OK"})
                note = f"{t}: {', '.join(sorted(got))}"
                if unc:
                    note += (f"  [UNCONTROLLED: no control card was offered to "
                             f"{', '.join(unc)}; rests on two independent "
                             f"readers and the recorded disagreement]")
                oks.append((rid, hand, note))
    return errors, oks


def main(rd_path, runs_path, pol_path):
    readings = json.load(open(rd_path, encoding="utf-8"))
    try:
        runs = json.load(open(runs_path, encoding="utf-8"))
    except FileNotFoundError:
        runs = []
    policy = json.load(open(pol_path, encoding="utf-8"))
    errors, oks = evaluate(readings, runs, policy)
    for rid, hand, how in oks:
        print("OK      %s  %s  (%s)" % (rid, hand, how))
    for x in errors:
        print("REFUSED " + x)
    if errors:
        print("RESULT: %d reading(s) violate the reader policy - publish refuses" % len(errors))
        return 1
    print("RESULT: %d reading(s) after the cutoff satisfy the reader policy" % len(oks))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
