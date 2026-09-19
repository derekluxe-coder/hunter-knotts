# CLAIMS AUDIT — full conversation review, 18 Sep 2026
Every load-bearing claim made in this session, re-checked. Statuses:
VERIFIED-WORKSPACE (read from project files) / VERIFIED-SOURCE (cited) /
REFINED (was in range, now precise) / CORRECTED (was wrong, fixed) /
UNRESOLVED-PRE-LOGIN (documentation cannot settle it; resolution path named).

## The guesses found, and the work now done
1. "1–2% misattributed parentage per generation" — REFINED, now sourced:
   population-based studies ≈1.7–2% (Karolinska/Sweden 2021); historical range
   1–4.5% (King & Jobling 2009 via ISOGG); Gilding 2005: ~1%, not >3%.
   Correct statement: "roughly 1–4%, best studies ~2%."
2. "Surnames are only ~600 years old" — REFINED, now sourced: most English
   families hereditary by ~1400; northern England 15th c.; Wales as late as
   1600s (Wikipedia/Ancestry/Bernard Deacon). For the Hunter line (English/
   Scottish surname), "~600 years" stands, with regional nuance.
3. "Autosomal DNA exposes wrong links in the last 5–7 generations" — REFINED,
   now sourced: reliable detection fades at 5–6 generations (4th–6th cousins);
   ISOGG cousin statistics: 3rd cousin ~90%, 4th ~46–71%, 5th ~16–32%.
   Correct statement: "reliably ~5–6 generations, sometimes further."
4. "Early-1800s Kentucky had essentially no formal adoption" — VERIFIED-SOURCE,
   stronger than claimed: Kentucky's FIRST adoption statute = 1892 (Laws of
   Kentucky art.1 sec.9); first US statute = Massachusetts 1851. Pre-statute
   mechanisms were guardianship bonds and binding-out apprenticeships
   (flfamilyformation.com legal history; Legal Genealogist; genfiles.com).
5. "DNAGedcom Client ~$5/month" — VERIFIED-SOURCE: Silver $5/mo or $50/yr
   (official docs; The DNA Geek; DNAeXplained). Caveat: sources 2015–2021;
   current price to be read off their Subscribe page before ever paying.
6. "Genealogy Assistant is a FREE browser extension" — **CORRECTED — I WAS
   WRONG.** It is paid: 30-day free trial, then $3.95/month, $39.95/year, or
   $59.95 lifetime (genea.ca, Oct 2025). ADDITIONAL correction: its shared-
   match CSV download is DOCUMENTED FOR ANCESTRY; FTDNA support is NOT
   confirmed on its site. Route A for the FTDNA shared-match gap is therefore:
   paid, and unproven for FTDNA. Route B (the project's proven endpoint batch)
   is the primary route; Route A is demoted to "verify before buying."
7. GEDmatch free vs Tier 1 one-to-many match limits — UNRESOLVED-PRE-LOGIN:
   sources conflict (DNAeXplained 2021: ~2,000 free view; GEDmatch education:
   free default 50 / up to 3,000; forum: Tier 1 up to 10,000). Resolution:
   read the actual tool UI at login; the capture is unaffected — it downloads
   whatever the tool offers at its maximum setting and records the observed
   limit in the manifest.
8. "FTDNA Discover/haplotree serve public JSON" — UNRESOLVED-PRE-LOGIN as to
   exact endpoints: community parsers exist (RandyHarr GitHub); the mechanism
   is confirmed by their existence, the URLs are not published. Resolution:
   live network capture during the public-pages phase (no login needed).

## Everything else in the conversation — status
- Thomas Hunter facts, R-M167 finding, mtDNA ladder + its correction, 8,919
  matches, the 424 cM / two R-SRY2627 / H13a1a1 leads, caption-count
  discrepancies (2,433 vs 1,318 Y; 3,116 vs 4,879 MT), kit numbers privacy
  fix, gate/night-owner states, Transkribus 79-jobs/0-of-60, repo private,
  cookies/browser/vault facts — VERIFIED-WORKSPACE (read from project files;
  counts computed directly from the raw file: Y=2,302 rows, MT=5,095).
- GEDmatch pricing ($10→$15/$150 on 2026-09-01), interface timeline, no-API
  (company statement Apr 2025), cluster ZIP delivery, Tier 1 download gates,
  MyHeritage upload closure (mid-May 2025), FTDNA unlock fee ($19, sales $9),
  matrix 10-kit view-only, match CSV restoration (Aug 2024), chromosome
  browser CSV columns, GDPR request channels, Big Y-700 $449 (record's sweep
  #11; live price may vary with sales), H13/R-SRY2627 public figures —
  VERIFIED-SOURCE (official blogs/help/forums; live page counts are
  as-of-search-date and get re-taken at capture).
- Time estimates — now critical-path format with unknowns isolated
  (VERIFICATION_PROTOCOL_20260918.md); GEDmatch server runtimes remain the
  one open number, resolved only by running.

## Net changes to the capture plan from this audit
- Route A (extension) demoted: paid + unproven for FTDNA → endpoint batch
  (Route B) is primary for shared matches. No cost or coverage change.
- GEDmatch one-to-many limit + Discover endpoints move from assumed to
  observed-at-capture (manifest fields added).
- No item added or removed; the 49-item list stands.
