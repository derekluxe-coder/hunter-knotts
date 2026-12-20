# DECK_17SEP — the English flashcard deck, and what it still owes

*Built 17 Sep 2026 by `scratch/flashcards/build_deck.py`. Evidence only: nothing
under `record/` was written, no slot was closed, no policy was changed, no
Transkribus credit and no money was spent. Every number below was produced by
running the scripts in this folder; none is an estimate.*

---

## 1. What this is

57 magnified crops of single words and figures from **English** genealogical
documents, each with an **expect** whose provenance is stated on the card, cut
fresh at one uniform magnification, for auditioning cheap model lanes.

```
scratch/flashcards/
  build_deck.py          the builder (deterministic, re-runnable, 0 cost)
  score_deck.py          the scorer (takes any lane's reads from a JSON file)
  deck.json              the manifest — one record per card
  cards/<card_id>.jpg    ANSWER-FREE. This is what a model under test may see.
  eye/<card_id>.jpg      KEY-BEARING contact strip. Auditor only. Never show
                         this folder to a model under test.
  _sheets/sheet1..6.jpg  the six contact sheets used for the eyes-on pass
```

Card ids are opaque hashes of `(source, region, expect)` on purpose. The
reading engine learned on 13 Sep that a descriptive folder name is injected
context that leaks the answer; a file called `Sheriff.jpg` is the same defect.

## 2. Why it had to be mined rather than cut

* Every control card in `scratch/mcp_crops` is 18th-century German/Latin
  Kurrent.
* `tools/make_control.py` cannot cut an English card at all — it requires
  `scratch/tk_results/<stem>.page.xml`, and no English image in this repo has
  PAGE XML.

The stock already existed inside the reading engine's own blind folders.
`scratch/vision_test/engine/runs.json` records, per run, `control_specs[]` —
source image, **native** region, scale, padded-flag — and the sibling
`<run_id>_key.json` holds the expects.

### The join, and the proof it is right

`reading_engine.build_blind_folder` does:

```python
order = [f"c{i+1}" for i in range(len(controls))]
random.shuffle(order)                     # position randomised on purpose
for ctrl, fname in zip(controls, order):
    entries[fname] = {"role": "control", "expect": ctrl["expect"], ...}
```

so `entries` is populated in `controls` order — the same order as
`control_specs[]` — while the slot **name** (`c1`/`c2`/`c3`) is shuffled.
**Sorting by slot name mis-pairs the expects.** The join must be positional
against the control-role entries in key.json insertion order.

That is not taken on faith. For every card the builder re-cuts the crop from
the source at the recorded region and the recorded scale with the engine's own
encoder settings (PIL JPEG quality=95) and compares the bytes to the archived
`<run_id>/<slot>.jpg` the reader actually saw.

> **384 of 384 archived crops reproduced BYTE-IDENTICALLY. 0 mismatches.**

That single check proves three things at once: the positional join is correct,
the source image on disk is bit-for-bit the one the card was cut from, and no
card was silently cut from a different file.

## 3. The verified-key bar (exact wording, also in `deck.json`)

A card ships only if **all four** hold:

1. **English.** `scratch/matricula/**` and `scratch/mcp_crops/**` (the
   German/Latin Kurrent stock) are excluded by path, and any source not on the
   explicit `ENGLISH_SOURCES` allowlist in `build_deck.py` is **dropped and
   named**, never guessed into the deck. (0 sources fell into that bucket.)
2. **Two families.** Read by **both** `cowork-opus` **and** `cowork-fable`,
   each blind in a temp folder with neutral file names.
3. **Exact on every read.** *Every* read by those two families, across *every*
   run the card appears in, equals the expect under `reading_engine._norm`.
   **No majority, no tolerance, no exceptions.** The engine's own `_agrees` is
   deliberately **not** used to set the bar, because it passes on a 4-character
   prefix and on a ≤2-letter edit distance — the leniency 22.15(j) caught
   letting an imprecise expect through.
