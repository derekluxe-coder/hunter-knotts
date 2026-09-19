# MASTER CAPTURE INVENTORY — GEDmatch Tier 1 + FamilyTreeDNA
**Compiled 18 Sep 2026 from verified documentation, not memory.**
This is the checklist the DNA capture must complete against. Every item gets a
MANIFEST row: file, SHA256, capture time (UTC), status (captured / view-only+ screenshot /
N-A+reason). The live logged-in tool catalog (screenshot-archived) is ground truth and
overrides this document where they differ.

## GEDmatch — Tier 1 (paid; Derek upgraded 18 Sep 2026)

| # | Tool (verified name) | What it yields | Route | Output |
|---|---|---|---|---|
| G1 | One-to-Many — Classic Version | Full match list: kit, name, email visible to user, cM, segment count, predicted gen | Tier 1 → Download button | CSV |
| G2 | Matching Segment Search | EVERY shared segment with every match: chromosome, start, end, cM, SNPs | Tier 1 → results → download | CSV |
| G3 | Triangulation | Segments where 2+ of your matches also match each other (triangulated groups) | Tier 1 → kit# → run → download | CSV |
| G4 | Clusters, Single Kit input, Basic Version (Genetic Affairs) | Match clusters = family piles; grid diagram + data | Tier 1 → kit# → run → download link | ZIP (HTML diagram + CSV) |
| G5 | Clusters With AutoTree, Closest to Single Kit | Clusters + automatic tree/common-ancestor analysis | Tier 1 → run → download link | ZIP (HTML + CSV + tree tabs) |
| G6 | AutoSegment Triangulation Cluster (3D) | Clusters built on triangulated segments | Tier 1 → run → download link | ZIP |
| G7 | AutoCluster Endogamy | Cluster variant for intermarried populations | Tier 1 → run → download link | ZIP |
| G8 | Multi-Kit Analysis (matrix + tag groups + segment view) | Compare selected kits side by side; tag groups | Tier 1 → select kits → run | matrix/table — verify export live; screenshot minimum |
| G9 | Common Ancestor Search (added ~2024) | Shared ancestors between your tree and matches | Tier 1 → run | verify live; CSV if offered, else screenshot |
| G10 | (verify live) 3D Chromosome Browser, if present in current catalog | visualization | Tier 1 | screenshot |
| G11 | FREE: One-to-One Autosomal Compare (per key pair) | segment detail vs a specific match | Free tools → Download button | CSV |
| G12 | FREE: X-DNA One-to-One (per key pair) | X segments vs a specific match | Free tools → Download button | CSV |
| G13 | FREE: Are Your Parents Related | yes/no + segments | Free tools | screenshot |
| G14 | FREE: Admixture/heritage (any calculator) | ethnicity estimate | Free tools | screenshot (completeness only) |
| G15 | GEDCOM upload (approved by Derek) | powers AutoTree/common-ancestor + tree matching | upload hunter-knotts.ged | confirmation + enables G5/G9 |
| G16 | Own kit info page | kit metadata | dashboard | screenshot |

## FamilyTreeDNA (free account, transferred kit B1292028)

