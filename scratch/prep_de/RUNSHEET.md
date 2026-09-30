# RUN-SHEET — German certification, steps 1–10

Staged 12 Sep 2026 by the prep lane (staging only). This file NAMES the
frames, the controls, the crops already cut, and the question each blind
read asks. It answers nothing. Every question is open-form — rule 26a
refuses a question that pre-states its answer or repeats a control word.

HOW TO RUN A READ (NEXT_SESSION §2, unchanged): controls first; one vote per
reader; ONE cowork-opus + ONE cowork-fable per target, blind folder only
(prompt.txt + .jpg, never _key.json); reply saved verbatim as transcript.txt;
`answer --run` after both votes. A failed control VOIDs the run — re-cut the
control, never proceed control-less. Every control card below still requires
the record session's eye-confirm before use (manifest rule), because this
pass's grading is staging-grade (same-model panel; see STAGING NOTES).

CREDITS: zero. Every read and transcript the steps need is already local;
controls and crops are free; the reads are subagent reads.

---

## STEP 1 — the 1777 Kaspar entry (feeds the two-Kaspars question, E0060)

- Frame: `216_folio97_1777` — image `scratch/matricula/216_folio97_1777.jpg`,
  read `scratch/tk_results/216_folio97_1777.txt` (+ .page.xml)
- Target crop: `crop_20260910_170847.jpg` (the entry; machine Latin garbled)
- Controls — the 11 Sep `185418_*` set is **VOID on the 13 Sep eye pass. Do not
  use it.** All four were cut before the 12 Sep cutter fix, so their boxes come
  from the old `zip(want, segs)` pairing (this frame's PAGE XML has 126
  TextLine and ZERO Word elements, so there were never real word boxes). Eye
  pass: `_01` "Levante" and `_02` "Margaretha" frame **Hartlingen** and the
  page edge; `_03` "baptizante" frames **R. P.**; `_00` "parocho" did frame its
  word but as a 3-line band. The 13 Sep re-cut independently relabels box
  `[2692,1978]` as **Hartlingen**, confirming the mislabel. This set was never
  graded in `ctrl_grades_12sep_v2/v3` — it fell through that pass.
- Controls IN USE (cut + eye-confirmed 13 Sep, both clear of the target region):
  - `ctrl_20260913_175857_01` expect `Ibidem` (7x) — clean isolated word
  - `ctrl_20260913_175857_00` expect `parocho` (4x) — complete word; some
    unavoidable stroke-bleed from the lines above/below on a dense page
- Questions the blind reads ask:
  1. Transcribe the entry line by line — every name, date, relationship
     word, and godparent — exactly as written.
  2. Who is named as the child's father, and what is the mother's name as
     written?
  3. What day-and-month date does the entry carry, and what page or folio
     reference appears with it?

### 13 Sep run — HALTED at collect, nothing registered

Q1 asked (`s1q1`), both readers dispatched blind. `cowork-fable` (r0479)
PASSED both controls; `cowork-opus` (r0478) **VOID — control failure**
(read `parocho`→"Jacobo", `Ibidem`→"Hillerin"). One family only, so
`register` refused and the record took nothing. Verified the VOID is real and
not a harness artifact: the engine randomizes control position per run and
keeps the key OUTSIDE the blind folder, and `r0478_key.json` /
`r0479_key.json` match the images byte-for-byte (Ibidem 72795 B, parocho
44923 B). **Do not re-roll the opus reader to get a pass — that is shopping
for agreement.** A re-ask needs `--new-evidence`.

TWO FINDINGS FOR THE RE-STAGE (both readers agree independently, so they
survive the VOID as leads about the FRAME, not as certified fact):
1. **The target region spans THREE consecutive baptism entries, not one.**
   Region `[1567,1010,1448,330]` catches a 24 Jan entry, a 6 Feb entry and a
   28 Feb Kleinsteinach entry. Re-frame to the single Kaspar entry before the
   re-ask, or Q1's "the entry" is ambiguous on its face.
2. **No year appears anywhere in the crop.** Both readers said so
   unprompted; opus flagged that "1777" came from the brief, not the pixels.
   The year must come from the page header, outside this region — so Q3's
   "what page or folio reference appears with it" cannot be answered from
   this crop as framed.
   Also worth knowing before the re-stage: the passing reader read the 6 Feb
   father's surname initial as UNRESOLVED (M/Br-) and the mother as
   `Heinleinin` — not the Bäumlein-shaped mother the prep expected. That is
   a lead only; it is not certified and must not move the chart.

### 13 Sep EVENING re-run — HALTED at collect again, nothing registered

Second full conveyor pass on the re-staged step. `register` refused: "no
two-family agreement on record." Runs `r0480_20260913_194856` (cowork-opus,
VOID on control c2) and `r0480_20260913_194947` (cowork-fable, controls
PASSED). record/ was never written.

**THE EYE PASS VOIDED FIVE OF THE SIX STAGED CANDIDATES.** Measured, not
judged — see `scratch/prep_de/seg_controls_13sep.py`:
1. Three of the six "candidates" were BYTE-IDENTICAL re-issues, not fresh
   cuts: `175857_00` = `191449_00` = `191516_00` (md5 5ca2d341, parocho) and
   `175857_01` = `191449_01` = `191516_01` (md5 13fa707c, Ibidem). The pool
   was five distinct cards, two of which were the ones opus already failed.
2. The parocho card is a FOUR-TextLine band: the line above fills 77.5% of
   the card against 50% for the intended word, and one intruder reads
   `scrimary et dorbara nata Jacobum Hugu` — the verbatim source of r0478's
   failing answer "Jacobo". **That VOID was the card's fault, not the
   reader's.**
3. `191516_02` ein — 3-letter function word, neighbour above 63.0% vs 56.2%.
   `191516_03` Nagel — straddled by `Humpp: v. Flues...` at 59.6% vs 62.8%.
   `191516_04` Hartlingen — a 69 px box on a page where 5-letter Nagel
   measures 222 px; it cannot hold a 10-letter word, and its own expect line
   is the least present of the three it catches (45.7%).

