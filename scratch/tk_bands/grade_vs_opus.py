#!/usr/bin/env python3
"""grade_vs_opus.py -- grade the Transkribus STEP-1 BAND reads against the
certified cowork-opus reading of the SAME band. ZERO CREDITS.

This is the second half of Derek's 17 Sep order -- "or grade band reads against
the opus readings on file". It costs nothing: both sides already exist on disk.

  TK side   scratch/tk_results/tkaud-step1band-m{579509,27457}-r1.txt
            paid for during the 17 Sep audition, at the certify step's own
            geometry (region [1840,1015,980,245], pad 0, scale 4).
  KEY side  scratch/vision_test/engine/r0484_20260914_194609/transcript.txt
            cowork-opus, target s1q1, status OK on the engine ledger -- i.e. it
            PASSED its control gate. The geometry is checked against the step,
            not assumed: this script refuses to grade if the run's target_spec
            does not match certify_steps.json step 1 exactly.

WHY THIS IS THE ONLY BAND MEASUREMENT THAT CAN BE MADE AT ALL
AUDITION_17SEP.md had to report the step-1 band as "Unscored -- the band is the
target and has no `expect`, so _agrees cannot score it." That was true of the
CONTROL comparator. It is not true of the record's own certified reading, which
is a line-by-line transcription of that exact band. Grading against it turns the
one input both models handled into actual evidence.

WHAT IT IS NOT
  * NOT a seat gate. cowork-opus is one certifying reader, not ground truth; the
    project's own rule is that a link is CONFIRMED by a document, and a reader
    is a witness. A high score here means "agrees with the reader the record
    already trusts on this band", which is corroboration, not proof.
  * NOT symmetric. Where opus wrote a description instead of a transcription
    ("unresolvable", "one long word with ascenders at ...") there is nothing to
    grade, and those lines are EXCLUDED FROM THE DENOMINATOR and counted
    separately -- never scored as a Transkribus failure.
  * NOT registered. Evidence only; record/ is untouched.

CONTAMINATION FENCE: step 1 feeds C035 (the two-Kaspars question), so the band
text answers an open question. This script prints METRICS and per-line CER by
default and writes the aligned text to JSON; pass --show to print the text.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import reading_engine as RE            # noqa: E402  the project's OWN comparator

ENG = ROOT / "scratch" / "vision_test" / "engine"
RESULTS = ROOT / "scratch" / "tk_results"
STEPS = ROOT / "scratch" / "prep_de" / "certify_steps.json"
OUT = Path(__file__).resolve().parent / "out"

KEY_RUN = "r0484_20260914_194609"
TK_READS = {579509: "tkaud-step1band-m579509-r1",
            27457: "tkaud-step1band-m27457-r1"}
MODELS = {579509: "Text Titan II", 27457: "German Kurrent (27457)"}


def lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def cer(read, key):
    a, b = RE._norm(read), RE._norm(key)
    if not b:
        return None
    return round(lev(a, b) / len(b), 3)


def load_key():
    """Extract cowork-opus's per-line transcription, and REFUSE if the run is
    not an OK run on the exact step-1 geometry."""
    runs = json.loads((ENG / "runs.json").read_text(encoding="utf-8"))
    rec = next((r for r in runs if r.get("run_id") == KEY_RUN), None)
    if rec is None:
        sys.exit(f"REFUSE: {KEY_RUN} is not on the engine ledger -- it is not a "
                 f"vote and cannot be a key.")
    if str(rec.get("status", "")).upper() != "OK":
        sys.exit(f"REFUSE: {KEY_RUN} status is {rec.get('status')!r}, not OK. A "
                 f"run that failed its own controls cannot grade another lane.")
    step1 = json.loads(STEPS.read_text(encoding="utf-8"))["1"]
    spec = rec.get("target_spec") or {}
    want = (str(step1["frame"]), list(step1["region"]), step1.get("scale"))
    got = (str(spec.get("image", "")).replace("\\", "/"),
           list(spec.get("region") or []), spec.get("scale"))
    if got[0].endswith(want[0]) is False or got[1] != want[1] or got[2] != want[2]:
        sys.exit(f"REFUSE: geometry mismatch -- key run read {got}, step 1 is "
                 f"{want}. Grading a different crop would be meaningless.")

    txt = (ENG / KEY_RUN / "transcript.txt").read_text(encoding="utf-8",
                                                       errors="replace")
    # Structure: '**Line N** ...' headings; a transcribed line carries a
    # backticked string, a non-transcribed one carries prose ('unresolvable',
    # a stroke description). Only the backticked ones are gradeable.
    lines, cur = [], None
    for raw in txt.splitlines():
        # the heading is written both as '**Line 3**' and '**Line 4:**' -- the
        # colon sits INSIDE the asterisks on some lines, and a regex that missed
        # it silently dropped the two most fully transcribed lines of the key.
        m = re.match(r"\s*\*\*Line\s+(\d+)\s*:?\s*\*\*", raw)
        if m:
            cur = {"line": int(m.group(1)), "key": None, "raw": raw.strip()}
            lines.append(cur)
            b = re.search(r"`([^`]+)`", raw)
            if b:
                cur["key"] = b.group(1).strip()
            continue
        if cur is not None and cur["key"] is None:
            b = re.search(r"^\s*`([^`]+)`\s*$", raw)
            if b:
                cur["key"] = b.group(1).strip()
    return rec, lines


def tk_lines(stem):
    p = RESULTS / f"{stem}.txt"
    if not p.exists():
        return None
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines()
            if l.strip()]


def align(keys, reads):
    """ORDER-PRESERVING alignment by dynamic programming.

    A usable transcript has to deliver the page IN ORDER, so an alignment that
    lets key line 5 match a read line above key line 3's match would flatter the
    lane. But the first version of this was greedy-forward -- each key line took
    the best remaining read line -- and that STRANDS lines: one early key line
    could swallow a read line far down the page and leave later key lines with
    nothing, which is how key line 6 came back 'CER None'. Greedy is not the
    same as optimal under a monotonic constraint.

    So: maximise the total similarity (1 - CER, floored at 0) over all
    order-preserving pairings, with free skips on both sides. Gradeable key
    lines that end up unmatched are reported as UNALIGNED, not as a CER."""
    gi = [i for i, k in enumerate(keys) if k["key"]]
    n, m = len(gi), len(reads)
    sim = [[max(0.0, 1.0 - (cer(reads[j], keys[gi[i]]["key"]) or 1.0))
            for j in range(m)] for i in range(n)]
    # dp[i][j] = best total similarity using key lines >= i and read lines >= j
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = max(dp[i + 1][j],            # skip this key line
                           dp[i][j + 1],            # skip this read line
                           sim[i][j] + dp[i + 1][j + 1])
    pair, i, j = {}, 0, 0
    while i < n and j < m:
        if dp[i][j] == dp[i + 1][j]:
            i += 1
        elif dp[i][j] == dp[i][j + 1]:
            j += 1
        else:
            pair[gi[i]] = j
            i += 1; j += 1

    out = []
    for idx, k in enumerate(keys):
        if k["key"] is None:
            out.append({**k, "read": None, "cer": None, "aligned": False,
                        "why": "opus did not transcribe this line "
                               "(clipped/unresolvable) -- excluded"})
        elif idx in pair:
            j = pair[idx]
            out.append({**k, "read": reads[j], "cer": cer(reads[j], k["key"]),
                        "read_index": j, "aligned": True, "why": None})
        else:
            out.append({**k, "read": None, "cer": None, "aligned": False,
                        "why": "UNALIGNED -- no read line matched it in page "
                               "order; counted as a miss, not as a CER"})
    return out


def token_recall(read, key):
    """Fraction of the key line's tokens that the read line got, judged by the
    project's OWN comparator. Reported beside CER because a transcript can have
    a poor character rate and still deliver every NAME, which is what this
    project actually needs from a reader."""
    kt = [t for t in str(key).split() if t.strip()]
    rt = [t for t in str(read).split() if t.strip()]
    if not kt:
        return None, 0, 0
    hit = sum(1 for t in kt
              if any(RE._agrees(r, t, "word") for r in rt))
    return round(hit / len(kt), 3), hit, len(kt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true",
                    help="print the aligned text (contamination fence: step 1 "
                         "feeds C035)")
    a = ap.parse_args()

    rec, keys = load_key()
    gradeable = [k for k in keys if k["key"]]
    print("=== STEP-1 BAND, GRADED AGAINST THE CERTIFIED READER ON FILE "
          "(0 credits) ===")
    print(f"key run   : {KEY_RUN}  reader={rec['reader']}  status={rec['status']}"
          f"  controls_ok={rec.get('controls_ok')}")
    print(f"geometry  : {rec['target_spec']['image']} region "
          f"{rec['target_spec']['region']} scale {rec['target_spec']['scale']} "
          f"-- verified equal to certify step 1")
    print(f"key lines : {len(keys)} described, {len(gradeable)} TRANSCRIBED and "
          f"therefore gradeable; {len(keys) - len(gradeable)} excluded "
          f"(opus called them clipped or unresolvable)")

    rows = {}
    for model, stem in TK_READS.items():
        reads = tk_lines(stem)
        print(f"\n-- {MODELS[model]} (model {model}) --")
        if reads is None:
            print(f"   NO TRANSCRIPT ON DISK ({stem}.txt) -- this model produced "
                  f"zero TextLines on the band; nothing to grade.")
            rows[model] = {"lines": 0, "rows": []}
            continue
        al = align(keys, reads)
        print(f"   {len(reads)} TextLine(s) returned")
        cers, recs = [], []
        unaligned = 0
        for r in al:
            if r["key"] is None:
                print(f"   line {r['line']}: -- {r['why']}")
                continue
            tr, hit, tot = token_recall(r["read"] or "", r["key"])
            recs.append((hit, tot))           # every GRADEABLE line counts here
            r["token_recall"] = tr; r["token_hits"] = hit; r["token_total"] = tot
            if not r["aligned"]:
                unaligned += 1
                print(f"   line {r['line']}: {r['why']}  (token-recall {hit}/{tot})")
                continue
            cers.append(r["cer"])             # only ALIGNED lines have a CER
            shown = (f"key {r['key']!r} -> read {r['read']!r}" if a.show
                     else "(text withheld -- run with --show)")
            print(f"   line {r['line']}: CER {r['cer']}  token-recall "
                  f"{hit}/{tot}  {shown}")
        if recs:
            mh = sum(h for h, _ in recs); mt = sum(t for _, t in recs)
            cs = (f"mean CER {round(sum(cers)/len(cers), 3)} over {len(cers)} "
                  f"aligned line(s)" if cers else "no aligned line, so no CER")
            print(f"   AGGREGATE: {cs}; {unaligned} unaligned; "
                  f"token-recall over ALL {len(recs)} gradeable line(s) "
                  f"{mh}/{mt} = {round(mh/max(mt,1), 3)}")
        rows[model] = {"lines": len(reads), "rows": al}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "step1_vs_opus.json").write_text(json.dumps(
        {"key_run": KEY_RUN, "key_reader": rec["reader"],
         "key_status": rec["status"], "geometry": rec["target_spec"],
         "note": "cowork-opus is a certifying reader, not ground truth. A high "
                 "score is corroboration against the reader the record already "
                 "trusts on this band -- never proof.",
         "models": {str(k): v for k, v in rows.items()}},
        indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\nwritten: {OUT / 'step1_vs_opus.json'}")
    print("credits spent: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
