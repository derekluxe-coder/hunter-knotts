# Transkribus re-audition IN PAGE CONTEXT — 17 Sep 2026

EVIDENCE ONLY. Nothing registered, no policy edit, `record/` untouched. Routing
anthropic-direct, night_owner QUIET at start. **14 Transkribus credits** against
Derek's cap of 15; every one through `tools/tk_broker.py`.

Harness `scratch/tk_bands/run_bands.py` · data `out/scored.json`,
`out/step1_vs_opus.json`, `manifest.json`, raw reads `scratch/tk_results/tkband-*`.

This runs option 2 of `AUDITION_17SEP.md`'s own VERDICT: *"Re-cut
Transkribus-readable controls in page context … the only way this lane can be
measured on the controls gate."*

---

## THE HEADLINE, IN TWO PARTS

**1. The protocol failure is fixed. The lane is now answerable.**

    17 Sep, cards:  9/12 (Titan) and 10/12 (Kurrent) returned ZERO TextLines
    17 Sep, bands:  0/7  (Titan) and 0/7  (Kurrent) returned zero
                    69 TextLines per model across 7 bands

Putting each control word back on its page made every single input readable.
That question is settled and it was worth the credits.

**2. On the only non-circular evidence there is, the lane still fails.**

    INK-ONLY POOL (n=2) — the only pool whose expects were not stamped from a
    Transkribus reading:

                       page scale        step scale 3
    Text Titan II      0/2 agree         1/2 agree, 0/2 EXACT
    German Kurrent     0/2 agree         0/2 agree, 0/2 EXACT

**Zero exact reads, at either geometry, by either model.** The single agreement
is Titan reading `Domino` for the expect `Dominico` — and see the caveat below,
because that expect is itself contested on this record.

---

## WHAT EACH BAND ACTUALLY RETURNED

| band | frame | scale | lines | expects carried | Titan | Kurrent |
|---|---|---|---|---|---|---|
| BND1 | 03168_03_0009R | 1 | 9 | Nicolaus·Hofmann·Barbara·Kaspar | 3/4 | 3/4 |
| BND1x3 | same crop | 3 | 12 | same four | **4/4** | 2/4 |
| BND2 | 216_folio97_1777 | 1 | 15 | Ibidem | 0/1 | 0/1 |
| BND3 | 03160_08_0027 | 1 | 7 | **Dominico** (ink-only) | 0/1 | 0/1 |
| BND3x3 | same crop | 3 | 12 | **Dominico** | 1/1* | 0/1 |
| BND4 | 225_folio43_1779 | 1 | 6 | **Mechenried** (ink-only) | 0/1 | 0/1 |
| BND4x3 | same crop | 3 | 8 | **Mechenried** | 0/1 | 0/1 |

\* not exact — `Domino` for `Dominico`.

Scored by `reading_engine._agrees` itself, against the expects already standing
in `certify_steps.json`. No expect was invented, changed or re-aimed here.

## TITAN'S 4/4 IS CIRCULARITY, MEASURED — NOT ACCURACY