**ROOT CAUSE (new, wider than the 13 Sep clamp fix):** this frame's TextLine
polygons INTERLEAVE vertically. `Borthe bapt. parocho` (y1680-1765) is
overlapped by `fity legitime...` (y1633-1712) above and `Humpp:...`
(y1715-1830) below, both sharing its columns. make_control's neighbour clamp
measures the gap only to lines strictly above/below, so a line that
vertically OVERLAPS the word is never clamped against and bleeds in at ANY
headroom, including zero. Cards on such lines cannot be rescued by
tightening — they must be cut from INK, not from boxes.

Controls now in use (both eye-confirmed 13 Sep evening, both >=98.8%
own-line ink): `ctrl_20260913_175857_01` Ibidem, and
`ctrl_20260913_194702_03` parocho — a NEW tight ink-segmented cut with no
headroom (`scratch/prep_de/cut_controls_13sep.py`). Both readers read c1
Ibidem correctly. fable read c2 parocho (medium confidence); opus called c2
illegible and, separately, asserted c2 "is not from this page" — which is
expected and correct, since controls are cut clear of the target region;
opus mistook that for evidence of a foreign image.

**THE REGION IS STILL NOT ONE ENTRY — AND THE REFRAME CANNOT FIX IT ALONE.**
Both readers again independently reported 13 lines and three entries (24
Jan, 6 Feb, 28 Feb Kleinsteinbach). Measured cause
(`scratch/prep_de/check_region_pad_13sep.py`): reading_engine's `--pad`
defaults to max(14, 35% of the short side) = **99 px per side**, and
certify.py never passes `--pad`. Requested x1840 y995 980x285 renders as
x1741 y896 1178x483 — **2.0x the intended entry height, 6 of the 13 lines
dragged in by padding alone**. Secondarily, the re-staged y-extent
(995-1280) already reached into the next entry on its own: the
Kleinsteinbach line sits at y1227.
FIX BEFORE ANY STEP-1 RE-ASK: pass an explicit small `--pad` (certify.py
needs the passthrough), and tighten the region to about y1005-1200, which is
the Anna Dorothea entry's own lines (y1015, y1019, y1082, y1128, y1161).
This applies to EVERY step in this run-sheet, not just step 1.

LEADS ONLY — NOT CERTIFIED, MUST NOT MOVE THE CHART (the step VOIDed):
both readers place, at the 6 Feb entry, a child Anna Dorothea, `filia
legitima`, mother `Heinleinin`. The father's surname is the C035-relevant
cell and the readers DISAGREE on its first letter: fable reads
`Grünner(?B)` and argues the capital matches the scribe's G rather than his
B; opus reads `[M?]ü[n]ner` and cannot exclude M/O. Both see umlaut marks.
That disagreement is itself the finding — it is exactly the cell C035 turns
on, and it needs a clean single-entry re-ask, not an averaging.

NOT DONE, deliberately: opus was not re-rolled after its VOID. A re-ask
needs `--new-evidence`; this pass had it (region reframed AND the parocho
card rebuilt), the next one needs its own.

### 14 Sep (attended) — NO READ ASKED. c2 VOIDED BY EYE; STEP 1 IS BLOCKED ON CONTROL SUPPLY

Derek's directive applied literally: *a repeated halt is evidence about the
rig, and the diagnosis is the work owed, not another reader roll.* Step 1 has
halted four times on the same control. No reader was dispatched this session
and no vote was spent. What follows is measured, not judged.

**1. c2 is not a bad CUT — it is a bad CONTROL WORD, and it is now VOID.**
`ctrl_20260913_194702_03` (expect `parocho`) was re-cut with the token's full
own-ink extent plus 46 px of clamped headroom: **129 px tall against the 66 px
staged** (`scratch/prep_de/_tokcand_14sep_00.jpg`). The token is unchanged — a
minim run with one terminal loop. Contamination is not the problem either:
**1.16% foreign ink over the staged box** (the cutter's own manifest figure —
the "1.2%" 22.14(1) quotes) and **0.00% over the token's own columns** (this
session's polygon-masked measure). Two boxes, two honest numbers, one
conclusion — do not read them as a contradiction. The only intruder anywhere
near it is the 4 px sliver of the `1776` marginal annotation (PAGE XML puts
that annotation at x620-740 y210-281; the card is x736-937 y163-228). So
22.14(1)'s "not a card defect" is **CONFIRMED by a second, independent
method** — and the conclusion that follows is different from the one drawn
there. The word has almost no ascender/descender content in this hand; the
orchestrator's own eye can name it `parocho` **only because the PAGE XML line
reads `Sub eodem parocho`**. Strip the transcript and the strokes do not
determine the word — which is exactly the condition a control is read under.
**cowork-opus's refusal is therefore correct and is what the blind prompt
orders.** cowork-fable passes it at MEDIUM confidence. 22.14(1)(b) holds
literally: a control one family systematically declines is a coin flip on
reader identity, not a calibration. Card voided from the pool
(`scratch/prep_de/void_c2_14sep.py`); the three prior VOIDs stand in runs.json
as evidence; no reader re-rolled.

**2. THE CUTTERS HAVE BEEN MANUFACTURING MINIM RUNS — a defect wider than
step 1.** Every control cutter on this frame (`make_control.py`,
`seg_controls_13sep.py`, `cut_controls_13sep.py`) derives a token's vertical
extent from `ink & TextLine-polygon-mask`. On this frame **the TextLine
polygons are tight bands that cut through ascenders and descenders**, so every
"token's own ink extent" so computed is the **x-height strip, not the letters**
— and cursive Latin in this hand is disambiguated almost entirely by ascenders
and descenders. Proof by render: candidate `[1166,1634,154,40]` has a
polygon extent of 40 px; at that extent its `l` and `t` ascenders are visibly
sliced (`_cand02_x5_14sep.jpg`) and at +18 px they are whole
(`_cand02_unclamped_14sep.jpg`). Measured over the frame: **236 of 245 tokens
have a true glyph band at least 8 px taller than the polygon strip.** This is
why the 194702_* pool came out 49-71 px tall while the one control both
families read correctly (`175857_01` Ibidem, cut as a BOX from an isolated
line) is 197 px. Applies to every step in this run sheet.

