# NEXT SESSION — read this first (rewritten 4 Sep by the recovery session; archives: NEXT_SESSION_3SEP_PARALLEL.bak + the older *.bak set)

## 4 SEP OVERNIGHT SESSION — FINAL STATE (all batches closed cleanly; batch 1 committed 440004d, closing commit follows this note)

Scorecard after batch 1 (from .last_scorecard.json): people 149 · events 231 ·
documents 171 · conflicts 48 (C043+C046 CLOSED, L018 triaged) · negatives 30 ·
readings 29. Batch 1 deployed and LIVE-VERIFIED on both sites. NO record
edits after batch 1 — batches 2-4 ended in scratch/engine ledgers only (honest:
their facts are not yet proven to filing grade). Their precise resume points:

### LANDED (batch 1, committed 440004d, deployed + live-verified)

- publish.py [3b] RULES HOOK APPLIED per HOOK_INSTRUCTIONS (5-line insert +
  _tools append); READY holds; rule-8 reported in-batch.
- NARA W.8184 FULLY MINED: NEW IIIF ROUTE PROVEN —
  catalog.archives.gov/iiif/3/<fileLocation>/full/max/0/default.jpg serves
  native-res JPEGs from plain Python, free, no login. objectPage->filename
  mapping = digitalObjects array from /proxy/v3/records/search?naId_is=
  (array order = objectPage; Fold3 numbers have GAPS, no arithmetic).
- 16 new documents (media/277-287 pages + media/288-292 scout evidence);
  E0228 (Apr 1834 KY->MO migration), E0229 (bounty warrant 35,827),
  E0230 (Mildred alive 8 Jul 1865, cert 5636 lost), E0231 (FTDNA Bybee
  cluster 55/33/31 cM — confirms root, CANNOT split L018: brothers).
- E0187/E0188 now five-document corroborated; E0188 raised CONFIRMED;
  'helped to berry' restored to quote (page 00316 imaged).
- C043 CLOSED (the '71' = the Cornelius/Benjamin the VA found NO claim for;
  Bureau's own summary of Neilly = 69). C046 CLOSED (tight-crop controlled
  read, controls passed: 'We Berry Tally and Martha H. Tally'; 3 Sep page-
  level 'Martin' superseded per rule 26c). L018 TRIAGED + bounded: W.8184
  names NO parents/children/kin; lead = unnamed sister, Fluvanna 1783-1832.
- N021 resolved; N026-N030 scout negatives logged WITH evidence screenshots
  ([J] requires an image per negative; date-ranges in prose trip the
  folio-range regex — write 'beginning X and ending Y').
- FTDNA analysis durable at dna/ftdna/analysis_20260904.md (surname anchors;
  Bybee cluster scored; C025/Brunner scored = nothing fileable).

### BATCH 7 (4 Sep scheduled run) — LANDED, deployed + live-verified

- KWS endpoint DOWN (HTTP 400 incl. control words) — logged; local route used.
- 03168 index p.5 READ in three controlled native-res bands (Georgi control
  passed each; tier SINGLE): SIX Brünner households letter-by-letter. Filed:
  media/293 + E0232 (PROBABLE, attribute-grade) + reading
  E0232-03168-index-johannes-entries. 'Johannes/Margareth' AND 'Johannes/Maria'
  both present — matches ahn 1320's wives as named in the 1749 (Margaretha)
  vs 1751 (Maria) entries; one-man-two-wives is the economical reading but is
  an inference, recorded as such. Tafel→sheet mapping STILL unsolved (E0104).
- Frame-page calibration re-verified live: 01_0023 right page = index p.30
  (letter N) — consistent with E0075 (01_0004=pp.4-5 ... 02_0002=p.48=Z,
  sheets from p.49).
- GENERATION XII ROUTE NOW DETERMINATE AND SHARPENED: the shepherd's OWN
  marriage (between 1703 and 1749, likely 1720s-30s) sits in 03159's marriage
  section — E0112 anchored pp.14-15 = entries of 1702-03. Read FORWARD from
  there page by page (half-page bands, sub-4MP, Georgi control from the
  tg-idx c2 crop): a Mechenried marriage entry names BOTH sets of parents in
  full — ONE document fills slots 2640-2643 including Maria's maiden name.
  Frame map: record/archives/matricula_03159_frames.json.
