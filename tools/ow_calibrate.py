#!/usr/bin/env python3
"""ow_calibrate.py -- the TRUST GATE for the open-weights reader lane.

Derek's order, 16 Sep 2026, part 5:

    "Before the policy trusts it: re-run calibration through the project's own
     certify machinery, control cards only. The tryout is evidence, not the
     trust gate. Until the policy.json edit lands, the standing instruction
     stands: if fable hits credit limits, report and stop - do not substitute."

THE DIFFERENCE BETWEEN THIS AND THE 16 SEP TRYOUT, which is the whole point:
the tryout scored itself with a local re-implementation of the engine's
comparator. This scores with reading_engine._agrees ITSELF, against the
expects recorded in scratch/prep_de/certify_steps.json -- the same cards, the
same expects and the same arithmetic that decide whether a Claude reader's run
is OK or VOID. A lane that is going to sit in a reading seat has to be measured
by the instrument that guards that seat, not by one built beside it.

CONTROL CARDS ONLY. No target band is read. Two reasons and both are binding:
a target read would spend evidence on a lane the policy has not cleared, and
this orchestrator has already seen step 1's and step 2's content, so it must
not put a fresh reading of either into circulation (the standing contamination
note in NEXT_SESSION.md).

WHAT THIS CANNOT TELL YOU, stated up front because the number will look precise:
only 2 of the 12 cards on disk were cut to the ink-only standard 22.15(a)
requires ("expect assigned from the ink with no transcript consulted"). The
other 10 come from the 12-13 Sep batches, whose expects were stamped in by
make_control from a Transkribus reading -- a LEAD, not a reading (22.4). Scoring
a model against those is scoring it against another machine's guess about the
same ink. So the two pools are reported SEPARATELY and never averaged into one
headline, and the ink-only pool is n=2, which is not a calibration -- it is a
smoke test with a good pedigree.

usage:
    python tools/ow_calibrate.py --dry-run     # show the set, spend nothing
    python tools/ow_calibrate.py               # run it (needs the offsite gate)
"""

import argparse
import datetime as _dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import ow_reader                                    # noqa: E402
import reading_engine as RE                         # noqa: E402

STEPS = ROOT / "scratch" / "prep_de" / "certify_steps.json"
CROPS = ROOT / "scratch" / "mcp_crops"

# 22.15(a) landed on 14 Sep: before it, make_control stamped the MACHINE's
# reading into every card's expect. Cards cut on or after that date had their
# expect named by eye from the ink with the transcript closed.
INK_ONLY_FROM = "20260914"


def card_date(card: str) -> str:
    parts = card.split("_")
    return parts[1] if len(parts) > 1 else ""