**3. THE PAGE CANNOT SUPPLY A REPLACEMENT, and that is the blocker.** Three
independent scans agree (`token_controls_14sep.py` strict,
`token_controls_14sep_pass2.py` relaxed, `glyph_controls_14sep.py` by true
glyph band), over 282 tokens outside the target band: **exactly one word on
216_folio97_1777 is crisply legible in isolation — `Ibidem`**, in three
instances, one already c1. Everything else eyed is a minim run (`parocho`,
`Laurentius`, `Joannis`), an ambiguous initial (`Haupp.`, `Stamt/Staub`), a
fragment, a multi-token strip (`natus est`), or a multi-line merge. The one
distinct candidate, `Valentino/Valentini` at `[1166,1634]`, has an ending the
eye cannot settle between `-o` and `-i`, so no expect string can be written
for it honestly. A further constraint, measured: on this page the headroom
clamp needed to exclude neighbouring ink and the headroom needed to include a
token's ascenders are **in direct conflict** — the one word where both are
possible is the `Ibidem` on the isolated short line.

**DO NOT stage a second instance of `Ibidem` as c2.** It would attach and the
tool would accept it. But step 1's questions are about NAMES (the father's
surname, the mother's name as written), and a calibration proving only that a
reader can read the most formulaic word in a Latin baptismal register tests
the wrong skill. That is calibration theatre — it weakens the gate in the same
act that passes it.

**THE CLEAN UNBLOCK (recommended, free, Lane B):** widen the corpus, not the
filenames (22.12(b)). Only two German frames are on disk —
`216_folio97_1777` and `225_folio43_1779`. Fetch an adjacent folio of the same
register from Matricula, in the same scribe's hand, and cut a control there:
a crisply legible NAME-shaped word, from ink, with ascenders intact, with no
transcript consulted for its expect. That supplies steps 1-10, not just step 1.

**STILL OWED AND STILL DEREK'S CALL — 22.14(1)(a), untouched here:** an
"unresolved" control is scored identically to a WRONG one, so the gate VOIDs a
principled refusal and passes a reader willing to guess. Nothing in this
session changed that, deliberately.

### 14 Sep (attended, later) — CONTROL REPLACED; opus PASSES; halted on fable credits

**THE DIAGNOSIS IS CONFIRMED BY THE STRONGEST AVAILABLE TEST.** Change only the
control card and nothing else, and `cowork-opus` — which VOIDed this exact step
THREE times on the parocho card — **PASSED the controls**. Controls read:
c1 `Domini` (expect `Dominico`), c2 `Ibidem` (exact). The fault was never the
reader.

New c2: `ctrl_20260914_194511_00`, expect `Dominico`, cut from
`03160_08_0027` native `[2229,887,166,58]`, 6x LANCZOS. Same register series,
1777, same hand by eye. No own ink on any card edge, 21 px foreign in one
speck, **27% ascender/descender content**. That frame has NO local transcript
or PAGE XML, so no machine reading of it exists to leak into the expect —
22.15(a) satisfied at source rather than patched. Cutter:
`word_controls_14sep.py` (drop the scan border, dilate horizontally until a
word's letters touch, take the blob's UNDILATED ink).
REJECTED ON CONTAMINATION: a clean, legible `Heim:`/`Heinr:` on `0025` — the
`Hein-` shape is step 5's question and the target's own mother-cell. Same rule
rejected every Brünner/Grünner/Schmitt-shaped candidate.

**NOT CERTIFIED, AND THE REFUSAL IS CORRECT.** `cowork-fable` is OUT OF USAGE
CREDITS (HTTP 429), dispatched and retried, **not substituted with another
family** (22.13(9): two families means THESE two). So the run is single-family
and `register` REFUSED. record/ untouched. **LEAD ONLY — MUST NOT MOVE THE
CHART**: opus reads the 6 Feb entry as Anna Dorothea, legitimate daughter of
Kaspar Brünner and Agnes née Heinlein, sponsor Anna (surname unresolvable).
Note it reads the father's capital as **B**, and independently reads the
mother as a born **Heinlein** — but one passing family is a hard gate, and
22.14(3) already records fable reading that capital as **G**.

**NEW GATE HOLE, FOUND BY DISPATCHING A REAL READER, NOW FIXED.** A PREVIOUS
VERDICT SURVIVED A RE-ASK AND SILENTLY SWALLOWED THE NEW READS. `cmd_collect`
skips any question that already carries a verdict, and `cmd_ask` never cleared
one (it even kept the old `asked_at` via `setdefault`). So after ask staged two
fresh runs, the stale 13 Sep VOID made collect a **no-op** — opus's completed
transcript was never scored, nothing reached `runs.json`, and the tool printed
the OLD failure reason as though it had just happened. It was one step from
being reported as a fourth halt. FIXED: `certify.py _supersede_verdict()`
archives a stale verdict (never erases it — a verdict is evidence) and
`asked_at` is now assigned. **Seven new selftests**, CERTIFY SELFTEST PASS.

**MY EYE-CONFIRMATION WAS OVERCONFIDENT AND THE BLIND READER WAS BETTER.** I
assigned `Dominico`; opus blind-read `Domini`, having explicitly set aside its
own first impression of *Dominico*, counted seven baseline minims, identified
the mark above as a detached i-dot, and found no closed letter after the final
minim. A hole sweep across five thresholds then found enclosed letters at 12%
and 17% across the word and **none past 80%** — supporting the reader. The
control passed only on the matcher's 4-character prefix rule. **The expect was
NOT changed after the answer was seen** — that is shopping. LESSON: "the eye
assigns the expect" is only safe with STROKE-COUNTING discipline. I rejected
parocho for being readable only by gestalt and then assigned an expect by
gestalt. An expect needs a counted justification recorded at cut time.

**DONE — STEP 1 IS FINISHED AND BANKED (30 Sep, session ffeda0d2).** The old
resume note ("r0485 still PENDING ... then `register 1`") is superseded:
r0485_20260914_194609 (fable) was dispatched and collected 17 Sep, both runs are
OK, and `certify_progress.json` holds verdict **DISAGREE** — so `register 1` is
refused by design and must NOT be run. The two families split on two cells
(the father's surname initial and the mother's given name); nothing is claimed.
Banked as `record/conflicts.json` C035 `update_30sep`, with the measured caveats
(3920 px crop above the reader's downscale size; this frame is media/216's page
at a different JPEG encoding; lenient control matches; r0484's provenance
reconstructed). Any re-ask must be framed by someone who has not seen the two
answers.