| # | Item | What it yields | Route | Output |
|---|---|---|---|---|
| F1 | Match list download (restored Aug 2024) | all ~9k matches: names, match date, relationship range, shared cM, longest block, more | button top-right of Family Finder match list | CSV |
| F2 | Chromosome Browser → "Download All Segments" | EVERY shared segment: match, chromosome, start, end, cM, SNP count (build 37) | Autosomal DNA Results and Tools → Chromosome Browser → download all | Chromosome Browser Results.csv |
| F3 | Endpoint JSON refresh (project's proven technique, Sept 4 precedent) | ~60 fields/match incl. data NO button gives: emails, eKit, profile URLs, testsTaken, ancestor names+countries, notes, X data, haplogroup labels | POST /my/familyfinder/matches/search, in-page fetch, session cookies (ftdna_pull.py pattern) | matches_YYYYMMDD.json + CSV twin |
| F4 | Shared matches / In-Common-With | who matches whom — NO official bulk export (verified) | options: (a) Genealogy Assistant extension adds CSV button; (b) endpoint batch via commonFilterType/matchEKit; (c) derivable from F2 segment overlap | JSON per anchor or extension CSV |
| F5 | Matrix tool (max 10 kits, view-only, no export — verified) | pairwise match grid for selected 10 | run per group | screenshot |
| F6 | myOrigins ethnicity (view-only, no export — verified) | percentages | dashboard | screenshot |
| F7 | Own raw-data file re-download | genotype file as FTDNA formats it (redundant with 23andMe original; completeness only) | settings → download raw data | txt.gz (optional) |
| F8 | Dashboard Y prediction (transfer-inferred R-SRY2627) | his predicted branch | dashboard | screenshot |
| F9 | mtDNA sections | none — no mt test at FTDNA | — | N/A + reason |
| F10 | Hunter surname project (join approved) | surname-project roster, lineage groups, any Big Y Hunters = the $449-saver | join → project pages | HTML + screenshots |
| F11 | FTDNA Discover public pages (R-SRY2627 branch) | haplotree context, ages, ancient connections | public URLs | saved HTML |

## Filing plan (conventions from Sept 4 precedent)
- dna/gedmatch/<tool>_YYYYMMDD.(csv|zip|png) ; GEDCOM upload confirmation
- dna/ftdna/matches_YYYYMMDD.json + .csv ; segments_YYYYMMDD.csv ; icw/ ; matrix_*.png ; project/ ; discover/
- MANIFEST.md: every row above → file, SHA256, UTC, status. Absence must be WRITTEN DOWN, never silent.
- README.md plain-English index + paste-ready provenance block for the orchestrator.
- md5 manifests of record/ + dna/ before/after (already taken: scratch/dna/_pre_gedmatch_capture_20260918.md5, 45 files).
- record/ untouched (gated). Git: surgical add of new files only; commit; push origin main (repo confirmed PRIVATE via unauthenticated API 404).

## ADDENDUM — second research sweep, 18 Sep 2026 (verified, not memory)

### New GEDmatch items
- **G17. "People Who Match Both (or 1 of 2) Kits" — FREE.** The cross-platform
  shared-matches tool: enter two kit numbers, get three boxes (match both / only
  kit 1 / only kit 2). This is pairwise ICW on GEDmatch. Run for key pairs
  (own kit vs each top match); results table — verify export live, screenshot minimum.
- **G18. GEDCOM upload + comparison (FREE tools).** GEDmatch began as a GEDCOM
  comparison site; upload hunter-knotts.ged and use the tree-comparison tools.
  Verify exact current tool names live.
- **G19. Phasing utilities** — N/A without parental kits; list with reason.
- **G20. CATALOG SIZE GROUND TRUTH: 13 free + 15 Tier 1 tools** (DNAeXplained,
  Dec 2025). The live logged-in enumeration must account for all ~28; every one
  gets a manifest row (captured / view-only / N-A+reason). Nothing unlisted.

### Key correction from this sweep
**On GEDmatch, the shared-matches gap IS covered in bulk by the paid month:**
the Tier 1 Triangulation output (G3) shows, per segment, which of your matches
match each other — that is the ICW data, downloadable. Plus G17 gives it
pairwise for free. The "no bulk ICW" limitation applies to FTDNA only.

### New FamilyTreeDNA items
- **F12. Public Y-DNA haplotree JSON** (familytreedna.com/public/y-dna-haplotree)
  — ~110k branches with countries + surnames per branch; serves JSON publicly
  (no login). Capture the R-SRY2627/M167 subtree. Community parser exists
  (GitHub RandyHarr/JSON-Haplogroup-Tree-Parser).
- **F13. Public mtDNA haplotree** — same idea for H13 context.
- **F14. Y-DNA Discover per-haplogroup reports** (discover.familytreedna.com —
  public): Time Tree, countries of origin, surnames, ancient DNA, notable
  people for R-M167/SRY2627. Save pages/JSON. (Extends F11.)
- **F15. Family Matching (paternal/maternal buckets)** — requires linked
  relatives/tree; Sept capture had bucketType null = not activated on this
  account. Verify state live; screenshot or N/A+reason.
- **F16. "Advanced Matching"** — legacy combined-test search; verify live in
  menu; likely N/A for an autosomal-transfer-only kit.

### New extraction ROUTE for the one FTDNA gap
- **Route D: DNAGedcom Client** (desktop app, nominal monthly fee ~$5) —
  automates FTDNA matches + segments + **ICW** downloads (and GEDmatch
  segment/ICW with Tier 1). Polished third-party alternative to Route B
  (endpoint batch). Optional; decide at capture time.

### Updated ICW coverage map
- GEDmatch: bulk via Triangulation (Tier 1, in the $15) + pairwise via G17 (free) — COVERED.
- FTDNA: PRIMARY = Route B (endpoint batch, project-proven, pre-staged script
  with recorded-or-refused gate). Route A (Genealogy Assistant extension) is
  DEMOTED per claims audit: it is PAID ($3.95/mo after 30-day trial — I wrongly
  called it free) and its shared-match CSV is documented for ANCESTRY, not
  confirmed for FTDNA — verify before ever buying. Routes C (derive from
  segments) and D (DNAGedcom $5/mo, price to re-read from their Subscribe page) remain alternates.

### Sweep 3 additions (verified 18 Sep 2026)
- **G21. "Archaic DNA Matches" tool (GEDmatch)** — kit vs ancient/archaic DNA
  samples; listed on ISOGG wiki GEDmatch page. Run + save results.
- **G22. "3D Chromosome Browser" (Tier 1)** — ISOGG wiki lists it. Run + screenshot.
- **G23. Admixture utilities, spreadsheet outputs (Tier 1)** — chromosome-by-
  chromosome spreadsheet downloads, not just screenshots. Capture CSVs.
- **G24. Both One-to-Many versions (beta AND classic)** — run and download both.
- **G25. "Find Common Ancestors (MRCA) from DNA Matches"** — exact current name
  of the Tier 1 tree tool (whoareyoumadeof.com, Dec 2022; Kitty Cooper Apr 2024).
- **AUTHORITY NOTE:** no public page enumerates all 15 Tier 1 tools definitively.
  Three reference lists now cross-check the live menu: (1) logged-in menu
  screenshot, (2) this inventory, (3) ISOGG wiki GEDmatch page. Any item on any
  list missing from the manifest = investigated, never assumed away.
- **F17. FTDNA UNLOCK STATE — VERIFY LIVE AND RECORD.** Transferees pay ~$19 to
  unlock all Family Finder tools (chromosome browser, myOrigins, ancientOrigins).
  Full matching (8,919) works on kit B1292028, so an unlock likely was paid —
  but myOrigins/ancientOrigins access must be verified live. If locked: surface
  as a Derek decision in the manifest, never silently skipped.
- **F18. MATCH TREES — new data category.** DNAGedcom Client downloads "the
  ancestors in your matches' trees" from FTDNA (verified, DNAeXplained Jan 2018;
  client uses FTDNA API). Route E for tree extraction; optional subscription.
  GEDmatch side: trees come via our GEDCOM upload + MRCA tool (G25).