All four BND1 expects were stamped by `make_control` from a Text Titan II
reading (`model_id=579509` in the source PAGE XML's `<Creator>`). At the step's
own scale Titan reproduced **all four exactly, CER 0.000 on every one**.

That is what a model scoring against its own earlier answer looks like. It is the
cleanest demonstration of the circularity `AUDITION_17SEP.md` warned about, and
it must never be quoted as a reading score. German Kurrent, asked to reproduce a
rival's output on the identical band, got 2/4 — the same handicap, from the
other side.

## THE SCALE QUESTION, NARROWED

17 Sep reported "no clean monotonic scale law". With cards removed and only real
page bands compared, a pattern does appear — but it is **material, not scale
alone**:

- **BND1, a ruled family-book table** (~94 px native lines): readable at page
  scale (3/4 both models) and better at ×3 (Titan 4/4).
- **BND2/3/4, dense interleaved Latin prose** (~85–97 px native lines): junk at
  page scale for both models — Titan hallucinated English (`fidem the est
  w.d.k. …`), the failure mode the Qwen lane also showed.
- ×3 rescued the prose bands' **layout** (7→12 and 6→8 lines) and produced
  recognisable Latin formula (`… in Domino rite …`), but did not produce a
  correct reading of either ink-only control.

So: scale governs whether the layout stage finds lines; it does not confer
accuracy on this hand.

## THE STEP-1 BAND, GRADED AGAINST THE READER ON FILE — 0 CREDITS

`AUDITION_17SEP.md` had to report the step-1 band "Unscored — the band is the
target and has no `expect`". That was true of the control comparator, not of the
record's own certified reading. `grade_vs_opus.py` grades the two band reads
already paid for on 17 Sep against `r0484_20260914_194609` (cowork-opus, **status
OK**, controls passed, on byte-identical geometry — verified, not assumed).

    gradeable key lines: 4 of 7 (opus called the other 3 clipped/unresolvable —
    excluded from the denominator, never scored as a Transkribus failure)

    Text Titan II    mean CER 0.731    token-recall  9/21 = 0.429
    German Kurrent   mean CER 0.749    token-recall  9/21 = 0.429

**Roughly three characters in four are wrong**, on the one band both models
handled, against the reader this record already trusts. This is the single
strongest number in the whole exercise and it cost nothing.

## THE INK-ONLY POOL IS WEAKER THAN n=2

`Dominico` — one of the two — is **contested on this record already**. Rule
22.15(j) records that the orchestrator assigned it, that blind cowork-opus read
`Domini` after counting seven baseline minims, and that a hole sweep across five
thresholds *supported the reader, not the expect*. The expect was deliberately
not changed, because changing an expect after seeing an answer is shopping.

This run adds to that file rather than settling it:

- I checked the ink at 5× before staging and read a clear `-ico` tail with a
  dotted i. **That is the same kind of eye 22.15(j) says was overconfident on
  this exact word**, so it is recorded as an observation, not a finding.
- Titan read `Domino`; Kurrent read `Domuinco`.

**Correction to the record's own narrative, measured:** 22.15(j) says the
`Domini` control "passed only on the matcher's 4-character prefix rule". It did
not. `_norm('Domini')` and `_norm('Dominico')` differ in length by 2 with **zero**
mismatched characters in the zipped prefix, so `_agrees`' two-letter tolerance
branch passes it independently. The claim overstates the comparator's fault.

So the non-circular pool is n=2 nominally and **n=1 in substance** (`Mechenried`,
which both models missed at both geometries, reading `Meck`/`Nach`).

## TWO DEFECTS FOUND IN THE CERTIFY STEPS THEMSELVES (0 credits, unrelated to the seat)

Both found while checking 22.14(8) by arithmetic rather than assertion, then
confirmed by rendering the band and looking at it.

1. **Step 3's target region is mostly off-page.** `[1200,400,1800,1200]` on a
   1737 px-wide frame overruns the right edge by **1263 px**. What renders is a
   537×1200 strip that is largely page margin and scanner void, holding fragments
   of three names and no whole line. The step cannot ask its questions of that
   band.
2. **Step 4's controls are all inside its own target band.** `[300,300,2400,2000]`
   on a 1772×2962 frame renders as x300–1772, y300–2300 — effectively the whole
   page — and **all six** step-4 control cards sit inside it. That is a straight
   22.14(8) violation: a reader handed the step-4 band can see every control word
   in the material it is being asked to read. Step 4 was excluded from this
   re-audition for that reason.

Neither is a Transkribus finding. Both block their steps until re-aimed.

## A BUG IN THIS HARNESS, FOUND AND FIXED MID-RUN

The first anchoring rule scored vertical overlap as a fraction of the **control
box** height. The control boxes carry deliberate headroom, so the box is not the
ink: on BND1x3 `Nicolaus` the box is 555 px against a 233 px detected line, and a
**perfect, exact read scored 0.42 and was thrown out as UNANCHORED**. The same
headroom made `Barbara`'s box straddle the line above, and raw overlap anchored
it to `Nicolaus Klöffe`. Normalising by the smaller of the two heights — the
containment test — fixed both. Titan's BND1x3 went 2/4 → 4/4 after the fix.

Recorded because it ran in the lane's favour: the first numbers **understated**
Transkribus, and a fix that helps the thing you are auditioning is the one you
have to be most careful to actually make.

## SCOPE, LIMITS, AND WHAT IS NOT DONE

- **The determinism re-run was not performed.** The pre-registered rule is in the
  harness (`pick2` — run 2 goes to the two bands with the most TextLines in run 1,
  selection on line production, never on agreement). Its 4 credits were
  **re-allocated after run 1** to test the ink-only pool at scale 3, because run 1
  had scored that pool 0/2 at page scale and a fair reader could object the lane
  was failed at a geometry it dislikes. That spend could only overturn the
  conclusion, never confirm it. **This is an adaptive re-allocation, declared, not
  part of the pre-registration** — and determinism is outstanding, not dropped.
  17 Sep measured 4/4 byte-identical re-submissions and withdrew the lane-contrast
  claim; nothing here changes that.
- Accuracy evidence is still n=2 ink-only (n=1 in substance) and n=5
  transcript-derived. Nothing here generalises.
- Every transcript was confirmed to come from the requested model via `model_id`
  in the server's own PAGE XML; staged pixels verified by sha1 at scoring time;
  **0 model substitutions, 0 stale rows, 0 uncollected jobs, 0 double-pays.**
- Bands are cropped at scale 1 with no resampling and saved JPEG quality 100 /
  subsampling 0 — the least lossy encoding the upload path (which forces
  `image/jpeg`) permits. Not called lossless.
- Step 5 could not be tested at all: its frame `03161_03_0018.jpg` is **not on
  disk**.
- Contamination: the orchestrator has seen these bands. All seven sit outside
  their steps' target bands (computed in `stage()`, and staging refuses a band
  that overlaps), so none of this text answers an open question.