4. **Provenance.** At least one archived blind-folder crop reproduced
   byte-identically from the source on disk.

## 4. The counts (all measured, from `python scratch/flashcards/build_deck.py`)

| | |
|---|---|
| runs in `runs.json` | 484 |
| runs that carry `control_specs[]` and joined cleanly | 176 |
| English control crops seen | 493 |
| excluded as German/Latin Kurrent (`scratch/mcp_crops`) | 22 |
| dropped because the source was unclassified | 0 |
| **distinct cards after dedup** by (source, region, expect) | **79** |
| passed the verified-key bar | 57 |
| failed provenance | 0 |
| **SHIPPED** | **57** |
| dropped, total | 22 |
| — not EXACT on every family read | 14 |
| — not read by both families | 8 |

Other measured facts about the 57:

* 384 family reads aggregated onto them; 45 distinct expects; 22 source images.
* **All 57** source images are byte-identical to a file under
  `deploy/main/media/` — the manifest records both paths. (Two cards' recorded
  source path is `snap/main/media/...`; the rest are `scratch/` working copies
  that turn out to be bit-identical to registered media, e.g.
  `scratch/rt21/elmer_dc1937.jpg` ==
  `deploy/main/media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_Alexandria_Madison.jpg`.)
* Uniform scale **x4** (the engine had cut these same regions at 2, 3, 4, 6 and
  8 across sessions). JPEG **quality 100, subsampling 0**, LANCZOS. Old
  `c1/c2/c3.jpg` files were **not** reused as cards.
* Smallest card 240x180 px; widest 2240 px (`fcb406bc55bf`); largest by area
  1728x508 (`fc504273c030`).

### The 8 dropped for one family only
All eight are `scratch/n3/ctl*.jpg` pre-cut word crops read once by
`claude-opus` and never by a second family: `Milligan` x2, `Priscilla` x2,
`Morrill` x2, `Michael` x2. One of them is also an upstream data smell —
`ctl357_mosier_x2.jpg` carries the expect `Michael`, a filename/expect
mismatch. They were dropped on the two-family rule before that mattered.

### The 14 dropped for a non-exact family read — and three that expose the matcher
Most are honest refusals (`unresolvable`, `unresolved`) or real disagreements
(`57` read as `67`; `Farmer` read as `Tennessee`). **Three would have PASSED
under `reading_engine._agrees` and were dropped only because this deck's bar is
exact:**

| expect | a family read | why `_agrees` passes it |
|---|---|---|
| `Witnesses` | `Witness` | 4-character prefix |
| `Clerk` | `Clerks` | 4-character prefix |
| `Head` | `f???t` | normalises to `ft`; length differs by 2 and only 2 characters mismatch — under the ≤2-letter edit tolerance |

`Head` ← `f???t` is the whole argument for the exact bar in one line. A reader
that wrote down three unreadable characters was graded as agreeing.

---

## 5. WHAT IS MISSING — read this before quoting any number off this deck

**(a) NONE of these keys carries the counted stroke justification rule 22.15(j)
demands.** The first version of this section excused that by saying the cards
"predate the rule". **That excuse is false and is withdrawn.** An adversarial
check established the dates: 22.15(j) was committed 2026-09-14 20:21 (849ad18),
and all 57 card JPEGs in this deck were cut 2026-09-17 06:38–06:42 with
`recut_fresh=True` on 57/57 — about 58 hours *after* the rule. The REGIONS and
the expects come from 3–14 Sep engine runs, but the cards are new and the
justification was simply not written. 22.15(j) is explicit:

> "AN EXPECT NEEDS A COUNTED JUSTIFICATION WRITTEN INTO THE MANIFEST AT CUT
> TIME - minim count, ascenders, closed letters - or it is the same defect
> wearing the orchestrator's handwriting."