- **F19. ancientOrigins (FTDNA Family Finder feature)** — separate from
  myOrigins; compares to archaeological samples. View-only → screenshot,
  pending F17 unlock check.
- N/A confirmed: Y-DNA Ancestral Origins page (requires Y test, none at FTDNA).

### Sweep 4-5 additions (verified 18 Sep 2026, rounds four and five)
- **G26. GEDCOM Comparison tool — DISTINCT from the MRCA tool**: compares the
  uploaded tree against ALL other GEDCOMs on the site for shared ancestors.
  Run both after upload. (whoareyoumadeof; GEDmatch blog "Find MRCA", tool since Jul 2020.)
- **G27. Account state**: four-tier privacy/opt-in setting, kit list under the
  account (findable by email per "user lookup") — screenshot both. Confirmed:
  NO internal inbox exists; contact happens via emails already in the One-to-Many CSV.
- **F20. Advanced Matching — CONFIRMED LIVE** (FTDNA help: Advanced Matches
  Introduction/Guide; under "Additional Tests and Tools"). Cross-test matching;
  with FF-only its yield is limited — run, capture state, likely small.
- **F21. Raw-data route confirmed**: Results & Tools > Autosomal DNA > Download
  Raw Data → "Build 37 Concatenated Raw Data" (official help page). Per-test
  download options (Y/mt) exist but are N/A without those tests.
- **F22. GDPR-style full account export: NO self-service tool** — formal privacy-
  request channel only. Recorded as optional heavyweight route; likely unnecessary
  since all meaningful data is captured by listed tools.
- **F23. HUNTER Surname Project PUBLIC pages — no login needed:**
  familytreedna.com/public/hunter?iframe=ydna-results-overview — ~153 members,
  public Y-STR results organized into lineage groups; per-lineage Discover story
  pages exist (e.g. E-FT279113 x3 members, J-FT286295 x1). CAPTURE IMMEDIATELY
  (public). Key question: does any Hunter lineage group sit under R-DF27/M167 —
  i.e., does the Big Y comparison man already exist?
