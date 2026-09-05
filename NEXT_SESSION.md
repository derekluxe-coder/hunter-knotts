# NEXT SESSION — read this first (rewritten 4 Sep PM by session 2; prior state archived in git history: commits cc5be46..f62cf9e)

## ⚠ IN-FLIGHT — interactive session started 4 Sep 18:30 EDT (Derek-awake run)

**BATCH 1+2 LANDED ~20:30 (deployed + live-verified). Read this before continuing:**

1. **1880 STEPHENS ROWS VERIFIED (FIRST MOVES #2 DONE)**: media/296 re-sliced
   as 5 full-width horizontal bands (3904×~922 each, under the 4MP limit);
   bands 0-3 NOT HERE (controls passed, neighbor surnames logged in
   scratch/s1880_results.json); band 4 = the household, verified by sonnet
   band + OPUS DECISIVE (both controls passed): "Stephen[s] 21/108 — W. H. Sr
   M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House; sons
   16/12; Bessie Dau 10; Harry M 8". E0240 → CONFIRMED; new parentage E0245;
   **P0185 (William) ahn 44 + P0181 (Felinda) ahn 45, both CONFIRMED**; idmap
   set. Variances recorded not forced: dwelling 21 vs index 91; 'W. S.
   [Isaac?]' vs 'U. S. Grant'; 'C. J.' age 12 vs index 13.
2. **NEWSPAPERS.COM CLOCK BATCH (trial to ~10 Sep)**: (a) **JJ 1908 death-
   notice hunt CLOSED negative** — all five issues 27 Nov–25 Dec swept, every
   Walker match dispositioned (honor roll / spelling list / Lancaster
   property brief / church roster / election officers); N035 updated with
   coverage object; 1 Jan 1909 issue unswept (open remainder). (b) **Frank
   Stephens (P0177) obit NOT FOUND**: Concord Transcript's only two matches
   are other men (All-Pac-8 UCLA linebacker 1977 controls-passed; LBL
   scientist 1976 two concordant reads); Alexandria T-T zero (control
   'Alexandria' 17); N036 updated with remaining routes (Contra Costa Times
   post-1977, CA index w/ birth-year window, FAG Concord). (c) **Polly obit
   windows opened (N039)**: 'Mary Walker'/'Polly Walker' phrase-zero both
   windows (machine facts); 2 raw matches dispositioned, ~33 raw matches
   remain (coverage object lists every issue). Docs media/311-318 + 9
   readings registered. Scorecard after: 154 people · 245 events · 197
   documents · 50 conflicts · 38 negatives.
3. **PROCESS FAILURE CAUGHT BY THE ENGINE CONTROLS (rule 24 in action)**:
   mid-session, an UNCONTROLLED vision channel produced fluent but FABRICATED
   transcriptions of these same pages (a whole fake 'Frank obituary', a fake
   'Sallie Walker/Mattie West' family, fake 'James M. Walker Botetourt'
   obit). Every vision-channel read was DISCARDED; only engine reads
   (blind folder + Georgi/search-phrase controls) entered the record. The
   first opus run VOIDED ITSELF by refusing to invent the requested obituary
   — that refusal exposed the failure. LESSON REINFORCED: no reading without
   the controlled engine, and the crop-geometry VOIDs (3 items filed at lead
   grade, flagged in their sources) want one re-capture each with the match
   centered.
4. **COLLISION NOTE**: the 18:00 scheduled run (run 3) committed 803582e
   mid-batch and swept my registration edits into its commit; its N032
   entry had a hedge word + no image and blocked the shared publish — I
   applied a minimal enabling fix (attached media/302, dropped 'etc'),
   disclosed here and in the commit. Its N032 re-eliminated the Brünnlein
   candidate ALREADY eliminated in media/302 (pm session) — the sweep runs
   should grep media/ before re-reading frames.

**NEXT from FIRST MOVES:** (3) 1910/1920 Stephens censuses (C050; now also
tests whether Frank b.~1891 sits in Harry's household); (5) Thomas Hunter
deeds/wills. C049 resolvers are being worked by the scheduled run (tg6/tg7).

## (superseded in-flight marker — session continues below)

Working, in order: (1) newspapers.com clock batch FIRST (trial dies ~10 Sep):
JJ 11 Dec 1908 Walker, Polly Walker obit Dec 1928/Jan 1929, Frank Stephens
Contra Costa obit; (2) 1880 Stephens re-slice; (3) 1910/1920 Stephens; (4)
C049 resolvers; (5) Thomas Hunter deeds/wills. Committing after every batch.
**Scheduled 6-hour run: check `git log` + this line before starting any item —
if the in-flight marker is fresh (<2h) skip items (1)-(3) and take from (4) down.**
This marker will be removed at session close.

## 4 SEP PM SESSION — ONE BATCH LANDED, committed f62cf9e, deployed + live-verified

Scorecard: 154 people · 244 events · 186 documents · 50 conflicts · 34 negatives
(was 149/232/172/48/30 at session open). publish READY, build 19/19, both sites
live-verified. All engine work: 60/60 bands + 12 decisive/verification reads,
ZERO control failures, ZERO voids.

### LANDED (the headlines)

1. GENERATION XII WINDOW FULLY READ: 03159 frames 04_0021-0030 (~1718-1730),
   60 controlled bands (Georgi control passed on every one; coverage ledger
   updated; read_log lines written). THE FIND: 10 Oct 1718 (year by register
   structure — 'Anno 1719' heading read mid-frame) — 'Joannes BREUNER,
   honestus juvenis, p.t. pastoris in Burg[?]ach, filius Joannis Breuner et
   Barbarae' x 'Margaretha Bauerin, filia Georgii Bauer et Cunigundae p.m. ex
   Hopfach' — E0233 + media/301 + reading; decisive opus read, letter-by-letter
   (BREUNER: e-u, single n). C049 asks: groom = ahn 1320? (only Joannes
   Bru-groom in window; bride Margaretha = the 1749 mother + E0232 index
   household; 'pastoris' = shepherd). IF YES: slots 2640-2641 = Joannis
   Breuner + Barbara. The OTHER Joannes (30 Nov 1725, BRÜNNLEIN x Rosina
   Brückner, both parent sets named — media/302) is a DIFFERENT family: closed.
   E0235: three Bru-adjacent collaterals (Brüchner 5 May 1721; [al/ru]tner 29
   Sept; one opus-unresolvable ludimagister-son entry — illegible is the
   finding).
2. STEPHENS ONE-MAN RESOLUTION (the day's biggest American find): N023
   REVERSED — the 1900 census (media/294, engine-verified) puts OUR Harry x
   Rebecca x May(3) x Harry N.(4/12) in NEW ALBANY Ward 6; his own SS-5
   (index) gives b. 1 Apr 1871 New Albany + parents WILLIAM G STEPHENS x
   FELINDA JOHNSON; the 1880 household (media/296, index-read) is Wm. H.
   Stephen (50, England) + Filinda (47, Ohio) + Harry (8); the 1957 DEATH
   CERTIFICATE captured + verified (media/305: d. 14 Apr 1957 St. Edward's
   Hosp.; retired iron worker; informant wife MARGARET; burial 17 Apr 1957
   Fairview Cem.) → E0237 CONFIRMED. Second family documented (1930 census
   media/295: wife Anna 23; Frank 13, Mary Lee 8, Wm E 2, Grant 0; Esther
   Salkeld's 2021 obit text). NEW PERSONS P0181-P0185: Felinda (ahn 45 held
   PROBABLE), Louisa Brunton (ahn 53 PROBABLE), James F. Brunton (b. June
   1859 — the obit lead LANDED), Ada M. C050 tracks the wives sequence
   (Rebecca/Anna/Margaret). Harry's confidence LEAD→PROBABLE; Hugh+Artamesia
   candidate-parents lead DEAD.
3. 1855 MARRIAGE DEBT CLOSED: FS film 3:1:3QSQ-G9XF-JYWZ img 99 captured at
   3x (media/298), engine-read: 'Wm Walker x Mary Murphy, age 24 / 2[0?],
   June [28] 1855'. E0244 CONFIRMED (image + 2 indexes). Ancestry 61372 has
   NO Jessamine in its 106-county browse (N034, evidence media/306).
4. BRUNTON HOUSEHOLD (E0242 CONFIRMED, media/299 image-verified): Noah L.
   (52, IN) + LOUISA (44, OHIO — Noah's wife NAMED for the first time) +
   James F. (21) + Ada M. (14) + Gilbert A. (12). C047 (Larma/Louisa) got
   disambiguating context: Gilbert's MOTHER was the Louisa.
5. SAM WALKER 1910 household (E0243 CONFIRMED, media/300): wife Bettie;
   Walter 15, Ellie 13, Louis 6 + Ella/Clarrie/Ethel. INDEX says Sam's father
   b. TENNESSEE (image column unresolvable) — new datum on the W.W. Walker
   origin question, PROBABLE, unresolved.
6. NEGATIVES: JJ 27 Nov 1908 zero Walker (control-proven); 4 Dec 1908's one
   hit = a spelling-champion list NOT a death notice (media/297, engine
   read); Frank-of-Concord-CA not in CA indexes (N036; the 1908 Frank died
   Riverside/Calimesa; two-Franks hazard documented).

### ENGINE/TOOLS STATE (carry forward)

- KWS STILL DOWN (HTTP 400 incl. control words, 12:10 4 Sep) — Transkribus
  list endpoints now 404/405 too; the four 03168 HTR uploads' docIds were
  never logged, so their server-side transcripts are unreachable — MOOT for
  B-band (E0232 already read locally) but KWS remains dead until fixed.
- The g12 drivers: scratch/g12_bands.py (60-band sweep pattern),
  scratch/g12_followups.py (decisive+verification queue pattern) — REUSE.
- Newspapers.com scoped-search method proven: browse URL -> search-within
  input.form-control -> requestSubmit; hits API gives match pixel coords
  (x,y,w,h on the page image); SVG transform math pans the viewer exactly.
- FS film deep-link route proven: record ark -> VIEW ORIGINAL DOCUMENT ->
  screenshot at zoom (img99 3x readable). Ancestry tile capture proven on
  1222/6238-class pages incl. 60716 death certs (native res).
- The E0200-derived second control FAILED calibration (projection splits
  cursive wrongly; word-width inconsistency) — single-control Georgi runs
  remain the standard (legal + stabler).
- Id discipline learned the hard way: NEVER hand-pick P-ids; idmap mints
  them (build.py). Hand-added persons without ahn should get ids ABOVE
  idmap.next at the time (this session's P0181-185 are stable; duplicates
  were cleaned from idmap).

### FIRST MOVES NEXT SESSION

1. C049 RESOLVERS (both routes, rule 11): (a) Familienbuch Tafel hunt —
   E0232's 'Johannes/Margareth' cites Tafel 20/26/51...; Tafel-to-sheet
   mapping is E0104's unsolved problem; (b) the shepherd's BURIAL in
   03159/03160 deaths (a death entry may name parents/age); (c) the Maria
   marriage (1749-51) in 03159 frames from 04_0031 — fills 2642-2643
   regardless of C049.
2. 1880 STEPHENS CENSUS ROW RE-READ (the slots 44/45 confirmer): media/296 is already captured — re-slice it as FULL-WIDTH HORIZONTAL bands (~3904x1500, ~3MP each, ~3 bands) instead of the failed vertical strips; read with the Georgi control; verify 'Wm. H. Stephen head / Filinda wife / Harry(8) son'. Success = raise William (P0185) and Felinda (P0181) links to CONFIRMED and set ahn 44/45.
3. 1910/1920 Stephens censuses (C050 wives sequence) — one search each.
4. JJ 11 Dec 1908 issue (N032 route) + newspapers.com Frank obit (trial
   clock ~10 SEP — use FIRST). NOTE: the county-register route for Walker
   1908 is now CLOSED (N037, batch B) — the JJ/papers are the only open
   corroboration for E0121.
5. Thomas Hunter parents: Jessamine DEED indexes (grantee/grantor, FS
   catalog) — the CCO land-patent route closed (N038); Madison-Co Hunter
   wills (John/Harmon) remain.

### BATCH B/E LANDED (second deploy, commit bd8b2a5, live-verified)

- WALKER 1908 REGISTER NEGATIVE (N037): the WHOLE 1904-1910 window of film
  994042 read (18 pages enumerated in the coverage object; every engine run
  controls-passed; 0591's one VOID re-run clean). Register structure mapped:
  1876@580, 1904@591-592, 1907@594-595, mixed 1908-10 sheets@598-601 (the
  archivist's own note at 597 says their years are unidentifiable). The one
  W-surname candidate (598 row ~5) decisively resolved to Ida UNDERWOOD.
  CONCLUSION: no Walker entry — the death most likely went unrecorded
  (pre-1911 optional registration). E0121's note updated.
- KY LAND OFFICE (N038): all 32 Hunter CCO-series grants read — none in
  Jessamine/Madison, no Thomas. Private-market land; deed indexes next.
- Documents: media/308 (1908-10 sheet), 309 (1907 page), 310 (land-office
  results). Scorecard after: 154 people · 244 events · 189 documents ·
  50 conflicts · 36 negatives.

## EVERYTHING BELOW from the prior state file still binds

RESUME.md rules all bind (esp. 8, 10, 11, 19, 24, 26). Logins, vault, DNA
sections, method notes, standing reminders — unchanged from the 4 Sep morning
file (see git cc5be46 for the full text; nothing in it was contradicted
except: the queue items completed above, C035 STAYS RESOLVED, N023 now
REVERSED, and the 1855 marriage debt is CLOSED).

## RULE-8 REPORT — 4 SEP PM SESSION

- No pipeline tool (build/publish/integrity/completion/audit/bootstrap) was
  edited. A runtime probe of build.py's id-minting was executed via exec()
  WITHOUT modifying the file. scratch/ additions: g12_bands.py,
  g12_followups.py, register_4sep_pm{,2,3}.py, register_4sep_fixes.py (the
  registration scripts that wrote this batch into record/).
- record/ edits: sources/events/persons/readings/conflicts/negatives/idmap
  per the commit f62cf9e; deploy trees only via publish.py.
- idmap.json: removed three spuriously-minted labels ('william h. stephens'
  x2, 'joannes brünnlein', 'collateral bru-adjacent entries...') created by
  failed builds during the P-id collision repair; next=186. No real person's
  id changed except the five new ones (P0181-185, stable).