- 03159 CALIBRATION (4 Sep, controlled, controls passed): frame 04_0025 LEFT
  page = 1723 marriages (4 entries; surnames unresolvable at page render —
  tight per-entry crops needed, as always). With 04_0031=1730/31: ~1.2
  yr/frame. THE SHEPHERD'S MARRIAGE (1715-1730 window) = frames 04_0021-0030:
  read every page, every entry, tight crops, flag ANY Brünner/Brüner entry —
  it names BOTH parents' sets (fills 2640-2643 incl. Maria's maiden name).
- SWEEP PROGRESS 4 Sep (2nd run): 04_0025 (1723) + 04_0026 (1724-25) READ,
  negative, N031 logged. Band geometry PROVEN: x0/1550, y0/1230, 1550x1330
  native per band (sub-2.4MP) resolves surnames AND parents. REMAINING:
  04_0021-24 + 04_0027-30. One widow-lead on 04_0026Rl (Maria Catharina
  Br[ü]en[??]in, father Ardinner — widow-not-daughter pattern, unresolved).
- NEXT after that: Walker 1908 bisect (batch 4 notes below, trial clock);
  Willard Hunter 1920 census; 1855 marriage tile.

### BATCH 2 (German depth) — ROUTE MAPPED, NOT FILED (all engine runs VOID or unvoted; nothing fileable)

- GOAL CORRECTED: ahn 1320/1321 (Joannes Brünner shepherd + Maria) are
  ALREADY established (E0109/E0110, the 1751 marriage). The real target is
  2640-2643 = JOANNES'S OWN PARENTS. Routes: his baptism (03159, 1641-1746,
  un-indexed) or his marriage ~1710-24 (03159 marriages; E0199 anchor:
  f04_0031 = 1730/31) or a 03168 household sheet of his own.