## CREDITS

    14 of Derek's 15 (1 unspent, held as reserve)
     5  run 1, Text Titan II    (BND1, BND2, BND3, BND4, BND1x3)
     5  run 1, German Kurrent   (same five)
     2  adaptive addendum, Titan    (BND3x3, BND4x3)
     2  adaptive addendum, Kurrent  (BND3x3, BND4x3)
    broker rolling-24h counter 55/60. Zero double-pays, zero uncollected.

---

# VERDICT

**FAIL — and this time on the model, not the protocol.**

17 Sep could not put the question. This run could, and did: every band produced
lines, the comparator and the expects were unchanged, and the lane was given a
second geometry chosen specifically to give it its best chance.

- **0/2 exact** on the ink-only pool, both models, both geometries.
- **CER 0.73–0.75** against the certifying reader on the one target band.
- The only 4/4 in the run is Text Titan II reproducing **its own earlier output**.

That does not meet a certifying-second-family bar, and unlike 17 Sep the result
is now attributable to reading rather than to the cut.

**What it does NOT say:** this is not a finding that Transkribus is a bad HTR
engine. It is a finding about *this hand*, on *this record's* controls, at n=2.
Its layout analysis is genuinely useful, and measured rather than assumed: the
two models returned **identical line counts on 7 of 7 bands** (69 lines each),
with **identical polygons on 3 of 7** and **exactly one differing line** on each
of the other 4. Layout is a shared, near-deterministic stage — the text is where
the families diverge. That is a real asset for band-aiming and for re-aiming the
two misaimed steps above, and it is the part of this lane worth keeping.
