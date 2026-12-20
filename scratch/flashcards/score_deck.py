#!/usr/bin/env python3
"""score_deck.py -- score a model's reads against the English flashcard deck.

WHY NOT tools/ow_calibrate.py.  That tool is the trust gate for the
open-weights lane and it CANNOT score this deck, for three separate reasons,
each of which is a module constant rather than an argument:

  1. STEPS = ROOT/"scratch"/"prep_de"/"certify_steps.json" and
     CROPS = ROOT/"scratch"/"mcp_crops" are hard-coded at module level. Both
     point at the 18th-century German/Latin card set. There is no flag that
     moves them.
  2. Its pool rule is card_date(card) = card.split("_")[1], compared against
     INK_ONLY_FROM = "20260914". That parses a date out of a filename shaped
     like ctrl_<date>_NN. An English card id has no such field, so card_date
     returns "" or a garbage token, "" >= "20260914" is False, and EVERY
     English card would be silently filed as
     "transcript-derived (22.15a: suspect as a class)" -- the opposite of the
     truth, since these keys never touched a transcript or an HTR engine.
  3. It dispatches the reads itself through ow_reader (DeepInfra). This
     scorer never calls a model and never spends anything: it takes the reads
     from a JSON file, so ANY cheap lane can be scored without this script
     knowing one thing about that lane.

WHAT IT KEEPS FROM ow_calibrate, because these parts are right:
  * it scores with reading_engine._agrees ITSELF -- imported, never
    re-implemented. The instrument that guards a reading seat is the
    instrument that must measure a candidate for one.
  * it reports _agrees and exact SEPARATELY and refuses to average them.
  * it reports pools separately and prints no single merged headline number.

THE COMPARATOR-ARTIFACT GUARD, which ow_calibrate does not have.
reading_engine._agrees returns True when

    b.startswith(a[:4])  or  a.startswith(b[:4])

so a read of "Go" agrees with the expect "God", and a read of "Sher" agrees
with "Sheriff". On 14 Sep (22.15(j)) a control passed on exactly this
4-character prefix rule and the orchestrator's expect turned out to be wrong.
A short read is not a reading; it is the matcher being generous. Every
agreement driven by a read under 3 normalised characters is FLAGGED, and
every agreement that is not exact is reported as prefix/edit-tolerance
driven, separately, so it can never quietly inflate a score.

usage:
    python scratch/flashcards/score_deck.py --reads <reads.json>
    python scratch/flashcards/score_deck.py --reads <reads.json> --json out.json

reads.json may be any of:
    {"model": "name", "reads": {"fc0123456789": "Sheriff", ...}}
    {"model": "name", "reads": [{"card_id": "...", "read": "..."}, ...]}
    {"fc0123456789": "Sheriff", ...}
"""

import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(WS, "tools"))

import reading_engine as RE          # noqa: E402  THE PROJECT'S OWN COMPARATOR

DECK = os.path.join(HERE, "deck.json")
SHORT_READ_CHARS = 3


def load_reads(path):
    d = json.load(open(path, encoding="utf-8"))
    model = None
    if isinstance(d, dict) and "reads" in d:
        model = d.get("model") or d.get("lane")
        r = d["reads"]
    else:
        r = d
    out = {}
    if isinstance(r, dict):
        out = {k: v for k, v in r.items()}
    elif isinstance(r, list):
        for row in r:
            out[row.get("card_id") or row.get("id")] = row.get("read")
    else:
        raise SystemExit("reads file: expected a dict or a list")
    return model, out