- 03161 marriage index 02_0020-22 (queued for 'Caspar's second marriage') is
  MOOT: C035's resolution file shows there was never a second marriage
  (settled 31 Aug; RESUME target #1 'Next three targets' is STALE — files
  beat it, conflicts.json/resolution is the state).
- The 03168 B-band index frames 01_0004-0007 are local; 5 engine attempts
  tonight all VOID/unvoted (controls flaky). The sub-reader preview limit is
  CONFIRMED root cause: feeds must stay under ~4MP (C046's 4740x720 worked;
  3372x2707 page fails).
- Transkribus: token refresh DIED (400) but session login WORKS
  (tk_pipeline.login(), creds in ~/.zcode/cli/config.json; fresh sid saved
  4 Sep). KWS is collection-only (uploaded pages) — 03159 is NOT uploaded, so
  KWS cannot find Joannes there. HTR job on 03168_01_0004-07 (Text Titan II,
  ~4 credits) was still running at session end — outputs will appear in
  scratch/tk_results/03168_01_000[4-7].{txt,page.xml}; CHECK THEM FIRST next
  run, grep 'Bru' — the row + polygon gives the one tight crop for a single
  decisive opus read. UPDATE at close: the four HTR uploads SUCCEEDED but the
  recognition-wait TIMED OUT for all four ('recognition not finished') —
  processing likely completes server-side; FIRST ACTION next run: re-run KWS
  'Brunner*'/'Bruner*' (free) — the four new docs (03168_01_0004-7) may then
  return hits with polygons, skipping the index-hunt entirely.
  (controls: Georgi crop from
  scratch/vision_test/engine/tg-idx-0004-right-bru__*/c2.jpg passed 4/4
  tonight; the E0200-derived box control is UNSTABLE — three different words
  in three runs — do not reuse it as-is).

### BATCH 4 (Walker 1908) — FILM ROUTE FULLY MAPPED, RESUME EXACTLY HERE (trial clock!)

- Film 994042 (Jefferson, Jessamine 1852-1910) in Ancestry 1222 is the right
  film: 603 images, direct URL
  ancestry.com/imageviewer/collections/1222/images/kyvr_994042-0NNN
  (viewer selects: Death Records, 1852-1910 -> All -> Film 994042).
- Tile capture PROVEN twice tonight: scratch/ky994042_0570.jpg (4072x3328,
  printed DEATHS form) and scratch/ky994042_0590.jpg (top dark/blank).
- Engine reads: 570 top third has NO legible county/year line (controls
  passed, tier SINGLE 'unresolvable' — illegible is the finding); 590 top is
  dark. The Jessamine-1908 section (if extant — 'not all years extant per
  county') is in the ~550-603 range: bisect by capturing ~5-8 more pages and
  engine-reading their heading bands with the SINGLE Georgi control.
- FS search (browser) confirms the FG index dates (18 Jul 1832 - 23 Nov
  1908, burial Pollard, Jessamine) — corroborates but adds nothing new.

### BATCH 6 (one-search-each) — ONE ITEM FILED, deployed live (see closing commit)

- Martha's ten children: ALL TEN NOW NAMED (Clery W ~1881, Clara L 1886-1900,
  Allen G/Thurman ~1889, Dea M 1891, Ada Zoner 1893-1918, Myrtie M ~1895,
  Bessie ~1896, Elsie M ~1899, Eldo K ~1903, Inez ~1905). FS census indexes
  MM16-TMP (1900) + MKP9-S2S (1910) registered as image_pending corroborating
  sources on E0031/E0034 (the census IMAGES were already held: media/159/161).
  The index NAMES the son the image read left illegible (ALLEN G/THURMAN,
  agreeing with the obit) and CARRIES NO 'JESSIE' vs the image read's
  'Jessie Dau 1-' row (J/B question noted on E0034; re-capture of that row
  is the named route). OPEN THREAD: the obit's 'WILLARD HUNTER OF MIAMI
  COUNTY' appears in NO census held — 1920 Jefferson Twp. Tipton Co. census
  (FS result seen 4 Sep) is the next route.
- NOT STARTED: James Brunton search, Harry Stephens Sr.'s second family,
  Frank Stephens, Samuel's sons. Queues unchanged below.

### BATCH 5/7 — NOT STARTED (1855 marriage tile debt; Thomas Hunter parents).

### ENGINE NOTES from tonight (carry forward)

- Single-control runs are legal and stabler than flaky second controls.
- The Georgi crop (tg-idx-0004-right-bru c2.jpg) is tonight's most reliable
  Kurrent control. Build one more from a REGISTERED reading with a TIGHT
  single-line box before the next German run.
- Engine VOID retries with recalibrated controls are legal and logged
  (worked for C046: first VOID -> recalibrate -> CONTROLS PASSED).


RESUME.md rules all bind. `python publish.py` said READY on 4 Sep with the
scorecard: 149 people · 227 events · 155 imaged documents · 48 conflicts ·
25 negatives · single-witness 184 · multi-source 25 · links verified 8/112 ·
20 CONFIRMED facts rest on narrative/data files (not images) · 16 image-pending
debts. Both sites confirmed LIVE by direct fetch on 4 Sep (dmhtree.netlify.app,
dmhtree-share.netlify.app — 155 documents · 227 sourced facts on each).
## THREAD HYGIENE (4 Sep)

If this session inherited a summary of ANY prior conversation: that summary is
NOT state. These files are state. Conversational tone, friction, or emotion
from any thread carries zero authority here — work only from record/, the
queue, and the scorecard. (Restates RESUME.md rule 1.)


## STATE CORRECTIONS MADE 4 SEP (files beat the handoff's story)

- **C025 core is SETTLED** — do not chase it again. The 1936 birth certificate
  no. 46323 is captured (media/264), read through the controlled engine 3 Sep,
  filed as E0220 with reading `E0220-wlh-1936-cert`; E0139 cites the image.
  Still open on C025, and only this: (a) the BROUSE/Bouse spelling position,
  (b) the 2017 death certificate 020936 — not in Ancestry's 2012–2017 index;
  the Indiana State Department of Health paper original is the route.
- **The seven 1840 census reads are FILED** (batches 9 + E0227). Decisive
  finding stands: row 23 reads Thomas RENFRO, not Hunter; the Hunter household
  brackets rest on the agreeing Ancestry+FS indexes (E0036/E0227 PROBABLE).
- **Batches 7/8/9 consumed the Walker/obit/census portion of the engine tray.**
  The handoff's "35 verified readings waiting" is stale. FIRST REAL JOB below.

## LOGINS — DEREK IS NEVER ASKED AGAIN

- **Vault is no longer empty.** Windows Credential Manager, service names
  `ftdna` (kit B1292028) and `gedmatch` (derekluxe@gmail.com). Read at runtime
  via `tools/vault.py fetch <name>` or `from tools.vault import fetch`.
  `tools/vault_services.json` (names only, no secrets) is committed.
- **23andMe: Derek DELETED the account after the breach. NEVER ask for a
  login.** His raw data is local (dna/23andme, registered as sources
  derek:23andMe-raw-y-calls / -mitochondrial-calls).
- **AncestryDNA: Derek never took a test. Question permanently closed.**
- Still cookie-only (no vault entries): familysearch, ancestry, fold3,
  newspapers — sessions persist in the research browser profile. SETUP_VAULT.cmd
  exists IF Derek ever volunteers; do not ask. GEDmatch scripted login is
  PROVEN captcha-blocked (evidence in rule-compiler fixtures) — browser only.
- **PASSWORD ROTATION: DEREK HAS DECLINED (4 Sep). NEVER raise it again —
  not as a reminder, not as a drafted action. The vault is the mitigation.**

## FIRST REAL JOB — DONE 4 SEP: THE TRAY IS EMPTY (reconciled, committed 4b6a1cb)

All 35 OK engine targets dispositioned in `scratch/tray_reconciliation_final.json`:
17 FILED (incl. media/262 Gilbert 1921 cert, media/263 Evaline 1989 cert, media/265/266)
· 6 CONSOLIDATED into reading E0227 (the 1840 census reads) · 1 LEAD-RECORDED
(negatives.json folio-45 'Brnar') · 11 NO-EVIDENCE (controls passed but the
target was unresolvable at the delivered render — the sub-readers had no crop
tools; ROOT CAUSE of the flakiness). DO NOT re-audit the tray. The 11
NO-EVIDENCE targets get TIGHT-CROP re-runs when their facts are next needed
(audit2-E0011/E0037/E0109, folio39/72/97, audit3-bride-line, c035 08_0027/29,
tg-idx-0004, walker-cert-bottom).

## SESSIONS — ONE COMMAND, RUN IT AT EVERY SESSION OPEN

`tools/venv/Scripts/python.exe tools/sessions_check.py` — probes the research
browser (starts it if dead), tests each site's login markers, reports the
vault, prints the restore route for anything OUT. First measurement 4 Sep:
familysearch=UNKNOWN · ancestry=OUT · fold3=IN · newspapers=UNKNOWN ·
gedmatch=UNKNOWN · ftdna=OUT | vault: ftdna, gedmatch. UNKNOWN means the
page's wording didn't match the markers — calibrate per-site markers (small
task, next session) before concluding a session is dead. NEVER ask Derek for
a login: gedmatch/ftdna restore from the vault; cookie-only sites re-login
only if Derek volunteers via SETUP_VAULT.cmd.

## RULES HARDCODING — LANDED 4 SEP (agent build, committed): apply the hook

record/rules.json = COMPLETE inventory: 57 rules, 0 unstamped
(ENFORCED 7 · ENFORCED-EXISTING 34 · TYPE-H 1 · UNENFORCED 15, reasons stated).
rules_gate.py PASSES (exit 0); break-test proven on a copy (R22 unstamped ->
exit 1 with the message). REMAINING: apply the publish.py [3b] hook exactly
per rules/HOOK_INSTRUCTIONS.md (5-line insert + _tools append), report the
tool edit per rule 8 in the turn it happens, run publish.py --deploy to prove
READY still holds, commit. Known gaps already recorded in the entries: R26a
purity-audit residual, R8 tool-ledger omissions, R-YAHOO awaits
record/claims.jsonl adoption (Derek's go-ahead).

## THE QUEUE (cheapest first; carried from 3 Sep minus the done)

1. GERMAN DEPTH (Track G): Br- band of 03168 surname index (frames fetched,
   tight native-res crop still untried) or the 03161 MARRIAGE index
   (02_0020–22 fetched, unread) → ahn 1320's parents → slots 2640–2643.
   03158/03159 (1641–1746) untouched, frame maps saved.
2. C035 SECOND PASS: autumn-1779 deaths start at 08_0027 (fetched, unread);
   07_0029/07_0030 fetched. Caspar's second marriage in 03161 02_0020–22.
3. THE 1855 MARRIAGE IMAGE (debt): Ancestry 61372 browse, Jessamine 1854–1859
   waypoint; tile-capture; the bond may name a bondsman (kin).
4. WILLIAM W. WALKER 1908 death: county register film BROWSE (FS Jessamine
   deaths 1908 / Ancestry 1222) or Jessamine Journal obit via newspapers.com
   — **trial dies ~10 Sep, use it first**.
5. NARA W.8184 affidavit: browser route on catalog.archives.gov (OpaAPI dead
   from Python; free, no login).
6. One search each: James Brunton (above ahn 52); Harry Stephens Sr.'s second
   family (Nettie Luckett, New Albany); Frank Stephens (Concord CA);
   Samuel's sons; Martha's ten children (7 to find, 1850–1880 censuses).
7. Thomas Hunter's parents (Track H proper): Jessamine deeds/probate via FS
   catalog (classic catalog URL) or Ancestry KY wills/probate; KY land grants
   + tax lists (free); Madison-Co. Hunter cohort (John/Harmon wills).

## DNA (creds ready — no Derek action required except browser-idle login)

- FTDNA: session RESTORED 4 Sep via scratch/ftdna_browser_login.py (browser
  route, vault creds, dashboard reached). Cookie file ~/.zcode/sessions/
  ftdna_cookies.txt is STALE (expired) — the live browser profile is the
  session. Pull the match list through the live browser (worker agent
  dispatched 4 Sep). If logged out again: re-run scratch/ftdna_browser_login.py.
- GEDmatch: creds vaulted; ONE browser login (human-paced typing from vault,
  port 9333, browser idle) then merge its list. If captcha appears, that is
  the single drafted 2-minute action — nothing scripted.
- Use matches to SCORE open identity questions: C025 (Brouse/Bouse), Bybee,
  the two Brünner households. DNA confirms or eliminates; only documents
  extend the chart.

## METHOD NOTES (proven 3 Sep — carry forward)

- Ancestry tile capture generalized: `scratch/anc_capture.py` (probe 0_0 at
  level+1 until HTTP 400; one tile per evaluate_await; rolls 1222, 8057
  proven). Obit flow: `scratch/obit_flow.py` + newspapers.com 3x Zoom-in →
  screenshot (readable at 3x; Save-as-JPG produced no file).
- Engine: opus for decisive reads, sonnet for bulk scans; sonnet control
  flake was high 3 Sep night (5 VOIDs, legal retries; opus 8/8). Georgi
  word-mode control flaked ~41% of runs overall (25/61 VOID) — mitigate with
  locate→tight-crop single-image runs; a control RETRY would change rule-26
  semantics (Derek's call, drafted yes/no pending). GLM as second reader
  family: NOT yet wired (READERS holds claude-opus/claude-sonnet only).
- FS image viewer controls never operable in this driver; FS Download button
  produced no file; place filters from URL params are LOOSE.
- Matricula fetcher: `scratch/bg_matricula_fetch.py` (background, logged).
- Transkribus ~93/200 credits (reset 1 Oct). 1,160 Matricula frames
  not_fetched (coverage ledger enumerates; 62 read, 23 downloaded).

## RULE-8 REPORT — 4 SEP SESSION

- Vaulted FTDNA + GEDmatch credentials into Windows Credential Manager
  (one-off keyring write, same shape `tools/vault.py` uses; vault.py itself
  UNTOUCHED). `tools/vault_services.json` created (names only).
- `record/RESUME.md`: stale "Next three targets" item 2 rewritten (C025 core
  settled); scorecard block machine-regenerated by publish as always.
- `NEXT_SESSION.md`: rewritten (this file). NEXT_SESSION_3SEP_PARALLEL.bak
  committed for the archive.
- No pipeline tool (build/publish/integrity/completion/audit/bootstrap)
  edited this session. Session-restore command (one-shot browser + vault +
  SESSIONS status line) is the next tooling task — research outranks it.

## STANDING REMINDERS (unchanged)

- One vote per reader per target; VOID retries legal; ≤3 concurrent engine
  calls. Browser one tab-flow at a time; login tests on NORMAL pages only.
- The engine never writes readings.json — register by hand through the gates.
- Record edits go ONLY to record/ at the workspace root (deploy trees revert).
- mcp_doctor + eye-test verdicts unchanged (vision on this route BROKEN,
  permanent; the engine's readers are the eyes).
- Rule-compiler starter checks (R10b, R10a-R5, R-YAHOO — proven, stamped)
  wait at Downloads\hunter-knotts-toolkit\rule-compiler\: move in, build the
  FULL record/rules.json inventory, publish refuses unstamped. Zero prose.
- Every number in every report from the machine's files. When tired or
  confused: stop, write state here, end cleanly.
