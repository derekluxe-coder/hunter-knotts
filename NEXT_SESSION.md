# NEXT SESSION — read this first (rewritten 4 Sep by the recovery session; archives: NEXT_SESSION_3SEP_PARALLEL.bak + the older *.bak set)

RESUME.md rules all bind. `python publish.py` said READY on 4 Sep with the
scorecard: 149 people · 227 events · 155 imaged documents · 48 conflicts ·
25 negatives · single-witness 184 · multi-source 25 · links verified 8/112 ·
20 CONFIRMED facts rest on narrative/data files (not images) · 16 image-pending
debts. Both sites confirmed LIVE by direct fetch on 4 Sep (dmhtree.netlify.app,
dmhtree-share.netlify.app — 155 documents · 227 sourced facts on each).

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
- **Rotation debt: 4 passwords have transited chat** (2 earlier + FTDNA +
  GEDmatch, 4 Sep). Drafted reminder owed to Derek; on rotation, re-vault.

## FIRST REAL JOB — THE TRAY RECONCILIATION, THEN FILING

1. Machine-compute the still-unfiled list: diff the OK targets in
   `scratch/vision_test/engine/runs.json` against `record/readings.json`,
   `record/verification_ledger.json` (8 audit_overrides already: E0047, E0001,
   E0132, E0187, E0188, E0210, E0155, E0091), batch 7/8/9 outputs, and
   `record/sources.json`. Link each run to its source image via
   `engine/audit_jobs.json` and `scratch/c035/*_jobs.json`. Commit the list
   BEFORE filing. Likely leftovers (VERIFY, do not trust): the audit2 runs
   beyond the 8 ledger upgrades, audit1 fanout scans, the 2 OK c035
   burial-window reads, tg-idx-0004-right-bru.
2. File leftovers in small batches through the gates (batch 6/7/8/9 pattern,
   `scratch/register_c025_batch6.py` is the template): sources.json →
   events.json (quote+basis+read_by+reading_id) → persons.json →
   readings.json (crop coordinates; `crop.py --check` must regenerate) →
   conflicts.json if a read disagrees. After EVERY batch:
   `python publish.py --deploy --verify-live`, commit, report before→after
   counts from `record/.last_scorecard.json`.

## THE QUEUE AFTER THE TRAY (cheapest first; carried from 3 Sep minus the done)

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

- FTDNA: authenticated pull PROVEN (kit B1292028; ~8,914 Family Finder
  matches logged 28 Aug). Pull the match list through the engine path.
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