def pools_of(card):
    """A card can sit in several pools; each is reported on its own line and
    they are NEVER averaged together."""
    p = ["ALL CARDS"]
    if card.get("ink_is_printed_type_not_handwriting"):
        p.append("printed copperplate (NOT handwriting)")
    else:
        p.append("handwriting")
    if card.get("printed_form_label_in_crop"):
        p.append("crop contains a printed form caption (context leak)")
    ey = card.get("eyes_on")
    if ey:
        p.append("eyes-on: " + ey["verdict"])
    else:
        p.append("eyes-on: NOT REVIEWED at full resolution")
    if card["ink"]["text_line_bands"] > 1:
        p.append("multi-band crop (>1 ink line: ambiguous which word)")
    if RE._norm(card["expect"]).isdigit():
        p.append("figure card (_agrees is exact by construction)")
    if len(RE._norm(card["expect"])) <= 4:
        p.append("expect <=4 chars (prefix rule is maximally generous here)")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reads", required=True, help="JSON file of the model's reads")
    ap.add_argument("--deck", default=DECK)
    ap.add_argument("--json", help="write the full result to this path")
    a = ap.parse_args()

    deck = json.load(open(a.deck, encoding="utf-8"))
    cards = {c["card_id"]: c for c in deck["cards"]}
    model, reads = load_reads(a.reads)

    unknown = [k for k in reads if k not in cards]
    rows = []
    for cid, card in cards.items():
        raw = reads.get(cid)
        answered = raw is not None and str(raw).strip() != ""
        read = str(raw) if answered else ""
        nread, nexp = RE._norm(read), RE._norm(card["expect"])
        # THE PROJECT'S OWN COMPARATOR. Not a local imitation of it.
        agrees = RE._agrees(read, card["expect"], card["compare_mode"]) if answered else False
        exact = (nread == nexp) if answered else False
        short = answered and len(nread) < SHORT_READ_CHARS
        # which _agrees branch carried a non-exact agreement
        driver = None
        if agrees and not exact:
            if nexp.startswith(nread[:4]) or nread.startswith(nexp[:4]):
                driver = "4-char prefix"
            else:
                driver = "<=2 letter edit tolerance"
        rows.append({
            "card_id": cid, "expect": card["expect"], "read": raw,
            "answered": answered, "agrees": agrees, "exact": exact,
            "agreement_driver": driver,
            "short_read_flag": short,
            "SUSPECT_AGREEMENT": bool(agrees and (short or not exact)),
            "norm_read_len": len(nread), "norm_expect_len": len(nexp),
            "pools": pools_of(card),
        })
    rows.sort(key=lambda r: (not r["answered"], r["expect"].lower()))

    w = max(len(r["expect"]) for r in rows) + 2
    print("=" * 108)
    print(f"DECK: {a.deck}")
    print(f"MODEL / LANE: {model or '(not named in the reads file)'}")
    print(f"comparator  : reading_engine._agrees  (imported from tools/, not re-implemented)")
    print(f"bar the KEYS met: {deck['verified_key_bar']['2_two_families']}; "
          f"exact on every read")
    print("=" * 108)
    print(f"{'card_id':14} {'expect':{w}} {'read':22} {'agree':6} {'exact':6} driver / flags")
    print("-" * 108)
    for r in rows:
        flags = []
        if r["short_read_flag"]:
            flags.append(f"SHORT READ <{SHORT_READ_CHARS} chars")
        if r["agreement_driver"]:
            flags.append("agreed via " + r["agreement_driver"])
        if not r["answered"]:
            flags.append("NO READ SUPPLIED")
        if r["SUSPECT_AGREEMENT"]:
            flags.insert(0, "SUSPECT")
        rd = "" if r["read"] is None else str(r["read"])
        print(f"{r['card_id']:14} {r['expect']:{w}} {rd[:22]:22} "
              f"{('yes' if r['agrees'] else 'no'):6} "
              f"{('yes' if r['exact'] else 'no'):6} {'; '.join(flags)}")

    # ---------------- tallies, per pool, never merged --------------------
    pool_rows = collections.defaultdict(list)
    for r in rows:
        for p in r["pools"]:
            pool_rows[p].append(r)

    def tally(rs):
        n = len(rs)
        ans = sum(1 for r in rs if r["answered"])
        ag = sum(1 for r in rs if r["agrees"])
        ex = sum(1 for r in rs if r["exact"])
        sus = sum(1 for r in rs if r["SUSPECT_AGREEMENT"])
        sh = sum(1 for r in rs if r["short_read_flag"])
        return (f"n={n:3d}  answered {ans:3d}  |  engine-agree {ag:3d}/{n:<3d}  "
                f"exact {ex:3d}/{n:<3d}  |  suspect agreements {sus:2d}  short reads {sh:2d}")

    print("\n" + "=" * 108)
    print("TALLY -- _agrees and exact are reported SEPARATELY and are never averaged.")
    print("=" * 108)
    order = ["ALL CARDS", "handwriting", "printed copperplate (NOT handwriting)"]
    for p in order + sorted(k for k in pool_rows if k not in order):
        if p in pool_rows:
            print(f"  {p:58} {tally(pool_rows[p])}")

    sus = [r for r in rows if r["SUSPECT_AGREEMENT"]]
    print("\n  COMPARATOR-ARTIFACT GUARD")
    print(f"    agreements that are NOT exact  : {sum(1 for r in rows if r['agrees'] and not r['exact'])}")
    print(f"    agreements from a short read   : {sum(1 for r in sus if r['short_read_flag'])}"
          f"   (read under {SHORT_READ_CHARS} normalised characters)")
    print(f"    every SUSPECT agreement below is an agreement the matcher granted "
          f"WITHOUT an exact match;")
    print(f"    the ones marked [SHORT] were granted to a read of under "
          f"{SHORT_READ_CHARS} normalised characters:")
    for r in sus:
        print(f"      {'[SHORT]' if r['short_read_flag'] else '       '} {r['card_id']}  "
              f"expect {r['expect']!r}  read {r['read']!r}  "
              f"-> {r['agreement_driver'] or 'short read'}")
    if not sus:
        print("      none")

    if unknown:
        print(f"\n  reads supplied for {len(unknown)} card id(s) that are NOT in this deck: "
              f"{unknown[:8]}{' ...' if len(unknown) > 8 else ''}")
    missing = [r["card_id"] for r in rows if not r["answered"]]
    if missing:
        print(f"  cards with NO read supplied: {len(missing)} "
              f"(counted as neither agree nor exact, never as correct)")

    print("\n  NO SINGLE HEADLINE NUMBER IS PRINTED, AND THAT IS DELIBERATE.")
    print("    Merging _agrees with exact hides which one carried the score, and")
    print("    merging the pools hides that a card whose crop contains the printed")
    print("    caption STATE hands a place-name answer to anything that can read")
    print("    print. Quote the lines above, with their pool names, or quote nothing.")
    print("    And these keys carry NO counted stroke justification (22.15(j)) --")
    print("    see DECK_17SEP.md before this number gates anything.")

    if a.json:
        json.dump({"deck": a.deck, "model": model,
                   "scored_by": "reading_engine._agrees (imported)",
                   "short_read_chars": SHORT_READ_CHARS,
                   "pools": {p: tally(rs) for p, rs in pool_rows.items()},
                   "unknown_card_ids": unknown,
                   "rows": rows},
                  open(a.json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"\n  written: {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