- **Cross-check**: GDAT import docs confirm the community's canonical four
  extractable categories from FTDNA — matches, segments, ICW, trees. All four
  are covered in this inventory (F1/F3, F2, F4, F18).
- ISOGG wiki direct fetch blocked (HTTP 403) — its tool names enter via search
  citations; the three-list reconciliation net (live menu / this inventory /
  cited catalogs) stands.

- **F22 (REVISED — the way around, verified 18 Sep 2026):** formal access
  requests ARE the bulk-export route, and the channels are published by the
  companies themselves: GEDmatch → gedmatch@verogen.com (their Washington
  Consumer Health Data policy grants access rights); FTDNA →
  privacy@genebygene.com (July 2025 privacy statement; older published address
  ombudsman@genebygene.com). Ready-to-send letters prepared in
  scratch/dna/DATA_REQUEST_LETTERS_20260918.md — Derek sends from his own
  email; ~30-day clock; free. Honest unknown: no public first-person account
  of bundle contents exists for either company; whatever arrives is
  inventoried against the manifest. The only categories a bundle could add
  beyond the 45-item capture are non-genealogical server records (IPs, logs).

### PUBLIC DOWNLOADS — no login, no gate, fetchable any time (verified 18 Sep 2026)
Every URL below was surfaced in search results with visible content; fetch with
the plain web fetcher, save HTML+data under dna/public/, manifest as usual.

**Surname/haplogroup projects (FTDNA public pages):**
- P1. HUNTER project public Y-results: familytreedna.com/public/hunter?iframe=ydna-results-overview
  (~153 members, lineage groups). Check for any R-DF27/M167 Hunter lineage.
- P2. STEPHENS-STEVENS project public Y-results (CONFIRMED PUBLIC):
  familytreedna.com/public/Stephens-Stevens?iframe=ydna-results-overview — members'
  earliest known paternal ancestors; plus ?iframe=ymap. Relevant: ahn 44
  England-vs-Ireland conflict, empty slots 176/177. Known lineage group discussed
  publicly: R1b-FGC36974 (FTDNA forum + genarchivist.net thread).
- P3. KNOTT/KNOTTS project: familytreedna.com/groups/knott — surnames + activity
  pages public; results tab visibility admin-set — VERIFY LIVE. Discover page
  I-FTB39620 lists Knott/Knotts testers (a known Knotts paternal branch).
- P4. R-SRY2627 haplogroup project (his EXACT branch; referenced on Eupedia) —
  verify URL live (likely groups/r-sry2627); public pages + joinable.
- P5. H13 mtDNA project (~705 members): familytreedna.com/groups/mt-dna-h13 —
  public results/background/statistics. Relevant: maternal line, slot 511.

**Branch-history reports (public Discover pages):**
- P6. discover.familytreedna.com/y-dna/R-SRY2627 — 1,476 public members, formed
  ~2350 BCE, TMRCA ~1900 BCE, under R-DF27. Save all report tabs (story,
  countries, surnames, ancient, notable, time tree).
- P7. discover.familytreedna.com/mtdna/H13 — maternal branch, formed ~8000 BCE,
  93 countries. Save reports.
- P8. Discover branch-story pages for Hunter-project lineages (e.g.
  /y-dna/E-FT279113/story x3 Hunter members, /y-dna/J-FT286295/story x1).

**Third-party public trees/context:**
- P9. YFull public tree page for R-DF27 showing M167/SRY2627 (TMRCA ~1700 BCE
  per YFull): yfull.com tree. 
- P10. Public Y + mt haplotree JSON (F12/F13) and Wikipedia R-M167 article.