def load_cards():
    d = json.loads(STEPS.read_text(encoding="utf-8"))
    out = []
    for step in sorted(d):
        for c in d[step].get("controls", []):
            img = CROPS / (c["card"] + ".jpg")
            if not img.exists():
                continue
            out.append({
                "step": step, "card": c["card"], "expect": c["expect"],
                "image": img,
                "pool": ("ink-only" if card_date(c["card"]) >= INK_ONLY_FROM
                         else "transcript-derived (22.15a: suspect as a class)"),
            })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    cards = load_cards()
    if not cards:
        print("REFUSE: no control card images found on disk.")
        return 2

    ink = [c for c in cards if c["pool"] == "ink-only"]
    print(f"calibration set: {len(cards)} card(s) on disk "
          f"({len(ink)} ink-only, {len(cards)-len(ink)} transcript-derived)")
    for c in cards:
        print(f"  step {c['step']}  {c['card']}  expect {c['expect']!r}  "
              f"[{c['pool'].split(' ')[0]}]")

    if a.dry_run:
        print("\nDRY RUN -- nothing sent.")
        return 0

    # The gate that governs every read of a record crop through this lane.
    if not ow_reader.offsite_upload_allowed():
        print("\nREFUSE: record/policy.json readers.offsite_upload_ok is false.\n"
              "  Every card above is a crop of a record image, and this lane can\n"
              "  only read one by UPLOADING it to DeepInfra. That flag is Derek's\n"
              "  decision, recorded in the tool ledger: 'Set true only on Derek's\n"
              "  word, in this file.'\n"
              "  NOTHING WAS SENT. The calibration is staged and one flag away.")
        return 3

    budget = len(cards) * ow_reader.MAX_ITEM_USD
    spent = ow_reader.spend_last_24h()
    if spent + budget > ow_reader.DAILY_USD_CAP:
        print(f"\nREFUSE: daily cap -- ${spent:.4f} spent, this batch could cost "
              f"up to ${budget:.4f}, cap ${ow_reader.DAILY_USD_CAP:.2f}.")
        return 3
    key = ow_reader.secret("DEEPINFRA_API_KEY")
    if not key:
        print("\nREFUSE: no DEEPINFRA_API_KEY -- the lane is dry.")
        return 2

    rows, errors = [], 0
    for c in cards:
        body = ow_reader.build_request(ow_reader.PROMPT_WORD, [c["image"]])
        status, payload, raw = ow_reader.call_api(body, key)
        reply, usage, finish = ow_reader.extract(payload or {})
        cost, src = ow_reader.cost_of(usage)
        swap, answered = ow_reader.model_check(payload or {})
        bad = swap or ow_reader.reply_is_unusable(reply, status, None, finish,
                                                  payload)
        ow_reader.append_journal({
            "ts": ow_reader._now(), "tool": "ow_calibrate",
            "purpose": "calibration", "card": c["card"], "step": c["step"],
            "requested_model": ow_reader.MODEL_ID, "answered_by": answered,
            "endpoint": ow_reader.BASE_URL,
            "images": [{"path": str(c["image"]),
                        "sha1": ow_reader.sha1_bytes(c["image"].read_bytes()),
                        "bytes": c["image"].stat().st_size}],
            "prompt_sha1": ow_reader.sha1_bytes(
                ow_reader.PROMPT_WORD.encode("utf-8")),
            "http_status": status, "finish_reason": finish,
            "tokens": {"prompt": usage.get("prompt_tokens"),
                       "completion": usage.get("completion_tokens"),
                       "total": usage.get("total_tokens")},
            "cost_usd": cost, "cost_source": src,
            "ok": bad is None, "refusal": bad, "out": None,
        })
        if bad:
            errors += 1
            print(f"  {c['card']}  REFUSED: {bad}")
            rows.append({**c, "read": None, "agrees": False, "refusal": bad,
                         "cost": cost})
            continue
        read = reply.strip().splitlines()[0].strip() if reply.strip() else ""
        # THE PROJECT'S OWN COMPARATOR, not a local imitation of it.
        mode = "capital" if len(RE._norm(c["expect"])) == 1 else "word"
        agrees = RE._agrees(read, c["expect"], mode)
        exact = RE._norm(read) == RE._norm(c["expect"])
        rows.append({**c, "read": read, "agrees": agrees, "exact": exact,
                     "refusal": None, "cost": cost})
        print(f"  {c['card']}  read {read!r:18} expect {c['expect']!r:14} "
              f"-> {'AGREE' if agrees else 'DISAGREE'}"
              f"{' (exact)' if exact else ''}")

    def tally(rs):
        n = len(rs)
        if not n:
            return "n=0"
        ag = sum(1 for r in rs if r["agrees"])
        ex = sum(1 for r in rs if r.get("exact"))
        return f"n={n}  engine-agree {ag}/{n}  exact {ex}/{n}"

    inks = [r for r in rows if r["pool"] == "ink-only"]
    trs = [r for r in rows if r["pool"] != "ink-only"]
    spend = sum(r["cost"] for r in rows if isinstance(r.get("cost"), (int, float)))

    print("\n=== CALIBRATION RESULT (scored by reading_engine._agrees) ===")
    print(f"  INK-ONLY cards (22.15a standard) : {tally(inks)}")
    print(f"  transcript-derived cards         : {tally(trs)}")
    print(f"  dispatch errors                  : {errors}")
    print(f"  spend                            : ${spend:.5f}")
    print("\n  The ink-only pool is the only one that measures the MODEL rather")
    print("  than its agreement with another machine's guess. At n="
          f"{len(inks)} it is a smoke")
    print("  test, not a calibration. Say so wherever this number is quoted.")

    stamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = ROOT / "scratch" / "prep_de" / f"ow_calibration_{stamp}.json"
    out.write_text(json.dumps(
        {"model": ow_reader.MODEL_ID, "scored_by": "reading_engine._agrees",
         "ink_only": tally(inks), "transcript_derived": tally(trs),
         "errors": errors, "spend_usd": spend,
         "rows": [{k: (str(v) if isinstance(v, Path) else v)
                   for k, v in r.items()} for r in rows]},
        indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n  written: {out}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