Two-family blind reproduction is **strong corroboration and it is not that
artifact.** It says two independent model families, seeing only the ink,
wrote the same string. It does not say anyone counted the minims. The case
that produced the rule is exactly the case this cannot catch: an orchestrator
assigned `Dominico` by gestalt, a blind reader counted seven baseline minims
and wrote `Domini`, and the reader was right. Had both families happened to
share the orchestrator's gestalt, this bar would have passed the wrong key.
`key_provenance` on every card record says this in plain words.

**(b) These are PADDED BANDS, not isolated words.**
`reading_engine.fetch_crop`'s default pad is `max(14, 35% of the short side)`,
which on a close-ruled probate page swallows the line above and the line below
— the same defect class 22.20 recorded for `--pad`. Most cards contain at
least one other legible word and the expect names only one of them. **A model
under test must be told which word to read, or a wrong answer may be a wrong
choice rather than a wrong reading.** The `text_line_bands` screen counts 24 of
57 cards with more than one ink band, and see (e) for why that number is a
floor, not a count.

**(c) 10 cards contain a printed form caption naming the field.** On the 1950
census cards the printed `STATE` sits directly above the handwritten
`Indiana`, `COUNTY` above `Madison`, `INCORPORATED PLACE OR TOWN` above
`Alexandria`, `E.D. NUMBER` above `48-77`. Anything that can read print is
handed the answer's class for free, so a correct read on those cards is weak
evidence about a model's handwriting ability. They are flagged per card
(`printed_form_label_in_crop`) and scored as their own pool.

**(d) 2 cards are not handwriting at all.** `fc0a4ee748f7` (`marriage`) and
`fcb7975ca2aa` (`authorized`) are engraved copperplate body text from the 1871
marriage form. They measure OCR of printed type. Keep them in a separate pool
or drop them.

**(e) The edge-ink metric is KNOWN UNRELIABLE ON ITS OWN, and it is recorded as
a screen, never as the verdict.** On 17 Sep (NEXT_SESSION.md 22.22(5)) a
candidate measured the **cleanest of four** — right edge 0.2%, top 3.8% — and
the picture showed a mutilated fragment with its ascenders and baseline sliced
off, because the 6px sample bands had landed in the gaps between strokes. That
was the fourth time a freshly written image metric disagreed with a picture and
the picture won (22.15(j), 22.20(5), 22.22(5)). Two further caveats specific to
this deck: the threshold is each card's **own median grey minus 60** (a global
threshold reads parchment texture as ink), and a 6px band on a x4 card is only
**1.5 native pixels** deep, which makes it thinner evidence still.

**(f) The `text_line_bands` metric I added today was MEASURED AND FOUND
UNRELIABLE. It is shipped anyway, labelled, because suppressing it would hide
the failure.** It reports 1 band for `fce8b21a0dff`, `fc95b56c414d` and
`fce58ca6ade1`; the pictures show two to four lines in each — ruled lines and
touching descenders merge everything into one run. Treat `bands > 1` as real
evidence of a neighbour and `bands == 1` as proving nothing. That is the fifth
instance of this project's recurring pattern.

**(g) The eyes-on review is one pass by one orchestrator, and it is
incomplete.** All 57 cards were viewed at contact-sheet resolution; **14** were
then viewed at full eye-strip resolution. Verdicts on those 14: **7 CLEAN, 3
MINOR, 1 NOT CLEAN, 1 MUTILATED, 1 CONTEXT LEAK, 1 WRONG TASK CLASS.** The
other 43 carry `eyes_on: null`, which means **not cleared**, not "fine". The
coarse pass is demonstrably not enough: it called `fcad3d269c88` (`Office`)
clean and the full-resolution picture showed a clipped line of neighbouring
writing across the top of the crop. `fc8e9bad14c5` (`Male`) is worse — the M's
ascender is sliced by the top edge and the terminal e by the right edge; it is
readable but the card does not contain the whole word.

**(h) The deck cannot distinguish a refusal from an error.** The open item at
22.14(1)(a)/22.16 — an honest `unresolvable` scores identically to a wrong
answer — is untouched here. Four of the 14 dropped cards were dropped because
a family refused to guess, which is the behaviour the project wants.