**Boundary note (the "kindly" limit):** Ancestry, FamilySearch, Fold3,
Newspapers.com are pay-per-view ARCHIVES — mined deliberately page by page under
their terms (the project's standing method), not bulk-download resources. The
lines above are the complete set of public DNA-context downloads.

### API AUDIT (verified 18 Sep 2026 — definitive)
- **GEDmatch: NO API EXISTS — company-confirmed.** GEDmatch staff on their own
  forum (Apr 2025): "We do not have an open API/developer section." The one
  unofficial Python library (github nh13/gedmatch-tools) is Genesis-era (2022),
  upload-oriented, and unmaintained. Conclusion: GEDmatch capture stays
  button/browser-driven; its speed limit is THEIR server tool runtimes, which
  no API would bypass. The $15 month's one-click downloads remain the fastest
  possible route.
- **FTDNA: no official public API, but the internal endpoint family IS the fast
  path — and the project already proved it.** The Sept 4 pull used the site's
  own data endpoint (100 rows/request, ~3s pacing). The same family exposes
  segments + shared-matches endpoints, to be discovered live via the
  established XHR-hook technique (scratch/ftdna_discover.py pattern). This is
  already in the plan (F3/F4) — it is the "API" and it is why FTDNA is fast.
- **DNAGedcom Client** (their docs: "communicates directly with FTDNA's API...
  typically faster") — documented third-party accelerator; optional ~$5/mo
  alternative if the live endpoint route hits friction.
- **Public JSON endpoints (no auth):** FTDNA public Y/mt haplotrees and Discover
  serve machine-readable data directly; community parsers consume them
  (RandyHarr). Near-instant capture for items P6-P10, F12-F14.

### SPEED PLAN — engineered, not assumed (18 Sep 2026)
1. **PIPELINE, don't sequence.** Login both sites → upload GEDCOM FIRST
   (tree tools depend on it) → launch GEDmatch's long server jobs (4 cluster
   variants, triangulation, segment search) EARLY → run the ENTIRE FTDNA
   harvest in a parallel tab while GEDmatch's servers compute → cycle back and
   collect. The two sites are different domains; politeness rules are per-site;
   zero contention. The project's browser worker already supports multi-tab.
2. **Big-page lever (verified-as-tested, outcome to confirm live).** The
   September probes (scratch/ftdna_probe2.py / probe3.py) TESTED pageSize
   500/1000/5000 against the match pipe — but their results were printed, not
   saved, and the pull conservatively used 100/page. Live rule at capture
   start: re-run the 30-second probe; use the largest size that returns full,
   sane rows (verified by totalCount + dedupe + field spot-checks, exactly the
   September checks). Effect: match refresh drops from ~90 requests to ~9/2/1.
   Same data, same spacing between requests — fewer round trips, no sacrifice.
3. **ICW sweep gets the same lever per anchor** (base request confirmed to
   carry commonFilterType + matchEKit knobs in scratch/ftdna_posts.json), and
   runs LAST so its waiting time overlaps manifest/checksum/README writing.
4. **Public ten (P1-P10) run concurrently via the plain web fetcher** — no
   browser, no login, overlaps everything.
5. **Two-wave git commits** — bank public + button files mid-run; final commit
   at close. No paperwork blocks downloads.
6. **Honest floors (not compressible without sacrificing something):**
   GEDmatch server-side compute (their machines), per-request politeness
   spacing (project ToS rule — kept), possible one-tool-at-a-time constraint
   on GEDmatch (live-check: the first job reveals it), and the possible
   one-time human captcha login.
7. **Revised wall-clock estimate: ~1.5-2 hours if the big-page lever works
   and GEDmatch jobs overlap cleanly; ~2-2.5 hours otherwise.** Down from ~3.

### WAVE-2 COMPRESSION (18 Sep 2026 — scripts pre-staged, zero coding on the clock)
- **Pre-staged now:** scratch/dna/ftdna_refresh_2026.py (big-page probe SAVED to
  file this time + full pull, proven September pattern) and scratch/dna/
  ftdna_icw_2026.py (resumable background ICW sweep, checkpoint per anchor,
  2.0s+jitter politeness, hard REFUSE gate until one real ICW request is
  recorded via the XHR hook — no guessed filter values).
- **ICW is now a detached background wave**, finishing unattended while the
  manifest/checksums/README are written; lands as a second commit. Its ~40 min
  comes OFF the critical path entirely.
- **Compressed critical path:** logins (3-8 min) → GEDCOM upload (2) → launch
  GEDmatch long jobs (5) → full FTDNA block incl. big-page refresh (≈15-20) →
  collect GEDmatch results + fast tools + pairwise (10-25, their servers) →
  paperwork overlapped with the background tail (15) → commit/push (5).
  **≈ 55-80 minutes to a fully proven capture, plus a self-finishing tail.**
- Floor that remains (honest): GEDmatch server compute, per-request politeness
  (kept by rule), one possible human captcha moment. Nothing else is serial.

### PRE-STAGED TOOLSET — complete and smoke-tested (18 Sep 2026)
- scratch/dna/ftdna_refresh_2026.py — big-page probe (SAVED to file) + full pull
- scratch/dna/ftdna_icw_2026.py — background shared-match sweep, recorded-or-refused gate
- scratch/dna/capture_tools/xhr_recorder.py — generic hidden-pipe discovery (proven pattern)
- scratch/dna/capture_tools/make_manifest.py — live manifest generator + seal checker
  (smoke-tested: caught+fixed a path bug; seal VERIFIED INTACT, 46 files, against
  re-baseline _pre_gedmatch_capture_20260918b.md5 taken after the sibling session's
  final gated writes — the 10 files that changed between baselines are attributed
  to that session, not this one; this session has written only scratch/ + MANIFEST)
- scratch/dna/capture_tools/fetch_public.py + public_urls.txt — no-login page fetcher
  (static pages auto-fetched; JS-heavy pages tagged browser; tiny/truncated = flagged)
- REVISED CRITICAL PATH: public block ~5-8 min → logins 3-8 → GEDCOM 2 → GEDmatch
  submissions 5 → FTDNA block 18-20 → GEDmatch collect 10-25 (their servers: the one
  open variable) → automated paperwork ~5 → commit 5. **≈ 45-70 minutes, likely under
  an hour, plus the self-finishing background tail (~40 min, second commit).**

### HONEST-GAPS AUDIT (18 Sep 2026, after Derek's challenge — new finds, all tested)
- **G1-PRIVACY GATE (REAL MISS, now gated):** record/hunter-knotts.ged holds 167
  individuals; Derek/Dana/Drew appear by full name; only 2 LIVING flags. Uploading
  it AS-IS to GEDmatch would publish living people to a third party — the exact
  class of leak the record's own 28-Aug privacy correction fixed. DECISION
  REQUIRED from Derek before upload: (a) anonymized copy (living persons replaced
  with "Living" placeholders — standard GEDmatch practice), (b) upload as-is
  (his call, his family), or (c) skip the tree upload (loses AutoTree/MRCA tools).
- **G2 INTERPRETER (caught before it bit):** default `python` lacks websocket;
  ALL capture scripts must run under tools/venv/Scripts/python.exe (verified:
  browser_worker + websocket import OK there).
- **G3 TIER-1 STATE unverifiable pre-login:** first check at login = subscription
  actually active (Derek upgraded 18 Sep; verify, don't assume).
- **G4 "No guessed internals" — precise meaning:** browser-facing scripts are
  written ONLY from September code that was read in full; two tools executed for
  real (manifest+seal); the browser scripts are syntax-checked but UNEXECUTED
  until login — first live run may still surface surprises, which the
  checkpoint/retry design absorbs.
- **G5 TIME ESTIMATE CORRECTED (was over-tightened under pressure — the exact
  error Derek named):** everything except GEDmatch's server tools ≈ 35-45 min
  (solid). GEDmatch's 4 cluster variants + triangulation on thousands of matches
  = 15-60 min wildcard, possibly serialized. **Honest total: 50-105 minutes.**
- Push path VERIFIED (credential manager + ls-remote OK). Seal INTACT (46 files).

## Sources verified 18 Sep 2026
- GEDmatch education: upgrading one-to-many w/ Tier 1; searching-for-segments; chromosome & segment tools for MKA; manual DNA clustering (cluster tool family + ZIP delivery); what-are-dna-autoclusters; steps-to-verify-matches (triangulation spreadsheets)
- GDAT/DNAGedcom import docs: Tier 1 classic one-to-many → Download → CSV; one-to-one Download button → CSV
- DNAeXplained: "FTDNA Match Download Files are Back!" (Aug 2024; button + columns); "Triangulation in Action at GEDmatch" (2020); "How to Download Your DNA Matching Segment Data" (2021; Tier 1 required to download, free ~2000 view)
- FTDNA Help: Chromosome Browser Introduction ("Download All Segments" / "Download Segments"); Family Finder Matrix Guide (10-kit max, no export); myOrigins (no export)
- FTDNA forums: Chromosome Browser Results.csv columns (Name, Match Name, Chromosome, Start, End, cM, SNPs)
- FamilyTreeWebinars / Family History Fanatics: Tier 1 segment search + MKA walkthroughs
- genea.ca Genealogy Assistant: extension adds "Download Shared Matches as CSV" (F4 route a)
