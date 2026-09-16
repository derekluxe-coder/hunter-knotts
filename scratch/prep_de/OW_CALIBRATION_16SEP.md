# OPEN-WEIGHTS LANE — CONVEYOR-GRADE CALIBRATION (order part 5)

model: Qwen/Qwen3-VL-235B-A22B-Instruct via DeepInfra
run: 2026-09-16, `python tools/ow_calibrate.py`
scored by: `reading_engine._agrees` — **the project's own comparator**, not a
re-implementation of it. Expects come from `scratch/prep_de/certify_steps.json`,
i.e. the same cards and the same expects that decide OK/VOID for a Claude reader.
set: 12 control cards, the 12 that exist on disk out of the 18 listed for steps 1–5.
target bands: **NONE READ.** Control cards only, per the order.
spend: $0.00109. Dispatch errors: 0. Every call journalled to `scratch/ow_jobs.jsonl`
with the answering model id and the API's own `estimated_cost`.

## THE VERDICT

**The calibration does NOT clear this lane for a reading seat. The policy.json
reader edit must not land.** Derek's standing instruction stands unchanged: if
fable hits credit limits, report and stop — do not substitute.

## The numbers, and why the headline one is misleading

| pool | n | engine-agree | exact |
|---|---|---|---|
| ink-only cards (the 22.15(a) standard) | 2 | 2/2 | **0/2** |
| transcript-derived cards (suspect as a class) | 10 | 5/10 | 4/10 |
| ALL | 12 | 7/12 | **4/12** |

The tryout claimed 7/12 exact and 8/12 engine-agree on this same B set. **Those
numbers do not reproduce** under the project's own comparator against the
project's own recorded expects. The tryout scored itself with a local mirror of
`_agrees`; this is what the instrument that actually guards the seat says. That
gap is the entire reason part 5 exists — "the tryout is evidence, not the trust
gate."

**Three of the seven agreements are comparator artifacts, not readings.**
`_agrees` passes on a 4-character prefix match or on ≤2 differing letters:

| read | expect | passed via |
|---|---|---|
| `Domicco` | `Dominico` | 4-char prefix rule |
| `Mechanised` | `Mechenried` | 4-char prefix rule |
| `Griling` | `Gehlingen` | 2-letter tolerance |

`Mechanised` is the worst result in the set and it scored as a PASS: the model
forced a familiar **English** word onto Kurrent ink — exactly what the blind
prompt forbids ("do not guess and do not force a familiar name onto ambiguous
strokes"). Both ink-only cards — the only two whose expects were named from ink
with the transcript closed — agreed **solely** on the prefix rule and neither
was exact.

## The failures are the dangerous kind

Not "unresolvable". Confident, fluent, wrong names:

| card | expect | read |
|---|---|---|
| step 3 | `Barbara` | `Nicolaus` |
| step 4 | `Margaretha` | `Johannes` |
| step 4 | `Bäuslein` | `Frau[?]` |
| step 4 | `Bränner` | **`Grüner`** |
| step 1 | `Ibidem` | `Shi[?]en` |

The fourth row is the finding that settles this. `Bränner` vs `Grüner` is
**C035's exact disputed cell** — the capital where cowork-opus reads B and
cowork-fable reads G, the letter the chart turns on. A cheap reader that will
emit `Grüner` confidently, on a control card, is precisely the thing that must
never be allowed near that question. Derek's fenced-yard rule is vindicated by
measurement rather than by argument.

## What this does and does not license

- **DRAFTING: yes.** 4/12 exact on hard German Kurrent word cards is poor, but a
  draft is not a vote and costs ~$0.0001. Nothing here argues against drafting.
- **A SECOND-VOTE SEAT, even on easy material: NOT ESTABLISHED.** This set is
  hard German Kurrent, so it does not measure American print or censuses at all.
  A seat on easy material would need its own calibration on that material, with
  cards built to the ink-only standard. It has not been run.
- **HARD GERMAN KURRENT CERTIFICATION: refused permanently**, by Derek's order
  and now by measurement too. Enforced in `tools/ow_reader.py`
  (`fenced_yard_check`), which refuses a Kurrent second-vote seat *even if
  policy.json later grants the lane one*.

## A second finding, about the gate rather than the model

`_agrees` passed `Mechanised` for `Mechenried` and `Griling` for `Gehlingen`.
That tolerance is aimed at a careful reader's near-miss on a hard hand; against
a model that produces fluent wrong words it is far too generous, and it will
inflate any future calibration the same way. This is the same component
22.15(j) flagged from the other direction ("the control passed only on the
matcher's 4-character prefix rule"). Leniency and severity in that one
comparator remain mis-aimed together, and it is still Derek's call.

## THE RUN WAS REPEATED, AND THAT IS THE STRONGEST FINDING HERE

The first writeup listed "one run, temperature 0, not repeated" as a limit, so
the same 12 cards were run again (`ow_calibration_20260916_182351.json`).

**5 of the 12 cards returned DIFFERENT TEXT on identical pixels at temperature 0,
and one of them FLIPPED its pass/fail verdict.**

| card | expect | run 1 | run 2 | |
|---|---|---|---|---|
| step 2 | `Mechenried` | `Mechanised` (AGREE) | `Mehanried` (DISAGREE) | **verdict flipped** |
| step 1 | `Dominico` | `Domicco` | `Domico` | differs |
| step 1 | `Ibidem` | `Shi[?]en` | `Shi?en` | differs |
| step 4 | `Bäuslein` | `Frau[?]` | `J?au??` | differs |
| step 5 | `Gehlingen` | `Griling` | `Gailing` | differs |

Totals: run 1 = 4/12 exact, 7/12 agree. Run 2 = 4/12 exact, **6/12** agree.
Ink-only pool: 2/2 agree → **1/2 agree**.

Three consequences, and they matter more than the headline number:

1. **A single calibration figure is not a property of this lane.** It is one
   draw. Any number quoted from one run — including the tryout's — is a sample
   with unstated variance.
2. **A re-read is not a re-read.** Rule 26(c) and the engine's one-vote rule rest
   on a reader being stable given identical input: that is what makes "a re-ask
   requires NEW EVIDENCE" meaningful rather than a licence to roll until you
   like the answer. This lane is not stable, so re-running it *is* shopping for
   agreement even when nobody intends it to be. That alone disqualifies it from
   a certification seat independently of its accuracy.
3. **The instability is concentrated exactly where the difficulty is.** All four
   cards it read exactly (`Kaspar`, `Alter`, `Mohr`, `Lorenz`) were
   byte-identical across both runs. Every card that differed was one it could
   not read. So the lane is stable where it is right and unstable where it is
   wrong — the worst possible profile for a certifier, and a perfectly
   acceptable one for a drafter.

And the one that settles C035: **`Bränner` → `Grüner` in BOTH runs.** Stable,
confident, and wrong on the exact capital the chart turns on.

## Honest limits

- n=12 overall and n=2 on the only cards whose expects meet the ink-only
  standard. The ink-only figure is a smoke test, not a calibration.
- 10 of 12 expects were stamped in by `make_control` from a Transkribus
  reading — a LEAD (22.4), not a reading. Scoring a model against those measures
  agreement with another machine's guess about the same ink.
- Two runs now, not one — enough to establish that variance EXISTS, nowhere near
  enough to quantify it.
- This set is hard German Kurrent only. It says nothing about American print.