**(i) It is one language and a narrow one.** 22 source images, 45 distinct
expects, heavily weighted to Kentucky/Indiana probate and census clerical
hands, 1840–1950. It says nothing about Kurrent, about Latin, or about any
hand outside that corpus.

---

## 6. What a card still owes before it could gate a real seat

1. **A counted stroke justification per card (22.15(j))** — minim count,
   ascenders, closed bowls, written into the manifest. This is the blocking
   gap. Nothing else on this list matters until it is closed.
2. **A recut from ink, not from a rectangle.** 22.22(5)'s conclusion applies
   here: "this hand is too tightly spaced for a rectangle to isolate a word;
   cut from INK next time" (the connected-components approach in
   `seg_controls_13sep.py`). That removes (b) and most of (c) at the source.
3. **An eyes-on verdict at full resolution for all 57**, not 14, recorded per
   card. 43 are outstanding.
4. **A second, independent eye on the expects**, not a second reader of the
   ink. The two families reproduced the key; nobody has re-derived it.
5. **A decision on refusal scoring** before any tally from this deck is used to
   pass or fail a lane.
6. **Separation of the printed-caption and printed-type cards** into their own
   pools, or their removal. `score_deck.py` already reports them separately; a
   gate would have to act on that.
7. **A negative control.** No card in this deck has a deliberately wrong expect,
   so the deck cannot currently detect a model that agrees with everything.

Until 1–4 are done this deck is an **audition**, not a calibration: it can
cheaply eliminate a lane that cannot read English clerical hand at all, and it
cannot certify one that can.

---

## 7. Scoring

`tools/ow_calibrate.py` **cannot** score this deck, for three reasons that are
module constants rather than arguments:

1. `STEPS = ROOT/"scratch"/"prep_de"/"certify_steps.json"` and
   `CROPS = ROOT/"scratch"/"mcp_crops"` are hard-coded at module level and
   point at the German set. No flag moves them.
2. Its pool rule is `card_date(card) = card.split("_")[1]` compared against
   `INK_ONLY_FROM = "20260914"`. That parses a date out of a `ctrl_<date>_NN`
   filename. An English card id has no such field, so the comparison is False
   and **every** English card would be filed as
   `"transcript-derived (22.15a: suspect as a class)"` — the exact opposite of
   the truth, since these keys never touched a transcript or an HTR engine.
3. It dispatches the reads itself through `ow_reader` (DeepInfra).

`scratch/flashcards/score_deck.py` instead:

* scores with **`reading_engine._agrees` itself** — imported from `tools/`,
  never re-implemented;
* reports `_agrees` and `exact` **separately** and never averages them;
* carries the **comparator-artifact guard**: `_agrees` returns True when
  `expect.startswith(read[:4])`, so every agreement that is not exact is
  labelled with the branch that granted it (`4-char prefix` /
  `<=2 letter edit tolerance`), and every agreement granted to a read of under
  **3 normalised characters** is flagged `[SHORT]`;
* takes the model's reads from a JSON file, so any cheap lane can be scored
  without this script knowing anything about that lane, and without spending
  anything;
* prints a per-card table and per-pool tallies and **refuses to print a single
  merged headline number.**

### Proof that the scorer works (synthetic fixture, no model ran)

`_make_synthetic_reads.py` generates reads that deliberately hit every branch:
exact, 4-char prefix, 2-char stub, one-letter edit, flat disagreement, omitted
card, plus one card id that is not in the deck. Scored:

```
ALL CARDS   n= 57  answered  48  |  engine-agree  36/57   exact  12/57
                                 |  suspect agreements 24  short reads 10
```

36 agreements, 12 of them exact. **24 of the 36 were granted by the matcher
without an exact match**, 8 of those to reads under 3 characters — including
`expect 'Balance'` ← `read 'Ba'` and `expect 'Credits'` ← `read 'Cr'`. The
guard caught all 24, the 4 figure cards correctly refused every near miss
(`_agrees` is exact for digits), the 9 omitted cards were counted as neither
agree nor exact, and the unknown id was reported rather than ignored.

