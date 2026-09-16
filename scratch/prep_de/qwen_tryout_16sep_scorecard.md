# QWEN READER TRYOUT — scorecard
model: Qwen/Qwen3-VL-235B-A22B-Instruct   run: 2026-09-16 16:50
items: 50  (errors: 0)   wall: 176s   spend: $0.0177

| set | n | exact | engine-agree | char-sim avg | word-acc avg |
|---|---|---|---|---|---|
| A_certified | 21 | 4/21 | 7/21 | 0.574 | 0.283 |
| B_controls | 12 | 7/12 | 8/12 | 0.805 | 0.667 |
| C_engine_bands | 12 | 1/12 | 5/12 | 0.616 | 0.369 |

ALL: exact 12/50 | engine-agree 21/50 | char-sim 0.601 | word-acc 0.372

## weakest five
(REDATED in project copy: per-item reply/gold text removed to keep
fresh sessions uncontaminated - metrics-only rows are in the journal
file beside this one; full receipts stay in the ZCode workspace.)

## AUDIT (post-run corrections, 16 Sep)
- B controls re-verified against certify_steps.json: ALL 12 cards are on valid
  lists, none voided. 7/12 exact, 8/12 engine-agree, sim 0.805 STANDS.
- C contaminated-gold removal: 3 of 12 reference answers carried editorial
  commentary ("read partly by elimination", "[cut]", "three baptisms —").
  CLEAN-C (n=9): exact 1/9, engine-agree 5/9, char-sim 0.745, word-acc 0.461.
  (Was 0.616 sim with contaminated graders — fairer grading helps but does
  not change the verdict on hard Kurrent.)
- Set A remains NOT decision-grade: several text_read values are distilled
  facts rather than literal crop text. Treat A as indicative only.
- Smoke-test card ctrl_20260911_185418_00 was from a VOIDED 11 Sep batch:
  the "May" smoke read was plumbing proof only, never verifiable truth.
- Sample sizes are small (B=12, clean C=9): verdict is DIRECTIONAL.
  A conveyor-grade calibration through the project's own certify machinery
  is the proper trust gate before any policy change.


## VERIFIED FACTS for the wiring session (16 Sep, ZCode)
- DeepInfra prepaid balance: $10.00 (top-up paid 16 Sep). The account ALSO
  carries a $25.00/month usage limit set by DeepInfra - an outer spend cap
  that already exists.
- Measured per-item cost (Qwen/Qwen3-VL-235B-A22B-Instruct):
  word-card reads avg $0.00008 (max $0.00015);
  entry-band reads avg $0.00046 (max $0.00117);
  largest single item tested (full certificate crop) $0.00251.
  Whole 50-item tryout: $0.0177.
- API: OpenAI-compatible, base https://api.deepinfra.com/v1/openai,
  Bearer DEEPINFRA_API_KEY from secrets.env (gitignored, verified).
- HARDCODED PROMPT CONSTANTS used in the tryout (answer-free; reuse verbatim
  as the seed of ow_reader.py's prompt constants):

  PROMPT_WORD =
    "Transcribe the handwritten word in this image exactly as written. "
    "Copy every letter precisely as drawn. Do not modernize the spelling. "
    "Do not expand or interpret abbreviations. If one letter is genuinely "
    "unresolvable from the ink, replace only that letter with [?]. "
    "Reply with the word only, no commentary."

  PROMPT_TEXT =
    "Transcribe the text in this image exactly as written, line by line. "
    "Rules: copy each word precisely as written; do not modernize spelling, "
    "vocabulary, or grammar; keep archaic forms and abbreviations exactly as "
    "written; preserve the capitalization as drawn; do not translate. "
    "If a word will not resolve from the ink, write [?] in its place. "
    "Output only the transcription itself."

- Scoring rules mirrored from tools/reading_engine.py (_norm keeps
  [a-z0-9] + German chars, digits kept; _agrees word tolerance; bracketed
  markers [?] [cut] stripped from BOTH sides before comparing).
- CONTAMINATION: this file deliberately contains NO step-1/step-2 band text.
  The only quoted example is the control word pair Ibidem->Hirium (control
  expects are already public in project logs). Do not import the unsanitized
  workspace copy into a session that will design re-asks.
