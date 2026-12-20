# Transkribus second-family audition — 17 Sep 2026

EVIDENCE ONLY. Nothing registered. No policy edit. `record/` untouched (verified
by `git status --porcelain record/` — empty). Routing anthropic-direct,
night_owner QUIET at start.

Data: `out/scored.json` (36 scored rows), `out/verification.json` (adversarial
review of these conclusions), `manifest.json` (14 staged items + sha1),
`scratch/tk_jobs.jsonl` (every credit), `scratch/tk_results/tkaud*` (raw reads).

---

## THE HEADLINE, STATED THE WAY THE EVIDENCE SUPPORTS IT

**Both models returned 0/12 engine-agree and 0/12 exact on the control cards.
That is NOT a reading score, and quoting it as one would be false.**

Only **3 of 12** cards (Text Titan II) and **2 of 12** (German Kurrent) produced
*any text at all*. The other nine/ten returned **zero TextLines** — no transcript
file, no PAGE XML, no model attribution. Those cards were never handed to the HTR
model, so they cannot be scored as misreadings.

    measured reading result:  Text Titan II   0 correct of 3 scoreable reads
                              German Kurrent  0 correct of 2 scoreable reads

**The ink-only pool — the only non-circular pool, n=2 — produced ZERO CHARACTERS**
across both models and both runs (4/4 zero-line). It carries *no reading evidence
whatsoever*. Every number that could speak to accuracy is n≤3.

## WHAT THE AUDITION ACTUALLY MEASURED

Transkribus **layout analysis** on isolated, already-3×-prescaled single-word
crops — an input format it does not handle. Not either model's ability to read
this hand. Five presentations were tested to pin this down:

| presentation | result |
|---|---|
| cards as cut (12, both models) | 9/12 and 10/12 **zero TextLines** |
| card + white page margin | junk (`1/ha/74`) |
| 6 cards stacked, **card scale** (both models) | junk (`2/the/de/o/S`; `./1`) |
| 6 cards stacked, **native scale** | **recognizable**: `Johannes`, `caretha`≈Margaretha, `ránnec`≈Bränner |
| a card that worked at ×1, resubmitted at ×2 | still produced 4 lines, still junk |
| **real multi-line page band, step-1's own scale 4** | **coherent partial Latin, both models** |

Detected TextLine heights (median, from PAGE XML): band@4 245px (good read),
band@2 89px (junk), native sheet 54px (partial), stacked-at-card-scale 74px
(junk), cards 90–113px (junk). **There is no clean monotonic scale law here.**
The layout stage slices a single word into 4–7 horizontal strips. The card
failure is *reproducible and real* but **not fully explained** — do not report a
tidy cause.

The ×2 upscale forced by tk_broker's 400px dimension proof is **confounded** with
the outcome (0/10 line-producing at ×2 vs 9/22 at ×1, p≈0.018), but is not the
sole cause: a card that produced lines at ×1 still produced lines at ×2.

## THE STEP-1 BAND — the one input both models handled

At the certify step's own geometry (region/pad 0/scale 4), both produced 11 lines
with **byte-identical baseline coordinates** (layout analysis is a shared,
deterministic stage; 2 of 11 line *polygons* differ):

    Text Titan II   ... 'ptifante est', 'Anna', 'in 6 febr nata', 'Kaspari', 'juger fidea legitime'
    German Kurrent  ... 'selifante i', 'in 6 feb nata et', 'Kaspori', 'puesa fitia legitia'

**Unscored — the band is the target and has no `expect`, so `_agrees` cannot
score it.** At scale 2 the same band collapsed to junk for both.

## DETERMINISM — retracted as a contrast

All four re-submissions returned **byte-identical** text. But:

1. The **pre-registered** pair (the two ink-only cards) is **VACUOUS** — zero
   lines in both runs, nothing to be determinate about.
2. The two measurable cards were **selected after run 1**, outcome-conditioned.
3. **On those same two cards the 16 Sep open-weights lane was ALSO byte-identical**
   (`Johannes`/`Johannes`, `Grüner`/`Grüner` — verified in
   `scratch/prep_de/ow_calibration_*.json`). The 5 cards where that lane flipped
   are cards Transkribus returned **zero lines** on.

**So no determinism contrast between the lanes is established. The claim that
Transkribus is the stabler lane is withdrawn — it was never tested where
instability was possible.**

## CIRCULARITY (measured, not assumed)

10 of 12 expects were stamped by `make_control` from a Transkribus reading. The
`<Creator>` line of every source PAGE XML reads `model_id=579509` — **Text Titan
II, the model under audition**. Those 10 cards are **circular for Titan** and
**adverse for Kurrent**. Only the n=2 ink-only pool is neutral, and it produced
nothing.

## A REAL TOOL DEFECT, FOUND / FIXED / VERIFIED / WRITTEN DOWN

`tk_broker.collect_doc` treated any TextLine-free XML as `terminal-empty (blank
page)` and marked the journal row collected — **even on a job that had not
finished**. On this run it silently closed **13 paid jobs ~30 s after submit**;
their text would have been permanently uncollectable. Cause: Transkribus leaves
`status` at `IN_PROGRESS` even when finished, so status is useless; `nrOfLines`
is the field that moves. Fixed to use `nrOfLines` plus a terminal age
(`TK_TERMINAL_MIN`, default 12 min), preferring the transcript whose `toolName`
names the model. **Verified by triggering the failure**: the damaged rows were
re-opened, the fixed collector held them open and then recovered real
transcripts, including the step-1 band.

## SCOPE AND LIMITS

- `certify_steps.json` lists **18** controls; only **12** have images on disk.
  Those 12 are the same set `ow_calibrate` used. Six are untested.
- Accuracy evidence is n=3 (Titan) and n=2 (Kurrent). Nothing here generalises.
- Every existing transcript was confirmed to come from the requested model via
  `model_id` in the server's own PAGE XML (14/14; 0 substitutions). Staged pixels
  verified unchanged by sha1 at scoring time.
- Seating this lane would need a `READERS` entry plus a courier adapter posting
  each blind-folder jpg as its own document — the pattern the engine already has
  for `zcode-glm`. **Structure is not the disqualifier; the absence of evidence is.**

## VERDICT

**FAIL — but on the protocol, not on the model.** This audition does not support
seating Transkribus as a certifying second family, and it **does not refute it
either**. The control-card protocol as currently cut cannot put the question to
this lane at all: it returns nothing on the cards the seat is gated on.

Options (described only; no policy change made):
1. Leave it exactly where 22.4 puts it — a **lead generator**, never a certifier.
2. Re-cut Transkribus-readable controls **in page context** (a band containing
   the control word plus its neighbouring lines) and re-audition. That is the
   only way this lane can be measured on the controls gate.
3. Audition it on **band/page material**, which is what it is built for — but
   note a band control cannot be blind in the engine's current sense.

## CREDITS

**41** Transkribus page credits, all through `tools/tk_broker.py` (ink profile,
dimension proof, duplicate refusal and 24 h cap in force on every one). Broker
rolling-24h counter 41/60. Zero double-pays; zero uncollected jobs.

    24  run 1: 12 cards × 2 models
     4  step-1 band (scale 4 + scale-2 diagnostic) × 2 models
     8  determinism run 2: 4 cards × 2 models
     3  diagnostic probes (padded card, native sheet, single card)
     2  EXP-A stacked-at-card-scale × 2 models
    ---
    41