That gap — 36 vs 12 — is the number that would have been quoted as a single
headline if the two were merged.

---

## 8. How to run

```bash
python scratch/flashcards/build_deck.py --dry-run   # report, write nothing
python scratch/flashcards/build_deck.py             # build deck.json, cards/, eye/
python scratch/flashcards/_make_synthetic_reads.py  # scorer self-test fixture
python scratch/flashcards/score_deck.py --reads scratch/flashcards/synthetic_reads.json
python scratch/flashcards/score_deck.py --reads <your_lane_reads.json> --json out.json
```

Both scripts are deterministic and re-runnable, contact no network, and cost
nothing.

## 9. Rules this build honoured

* `record/` was **read only**. Not one byte written.
* No `git add`/`commit`/`push`, no `publish.py`, no `queue_ledger.py`, no
  `certify.py`, no `tk_broker.py`, no Transkribus credit, no money.
* `scratch/tk_bands/**`, `scratch/tk_audition/**`, `scratch/tk_jobs.jsonl` and
  `scratch/tk_results/**` were not touched.
* Nothing was registered, no slot closed, no policy changed.
* No DNA kit number, match email or eKit identifier appears anywhere in this
  deck. It is document ink only.
* Where a metric disagreed with a picture, the picture won and both are
  recorded (sections 5(e), 5(f), 5(g)).

---

# ADDENDUM — THE INDEPENDENT EYES-ON PASS (added 17 Sep, after this document was first written)

Every one of the 57 cards was then viewed at full resolution by four independent
reviewers working disjoint slices, each judging against the project's five
control criteria. Verdicts in `eye_pass_17sep.json`.

    CLEAN   1   of 57
    FLAG   37   usable with a stated defect
    VOID   19   fails a criterion outright

**One CLEAN card in fifty-seven.** That is the real state of this deck and it
supersedes the partial 14-card pass reported above. The dominant failure is
structural, not clerical: the engine's blind folders were cut with its default
pad of `max(14, 35% of the short side)`, which on a close-ruled probate or census
page swallows the line above and below. Most of these are **bands, not word
cards** — several carry a complete second legible word, and two carry an intact
personal name (`Thomas`, `John`) sitting under the keyed word.

## THE MOST INSTRUCTIVE CARD — and a reviewer finding I had to correct

`fcb8a01ea2c3`, expect **State**. A reviewer reported *"the ink does not say the
expect — it reads Stole"*, stroke by stroke, and called it a key error. That is
the single most serious thing a reviewer can find, so I checked it rather than
recording it.

**The key is right and the card is still VOID.** Rendered with page context
(`_context_fcb8a01ea2c3.jpg`) the line plainly reads **"State of Kentuckey"** —
a Jessamine County court certificate heading — and the long crossbar strikes
*both* t's. `record/readings.json` (SH1851-H329-certificate) independently
transcribes the same block as *"State of Kentuc[k]ey"*. Two families read
`State` blind; the record's own registered reading agrees.

What the reviewer actually proved is the criterion that matters: **cut this
tightly, the word is not nameable from its own ink.** A strong reader, given
only the crop, named it `Stole`. That is a criterion-3 VOID — and it is the
clearest demonstration in this deck of exactly why 22.15(a) and 22.15(j) exist.
The two-family key survived; the *card* did not.

## WHAT THIS CHANGES

The deck's **keys** are sound — mined, positionally joined and proven by 384
byte-identical reproductions of the archived crops the readers actually saw. The
deck's **cuts** are not control-grade, and one eye pass was enough to show it.

So, stated plainly: **this is a usable difficulty-graded audition stock and it is
not a calibration set.** It can cheaply eliminate a cheap lane that cannot read
English clerical hand. It cannot seat one. To become a gate it needs the 57
regions re-cut from ink — not re-padded — on the wider-spaced Jessamine will-book
pages, each with the counted justification 22.15(j) demands, and each eyed at 4×
before the expect is stamped.