## STEP 2 — the 1779 marriage entry

- Frame: `225_folio43_1779` — image `scratch/matricula/225_folio43_1779.jpg`,
  read `scratch/tk_results/225_folio43_1779.txt` (+ .page.xml)
- Target crops: `crop_20260911_003126.jpg` (entry region) and
  `crop_20260911_003402.jpg` (widened mother-line re-cut — use THIS one for
  the mother's surname; 003126 clips it at the right edge)
- Controls:
  - `ctrl_20260911_185419_00` expect~`nata` (11x — machine-verified
    end-to-end 11 Sep: single unclipped word, transcription == expect)
  - `ctrl_20260911_185419_01` expect~`Joannes` (12x — machine-verified)
  - `ctrl_20260911_185419_02` expect~`Georgius` (5x — candidate, eye-confirm)
  - `ctrl_20260911_185419_03` expect~`conjugum` (4x — candidate, eye-confirm)
- Questions the blind reads ask:
  1. Transcribe the groom's entry exactly — name, parents, origin.
  2. Transcribe the bride's entry exactly — her given names, her father's
     name, and her mother's name as written.
  3. What date does the entry carry, and who signs/officiates/witnesses?

## STEP 3 — the family-book couple at table grade (p.103)

- Frame: `03168_03_0009R` — image `scratch/matricula/03168_03_0009R.jpg`,
  read `scratch/tk_results/03168_03_0009R.txt` (+ _titan variant)
- Target crops: `crop_20260911_023736_00/01/02` (the couple row, the
  wife's-name row, the neighboring Margaretha row; 6l's '024347' series =
  these files)
- Controls (cut + graded 12 Sep; eye-confirm before use):
  - `ctrl_20260912_153106_00` expect~`Nicolaus` — CLEAN
  - `ctrl_20260912_153106_01` expect~`Hofmann` — CLEAN
  - `ctrl_20260912_153106_02` expect~`Klöffel` — CLEAN (umlaut on ink
    matches expect)
  - `ctrl_20260912_153106_03` expect~`Brunner` — CLEAN but FLAGGED: graders
    report umlaut-like dots over the u (eye must confirm; the dots are
    precisely what the reads below adjudicate). Do NOT use this card on a
    read whose question concerns that surname (26a). Use
    Nicolaus / Hofmann / Klöffel here.
- Questions the blind reads ask:
  1. Transcribe the household row exactly — husband's name, wife's name,
     every trailing number.
  2. List every household head name on this page, in order, as written.
  3. Do neighboring columns carry marriage or children dates for this
     household? Transcribe whatever is there.

## STEP 4 — the Lorenz household table (p.118)

- Frame: `03168_03_0019L` — image `scratch/matricula/03168_03_0019L.jpg`,
  read `scratch/tk_results/03168_03_0019L.txt`
- Target crops: `crop_20260911_025614_00..05`
- Controls (cut + graded 12 Sep; eye-confirm before use):
  - `ctrl_20260912_153108_00` expect~`Eltern` — CLEAN (graded kurrent by the
    panel; the eye must still confirm the hand before use — §8's first pass
    had this card print-risk). NOTE the pairing caution below: the step's
    questions deliberately avoid this word.
  - `ctrl_20260912_153108_01` expect~`Alter` — CLEAN
  - `ctrl_20260912_153108_02` expect~`Name` — CLEAN, but the word `Name` is
    near-unavoidable in question prose; if the ask-side 26a check is a
    literal match, drop this card and control with Alter/Johannes/Nicolaus.
  - `ctrl_20260912_153108_03` expect~`Brunner` — CLEAN but FLAGGED (one
    grader saw possible umlaut dots; same 26a caution as step 3's flagged
    card — eye must confirm before this word controls anything)
  - `ctrl_20260912_153108_04` expect~`Johannes` — CLEAN
  - `ctrl_20260912_153108_05` expect~`Nicolaus` — CLEAN
  - `ctrl_20260912_153108_07` expect~`Mohr` — CLEAN
  - (`153108_06` 'der' — VOID)
- Questions the blind reads ask (worded to avoid every control expect of
  this step, per 26a — no 'Eltern', no bare 'Name'):
  1. Transcribe the first household block exactly — the head's name, every
     date beside it, and the parents line written under it.
  2. Transcribe the second household block exactly — the head's name and
     the two parent names written under it.
  3. Transcribe the Copulations-column dates, and any cross-reference line
     containing a 'fol.' or volume pointer, exactly as written.

## STEP 5 — the Heinlein/Heinisch cells (the surname question)

Frames and reads (all local):
- `03161_03_0018` (+ `_deathindex` variant) — frame `scratch/calibration/03161_03_0018.jpg`
- `03161_03_0019` (+ `_deathindex7783` variant) — frame `scratch/matricula/03161_03_0019.jpg`
- `03168_01_0013` — Sep-2 full-frame read covers it (fresh left-half read failed; handoff 6p #3)
- `03168_01_0017` — Sep-2 read (22 lines, holds the Kaspar cell)
- `03168_01_0033R` — read local. OWED CONTROLS DELIVERED 12 Sep (graded;
  eye-confirm before use):
  - `ctrl_20260912_170907_00` expect~`Ullrich` (4x) — CLEAN
  - `ctrl_20260912_170907_01` expect~`Barbara` (2x) — CLEAN+FLAG
    (next-line letter-tops ride in at the bottom edge, clear whitespace
    gap, not merged)
  - (`170908_00`/`_01` = the same ink cut again on purpose to verify the
    same-second guard fix — panel MD5-verified byte-identical to the
    170907 pair; graded VOID-as-duplicates, not independent controls)

Controls (cut + graded 12 Sep; eye-confirm before use):
- 0013 — `ctrl_20260912_153048_00` Maria, `_01` Georg, `_02` Hepp,
  `_03` Elisabetha, `_04` Hofmann, `_05` Nicolaus, `_07` Katharina — all
  CLEAN (`_06` 'Kath.' VOID: bare abbreviation with period)
- 0017 — `ctrl_20260912_153050_00` Jacob, `_01` Katharina, `_02` Jaeger —
  CLEAN (on Jaeger, confirm 'ae' expansion, not umlaut, before use)
- 0005 — `ctrl_20260912_153053_01` Johann, `_02` Kaspar, `_04` Anna,
  `_05` Bauer (faint initial B — eye-confirm), `_06` Eva, `_07` Johannes —
  CLEAN (`_00` 'Marg' CLEAN-with-note: abbreviated form, matches the
  transcript token; `_03` Bulheller VOID: three stacked instances)
- 0018 — `ctrl_20260912_153055_03` Gehling — CLEAN. The ONLY clean control
  on this frame (rest VOID: printed fraktur headers, abbreviations,
  multi-instance stacks).
- 0019 — `ctrl_20260912_153104_04` Jakob, `_07` Adam — CLEAN (Adam's
  capital is ambiguous at grading resolution — eye-confirm). `_02` Johannes
  and `_06` Mai carry SPLIT grades (panel CLEAN, chair VOID: expect not
  crisply legible / trailing dot) — treat both as unavailable unless a
  human eye passes them. If Jakob and Adam both fail eye-confirm, cut more:
  `python tools/make_control.py --stem 03161_03_0019 --min-freq 2 --top 24`,
  or eye-pick a word from the frame.

Target cell crops (all on disk, manifest purposes verified):
- 0018 right page: `crop_20260910_201739_00` ('hilsmandel' — strongest
  Heinlein-shape), `_01` ('hilfwandel'), `_02` ('haffeter'), `_03`
  ('hüwich'); fresh-read cells `crop_20260911_021219_00..02` ('Kasper' row:
  first-name/surname binding needs eyes)
- 0019 left page: `crop_20260910_201739_04` ('hüllmendt'), `_05`
  ('Hilmendel'), `_06` ('husslin'), `_07` ('Husslein')
- 0017: `crop_20260911_021448_00` ('Kaspar Häuntein' — Heinlein-shape #8,
  first name Kaspar), `_01` ('Valentin Hedringer' context). (6j's '021517'
  id = these files.)
- 0033R: `crop_20260911_023154_00` ('Andreas Heinisch'), `_01` ('Nicolaus
  Glückert'), `_02` ('Unterlach Katharina')
- 0013: `crop_20260911_015932_00` ('Hemmerich Philipp'), `_01` ('Hemmerich
  Ottilia'). OWED RE-CUT DELIVERED 12 Sep (framing eye-checked this pass):
  6l's '021447' series never existed on disk or manifest — re-cut as
  `crop_20260912_170912_00` ('Heinisch Elisabetha' row with its refs,
  right page) and `crop_20260912_170912_01` ('Heinrich Andreas' household
  block; the band is the y-union of four machine lines, so the facing
  page's neighboring rows ride along — usable, said plainly).
- wife cells on the B index: `crop_20260911_015651_06` ('Ottilia Hemerich',
  0004), `crop_20260911_015651_08` ('Elisabetha Heimich', 0005),
  `crop_20260911_003120` (three 0006 C-section cells with Bäumlein-shaped
  wives)

Questions the blind reads ask (one per cell crop; all open-form):
1. Transcribe this index cell exactly, letter by letter — surname, first
   names, and every trailing number.
2. In the surname as written, is the vowel after the first consonant
   written plain, dotted, or as a two-vowel group? Answer from the ink.
3. (cell crop `crop_20260911_021448_00`) What is the first name and what is
   the surname, exactly as written?
4. (wife cells) Whose wife is this — quote the husband's cell — and what
   is her surname as written?
5. (sweep, both death-index pages) List every cell on this page that pairs
   a first name with an H-initial surname; give both names exactly as
   written.
6. (decisive, handoff §5 step 3b, phrased neutral) On these pages, list
   every marriage pairing an H-initial family with a B-initial family;
   give both names exactly as written.

---

## STEP 6 — one generation up (p.96-97) + the p.119 children columns

Two-Kaspars crucible (HANDOFF §8): the putative father's household and the
1779-class children rows.

- Frames:
  - `03168_03_0006R` — image `scratch/matricula/03168_03_0006R.jpg`, read
    `scratch/tk_results/03168_03_0006R.txt` (+ `_titan`)
  - `03168_03_0019R` — image `scratch/matricula/03168_03_0019R.jpg`, read
    `scratch/tk_results/03168_03_0019R.txt` (+ `_titan`)
- Target crops: 0006R `crop_20260911_023736_03/04/05` (household block +
  children rows; 6l's '024347' id = these files); 0019R
  `crop_20260911_024111_12..16` (children columns incl. the Apr-1779 row)
- Controls (cut + graded 12 Sep, chair+panel reconciled; eye-confirm
  before use):
  - 0006R — `ctrl_20260912_170909_01` expect~`Georg` — CLEAN (flourish
    under the g, clearly separate strokes); `_03` expect~`Adam` —
    CLEAN+FLAG (ink blot over the d-a; reads via the A, the d ascender,
    the final m); `_00` expect~`Juni` — VOID (month token, 26a-poor —
    the ink itself is clean, panel verified the trailing mark is an
    i-dot not a period); `_02` Johannes / `_04` Sebastian VOID
    (multi-row stacks); `_05` Mai VOID (year+month straddle)
  - 0019R — `ctrl_20260912_170910_00` expect~`Nicolaus` — CLEAN+FLAG
    (clipped neighbor fragments at the top edge, NOT touching the word);
    `_02` expect~`Maria` — CLEAN+FLAG (dry, broken lowercase ink — every
    letter resolves in raw and witness); `_01` Jan VOID (two stacked
    date rows); `_03` Apr VOID (trailing period)
- Questions the blind reads ask (worded to avoid every in-use control
  expect of this step, per 26a):
  1. (0006R) Transcribe the household block exactly — the head's name as
     written, the spouse, every child's name, and the date written
     beside each child.
  2. (0019R) List every child row on this page in order — given name and
     full birth date exactly as written.
  3. (both) Quote every cross-reference or note line on these pages (any
     'fol.' pointer or marginal note) exactly as written.

## STEP 7 — the fol.10 pointer page + the ambiguous-couple rows (p.122-123)

- Frames:
  - `03168_03_0021R` — image `scratch/matricula/03168_03_0021R.jpg`, read
    `scratch/tk_results/03168_03_0021R.txt` (+ `_titan`)
  - `03168_03_0022R` — image `scratch/matricula/03168_03_0022R.jpg`, read
    `scratch/tk_results/03168_03_0022R.txt` (+ `_titan`)
- Target crops: 0021R `crop_20260911_041650_04/05/06` (Nro.21 children +
  the frater note); 0022R `crop_20260911_041650_07/08/09` (the couple rows)
- Controls (cut + graded 12 Sep, chair+panel reconciled; eye-confirm
  before use):
  - 0021R — `ctrl_20260912_170911_00` expect~`Kaspar` — CLEAN+FLAG (the
    left rule nearly touches the K's lead-in; the open-bowl Kurrent K is
    exactly what tests initial-letter discrimination — keep the word out
    of question prose, 26a); `_02` expect~`Maria` — CLEAN+FLAG (the final
    a's exit stroke runs to the right edge — flourish or clipped letter,
    eye decides); `_01` Jan VOID (ink shows two stacked dates, '1792
    Nov.'/'1796 Jun.' — expect absent)
  - 0022R (all freq-1 singletons — this sparse frame needed --min-freq 1;
    extra eye weight on every card) — `ctrl_20260912_171015_00`
    expect~`Peter` — CLEAN+FLAG (neighbor tips intrude at the bottom
    edge; the lead-in flourish runs off the left edge; common-name prose
    risk); `_03` expect~`haspar` — CLEAN+FLAG: complete and matching,
    but the bold h could be misread as a capital K — the initial letter
    IS the dispute, so the eye must fix it first and the card never
    controls the dispute read itself; `_01` expect~`Margar` — VOID (the
    complete 'Peter' line rides in above; the target's last stroke looks
    clipped); `_02` expect~`Schöffner` — VOID (prominent second fragment
    merged in from the line above; umlaut ticks ambiguous);
    `_05` expect~`Anna` — VOID (the whole 'haspar' word readable above);
    `_06` expect~`Baunlein` — SPLIT, treat as unavailable: chair reads a
    Baunlein shape, panel reads 'Fräulein/Gräulein' (the same word that
    rides in under `_04`) — ink identity disputed, eye settles it;
    `_04` grünner VOID (raised insertion + a complete second word below
    + blot); `_07` Joh VOID (trailing period)
- Questions the blind reads ask:
  1. (0021R) Transcribe the children columns row by row — name and full
     date exactly as written — then transcribe every hand-written note
     line below the table, letter for letter.
  2. (0021R) Quote exactly any line that points to another folio or that
     states a family relationship between people on this page.
  3. (0022R) Transcribe each household row exactly — husband, wife, and
     every trailing number or mark — reproducing each initial capital
     precisely as inked.

## STEP 8 — the vol-04 reference pages (p.146; p.152 head + children; p.156)

- Frames (reads local, `_titan` variants exist for all):
  - `03168_04_0002R` — image `scratch/matricula/03168_04_0002R.jpg`
  - `03168_04_0006R` — image `scratch/matricula/03168_04_0006R.jpg`
  - `03168_04_0006L` — image `scratch/matricula/03168_04_0006L.jpg`
  - `03168_04_0009R` — image `scratch/matricula/03168_04_0009R.jpg`
- Target crops: 04_0002R `crop_20260911_030117_02/03` (children band);
  04_0006L `crop_20260912_171531_00` (head block + the printed column
  headers — eye-framed 12 Sep) and `_01` (its anchor caught the printed
  header line, so `_01` is a SUPERSET of `_00` that also carries the
  spouse block — use either, said plainly; eye-framed); 04_0006R
  `crop_20260912_171531_02` (children columns, eye-framed; top row rides
  in clipped); 04_0009R `crop_20260911_030449_00..03` (the Fol.156 rows)
- Controls (cut + graded 12 Sep, chair+panel reconciled; eye-confirm
  before use):
  - 04_0006L — `ctrl_20260912_170912_02` expect~`Eltern` (lowercase
    expect, capital ink — normal noun capitalization) — CLEAN+FLAG
    (clipped fragments of the line above at the top edge, not touching);
    `_01` expect~`Alter` — CLEAN+FLAG (panel's letter-read says
    handwritten Kurrent with the t-crossbar present; the chair's
    first pass called print-risk on this header class — the EYE confirms
    the HAND before use, the v2 'Eltern' precedent); `_03` expect~`
    Barbara` — CLEAN+FLAG (the next row's word-start rides in at the
    bottom-right corner, separate line). `_00` der VOID (function word —
    panel reads the ink clean, it still controls nothing under 26a)
  - 04_0002R, 04_0006R, 04_0009R — NO usable controls. The sole
    candidates on the first two (`ctrl_20260912_170525_00` Joseph,
    `170526_00` Maria) are multi-row stacks (VOID); all seven 04_0009R
    candidates are VOID — stacks plus one WRONG-WORD card
    (`ctrl_20260912_171016_02` expect~`Engelbrösel` frames
    'Engelbrecht' ink — precisely the expect-ink mismatch the manifest
    rule exists for). These three frames MUST NOT run blind until
    controls exist: eye-pick single-word rows from the frames (free) per
    the §8 fallback.
- Questions the blind reads ask:
  1. (04_0002R) Transcribe every row of the children columns in order —
     each given name and the exact date beside it, exactly as written.
  2. (04_0006L) Transcribe the household block exactly — the head's name
     and any origin note under it, the parents line, the spouse's name,
     her parents line, and every date in the margin columns.
  3. (04_0006R + 04_0009R) List every name-and-date row on these pages in
     order, exactly as written, and quote any page-number, folio, or
     cross-reference marks.

## STEP 9 — the death window 1775-1781 (burial registers + K index)

- Frames and reads:
  - `08_0025_folios44-45` — image
    `scratch/calibration/08_0025_folio44-45.jpg` (image filename says
    folio, the read stem says folios), read
    `scratch/tk_results/08_0025_folios44-45.txt` (+ `_kurrent27457`);
    crop read `scratch/tk_results/crop_folio45_bottom.txt` (+ .jpg,
    .page.xml — its only prepped read per §8)
  - `08_0027_folios48-49` — image `scratch/matricula/03160_08_0027.jpg`,
    read `scratch/tk_results/08_0027_folios48-49.txt`
  - `08_0028_folios50-51` — image `scratch/matricula/03160_08_0028.jpg`,
    read `scratch/tk_results/08_0028_folios50-51.txt`
  - `228_folio39_1776` — read `scratch/tk_results/228_folio39_1776.txt`
    (+ .page.xml) local; NO FRAME IMAGE anywhere on disk → fetch the
    frame (free) BEFORE any control cut or read, then
    `python tools/make_control.py --stem 228_folio39_1776 --frame <fetched>`
  - `220_death_index_1770-1783` — read local; NO FRAME IMAGE on disk →
    same fetch-then-cut requirement
- Controls (cut + graded 12 Sep, chair+panel reconciled; eye-confirm
  before use):
  - 08_0025 — NO usable controls, all six VOID: `_00` Parocho (word+year
    + second line merged), `_01` Sub / `_02` eodem (multi-word bands,
    function words — the cutter also issued the SAME frame under both
    expects, pixel-identical), `_03` Ibidem (clipped neighbor word above
    + genuine Ibdem/Ibidem contraction ambiguity), `_04` sua / `_05` sie
    (fragments / expect absent). Panel notes the ink itself is often
    fine — tight single-line re-cuts would likely grade CLEAN; eye-pick
    or re-cut owed before this frame runs blind.
  - 08_0027 — `ctrl_20260912_170529_01` expect~`annorum` (13x) —
    CLEAN+FLAG (clipped surname fragment rides in at the top edge, not
    touching; panel letter-reads the nn unambiguous and the trailing dot
    as clause punctuation, not an abbreviation mark). `_00` Aprilis VOID
    (3-row stack); `_02` aetatis VOID (expect absent — ink reads more
    like 'aetali/actali'); `_03` erat VOID (function verb, 26a-poor —
    ink itself clean); `_04` munita VOID (two multi-word rows)
  - 08_0028 — `ctrl_20260912_170530_00` expect~`filius` — CLEAN+FLAG
    (panel letter-read complete f-i-l-i-u-s; clipped fragments at top
    and bottom edges do not touch the word); `_02` expect~`annorum` —
    CLEAN+FLAG (a trailing mark reads as period or line-end hyphen — if
    a hyphen the word continues on the next line; eye decides); `_03`
    expect~`ibidem` — CLEAN+FLAG (final m's tail runs to the crop edge;
    clipped neighbor word above). `_01` Aprilis VOID (3-row stack);
    `_04` Catharina VOID (two 2-word rows); `_05` Georgii VOID (3-row
    stack)
  - 228 + 220 — controls OWED behind the frame fetch (nothing cut)
- Questions the blind reads ask:
  1. (08_0025) List every burial entry on this spread in order — place
     name, date line, decedent's name, and age statement — exactly as
     written.
  2. (08_0027) The same sweep on this spread; then mark any entry pairing
     a given name with a B-initial surname.
  3. (08_0028 + `crop_folio45_bottom`) List every entry recording a death
     in the first days or weeks of life — name, date, and the father's
     name if stated — exactly as written; then transcribe the crop-read's
     rows verbatim.
  4. (228, after the fetch) List every marriage entry on this page in
     order — groom, bride, their fathers, their mothers, and the
     mothers' maiden surnames — exactly as written.
  5. (220, after the fetch) Transcribe every row whose surname cell
     begins with the letter K, in order — surname, first names, and every
     trailing date — exactly as written.

## STEP 10 — the B-block death-index rows (03161_03_0009)

- Frame: `03161_03_0009` — image `scratch/calibration/03161_03_0009.jpg`,
  reads `scratch/tk_results/03161_03_0009.txt` and
  `03161_03_0009_kurrent27457.txt` (twin entries certify jointly; controls
  below were cut from the kurrent read's coords)
- Target crops: none cut — the reads cover the page; row-band cell crops
  owed (free) if the blind pair needs them
- Controls (cut + graded 12 Sep; eye-confirm before use): ALL SIX
  candidates VOID — `ctrl_20260912_170531_00` Mich (abbreviated month
  token amid substantial partial rows), `_01` berth / `_04` Mach (3x
  stacked repetitions of the column word), `_02` Burth (substantial
  partial rows above/below), `_03` Joh (trailing period), `_05` Namen
  (printed fraktur 'Tauf/Namen' header). This frame MUST NOT run blind
  until controls exist: eye-pick words from the frame (free), per the
  §8 fallback.
- Questions the blind reads ask (once controls exist):
  1. Transcribe every row that pairs a surname cell with a first-name
     cell and a date, in order, exactly as written.
  2. For each surname cell, state its first letter and reproduce its
     vowel group or groups exactly as inked — plain, dotted, or as a
     multi-letter group.
  3. Quote every margin or remarks entry on the page exactly as written.

## AFTER THE STEPS (feeds, not staged work)

- If step 2 certifies, `03161_03_0013_b1783` / `_0014_b1783` promote from
  pile (c) to (a) (the children window) — already noted in HANDOFF §8.
- If step 5 finds the surname spelled with dots (or otherwise), re-read the
  two-Kaspar frames with that finding in hand — HANDOFF §8 two-Kaspars list.
  Steps 6-10 ARE that staged re-read: run them after (or alongside) step 5.
- Each certified read goes through review_pack (verifier kind) before any
  chart use; slot effects close only via tools/queue_ledger.py.

## STAGING NOTES — what this pass changed (12 Sep)

1. `tools/make_control.py` fixed (three defects, all measured):
   - Tokens were ASCII-only: `Klöffel`→`Kl`+`ffel`, `Bränner`→`Br`+`nner`.
     The umlaut split is where the 11 Sep fragment control cards came from.
   - A segment wider than 0.6× the line box was dropped as a "merged blob",
     which rejected every one-word-per-line index cell (03161_03_0018
     yielded ZERO candidates). Full-width segments are now admitted on
     single-token lines only — the blob guard stays on multi-token lines.
   - `zip(want, segs)` paired the first WANTED token with the first SEGMENT
     whatever its position. The 12 Sep first-pass cards labeled 'Brunner'
     actually frame 'Lorenz' ink (0019L) and 'Kaspar'+Anna ink (0009R), and
     'Mohr' frames 'Barbara' ink. Those first-pass cards (143829/143916/
     144023 batches) are UNSAFE with their written expects — the 153106/
     153108 re-cuts supersede them. Rule: a control runs only when its
     expect matches what the eye sees in the crop.
   - CLAHE witnesses were silently failing since 11 Sep (stale
     `preprocess.process()` call in a swallow-everything except); fixed and
     backfilled — 116 witnesses now exist for every cut (raw + witness).
2. Control-card grading this pass = 49 cards → 29 CLEAN + 2 CLEAN-flagged
   (the two disputed-surname cards) + 18 VOID, 0 FRAGMENT. VOID causes:
   printed-fraktur headers (4), abbreviations with
   trailing periods (5), function words (3), expect-absent/unreadable (5),
   multi-instance stacks (1). Grades + per-card notes:
   `scratch/prep_de/ctrl_grades_12sep_v2.json`; contact sheets
   `ctrl_sheet_v2_1..5.png`; calibration sheet `ctrl_calibration_12sep.png`.
3. GRADING CAVEAT: the panel was same-model (Z.AI routing). This is
   staging-grade QC, NOT the two-family independence the record lane
   requires — which is exactly why every card still says CONFIRM BY EYE
   BEFORE USE, and why the record session's eye pass remains the gate.
4. `03168_01_0033R` controls and the 0013 Heinisch/Heinrich cell re-cuts
   are the two OWED cuts this run-sheet carries (both free, minutes).
   BOTH DELIVERED this pass — see step 5.
5. make_control same-second fix (12 Sep ~17:09): output names carry
   second resolution, so two runs in one second OVERWROTE each other's
   cards — hit TWICE this pass (170523: 0033R 'Ullrich' clobbered by
   0006R 'Juni'; 170524: 0019R 'Nicolaus' by 0021R 'Kaspar') before the
   fix. The tool now waits for the next free second; verified by
   triggering the exact failure (two back-to-back runs landed on
   170907/170908). The four clobbered manifest entries were removed;
   the truthful ones for the surviving ink remain (170523_00 = Juni ink,
   170524_00/01 = Kaspar/Jan ink), superseded by the 170909/170910/170911
   re-cuts.
6. v3 control cuts + grading (this pass): 61 cards over 13 frames
   (batches 170525/170526/170528/170529/170530/170531/170907/170908/
   170909/170910/170911/170912/171015/171016). Grades + per-card notes:
   `scratch/prep_de/ctrl_grades_12sep_v3.json`; contact sheets
   `ctrl_sheet_v3_20260912_171854_0..7.png`. Method as v2 (chair +
   same-model 13-agent panel, disagreements resolved or recorded as
   SPLIT): 2 CLEAN + 17 CLEAN+FLAG + 42 VOID, 0 FRAGMENT. The one SPLIT
   is 0022R 'Baunlein' (chair and panel read different words in the same
   ink) — unavailable either way. Frames ending the pass with NO usable
   controls: 04_0002R, 04_0006R, 04_0009R, 03161_03_0009, 08_0025
   (stacks / wrong-word / printed fraktur / month-function tokens;
   per-frame detail in steps 8-10) — eye-pick owed there. The panel's
   standing observation, recorded honestly: on 04_0009R and 0009 the
   target words EXIST as clean single lines — tight single-word re-cuts
   would likely grade CLEAN. 03_0022R and 04_0009R needed `--min-freq 1`
   (sparse frames — every card a singleton; extra eye weight). Two
   cutter observations for the debt list: 170908_00/01 are MD5-identical
   to the 170907 pair (expected — the deliberate same-second-guard
   verification cut proves deterministic output), and 08_0025's
   170528_01/_02 are the same frame issued under two expects — a
   dedup gap in candidate selection, harmless here, worth a guard.
7. Frames NOT on disk: `228_folio39_1776` and `220_death_index_1770-1783`
   (reads + page-xml coords local, images never fetched). Their controls
   and blind reads are blocked on a FREE Matricula fetch — marked OWED in
   step 9, not silently skipped.
8. New target bands cut this pass for step 8 (04_0006L/R had ZERO crops):
   `crop_20260912_171531_00/01/02`, framing eye-checked (the `_01`
   superset caveat is written on the crop line in step 8).

## INTEGRATION NOTE (added 12 Sep ~16:30, infra lane)

The unattributed 01:35-02:00 session of 12 Sep left PENDING reading-engine
asks for step 1: scratch/vision_test/engine/de1777-baptism-parents__
cowork-{opus,fable}__20260912_015441 (blind folders built, controls c1/c2,
targets t1; NO transcript.txt yet). Tomorrow's record session should check
`reading_engine.py log` for these BEFORE re-asking: the folders are usable
as-is if their controls match this run-sheet's eye-confirmed set — read the
_key.json, verify the control expects, then run the readers and answer into
them. If the asks predate a routing concern, discard and re-ask per this
run-sheet (the asks are free; only answers matter).

VERDICT (12 Sep ~17:40, staging lane): RE-ASK — the asks' controls expect
`Ibidem`/`Nagel` (ink↔expect pairs verified by eye; the key's `name`
fields are crossed but harmless), NOT this run-sheet's step-1 set
(`parocho`/`Levante`/`Margaretha`/`baptizante`), and t1's question
pre-states a five-line entry and a Feb-6 date, which 26a refuses.
Discard both folders; rebuild from step 1's cards + questions. The t1
band itself is worth re-staging verbatim — it is a 1777 baptism band
naming a Kaspar father with a Bäunlein-shaped mother, i.e. the C035
window's own evidence.
