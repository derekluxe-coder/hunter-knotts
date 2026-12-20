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
                                    [--preview-legacy]
Exit 0 = every IN-SCOPE reading clean. Exit 1 = a handwritten reading lacks its
two proven readers. SCOPE IS NOT SILENT: readings outside the id filter print as
UNJUDGED, by id, with a count, and exit 0 says so in words. --preview-legacy
judges them too and prints WOULD-REFUSE lines WITHOUT touching the exit code.
"""
import json, re, sys


def _after(rid, cutoff):
    m1 = re.match(r"E(\d+)", str(rid or ""))
    m2 = re.match(r"E(\d+)", str(cutoff or ""))
    return bool(m1 and m2 and int(m1.group(1)) > int(m2.group(1)))


def in_scope(rd, cutoff):
    """Can this reading FAIL the gate? The id filter, named once and reused."""
    return _after(str((rd or {}).get("reading_id", "?")).split("-")[0], cutoff)


def unjudged(readings, policy):
    """Every reading the id filter puts OUT OF THE GATE'S REACH — measured, 18 Sep 2026.

    Check Q judged 20 of 190 readings and said NOTHING about the other 170:
    not passed, not failed, no output line. Every id shaped RT..., SH...,
    N..., NH..., JH..., audit..., and every E-numbered reading at or below the
    cutoff, fell through `continue` in silence — so the backbone rule of the
    method (two independent reader families on any handwriting) was enforced on
    one reading in ten and the report looked clean.

    LEGACY readings still cannot FAIL the gate: they were registered before the
    gate existed and are grandfathered debt, exactly like the other cutoffs in
    record/policy.json. What changes is that they can no longer be INVISIBLE —
    every one is printed by id, with a count, on every run.

    Returns [(reading_id, why_it_matters)] in file order.
    """
    cut = (policy or {}).get("cutoffs", {}).get("event_id_after", "E0000")
    out = []
    for rd in readings or []:
        if in_scope(rd, cut):
            continue
        rd = rd or {}
        if "hand" not in rd:
            why = "no 'hand' field - the gate cannot even tell handwriting from type"
        else:
            n = len(rd.get("engine_targets") or [])
            why = f"hand={rd.get('hand')}, {n} engine target(s) named"
        out.append((str(rd.get("reading_id", "?")), why))
    return out


def passing_readers(runs):
    ok = {}
    for r in runs or []:
        if r.get("controls_ok") and r.get("status") == "OK":
            ok.setdefault(r.get("target_id"), set()).add(r.get("reader"))
    return ok


def evaluate(readings, runs, policy, scope="cutoff"):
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
        if scope != "all" and not in_scope(rd, cut):
            continue   # LEGACY - never fails the gate; listed by unjudged()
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


def main(rd_path, runs_path, pol_path, preview=False):
    readings = json.load(open(rd_path, encoding="utf-8"))
    try:
        runs = json.load(open(runs_path, encoding="utf-8"))
    except FileNotFoundError:
        runs = []
    policy = json.load(open(pol_path, encoding="utf-8"))
    cut = (policy.get("cutoffs") or {}).get("event_id_after", "E0000")
    errors, oks = evaluate(readings, runs, policy)
    scoped = sum(1 for rd in readings or [] if in_scope(rd, cut))
    print("IN SCOPE (can FAIL this gate): %d of %d reading(s) - id after %s"
          % (scoped, len(readings or []), cut))
    for rid, hand, how in oks:
        print("OK      %s  %s  (%s)" % (rid, hand, how))
    for x in errors:
        print("REFUSED " + x)
    legacy = unjudged(readings, policy)
    if legacy:
        print()
        print("LEGACY - UNJUDGED BY CHECK Q: %d of %d reading(s) carry an id this gate's "
              "filter cannot reach. NOT passed, NOT failed - NO JUDGEMENT WAS MADE:"
              % (len(legacy), len(readings or [])))
        for rid, why in legacy:
            print("UNJUDGED %s  (%s)" % (rid, why))
    if preview:
        p_errors, p_oks = evaluate(readings, runs, policy, scope="all")
        print()
        print("PREVIEW --preview-legacy (scope=all; CANNOT change this gate's exit code): "
              "%d reading(s) would pass, %d line(s) would REFUSE" % (len(p_oks), len(p_errors)))
        for x in p_errors:
            print("WOULD-REFUSE " + x)
    if errors:
        print("RESULT: %d reading(s) violate the reader policy - publish refuses "
              "(%d in scope; %d legacy reading(s) UNJUDGED)" % (len(errors), scoped, len(legacy)))
        return 1
    print("RESULT: %d reading(s) after the cutoff satisfy the reader policy; "
          "%d legacy reading(s) UNJUDGED - no two-reader judgement was made on them"
          % (len(oks), len(legacy)))
    return 0


if __name__ == "__main__":
    _paths = [a for a in sys.argv[1:] if not a.startswith("-")]
    sys.exit(main(*_paths[:3], preview="--preview-legacy" in sys.argv))
