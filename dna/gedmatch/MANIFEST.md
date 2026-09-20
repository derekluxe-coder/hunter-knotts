# GEDmatch capture — 19 Sep 2026
Kit BU9009224 (Derek Hunter). Tool: One-To-Many Tier 1 Full (paid month, ends 2026-10-18).
Method: the app's own data endpoint Include/OneToManyAPI.php (discovered in
/public/js/oneToManyTier1Full.js), called with the page's exact parameters
(cm_limit 7, group A, overlapLimit 45000), 19 pages of 100, 2s spacing,
checkpointed. Session cookies; no captcha encountered; no credentials stored.

- onetomany_20260919.json — 1,900 matches, full fields (kit, name, shared cM,
  largest segment, gen, X-DNA, sex, MT and Y haplogroups, masked email)
- onetomany_20260919.csv — twin CSV

## First findings (unprocessed evidence, not record conclusions)
- 307 matches carry Y haplogroups; 4 hold the R-M167/SRY2627 family:
  *RIC A898205 39.2cM · *Thadeus JY7164660 28.1cM · *Cobourg-U WR8333953 23.5cM (R-Z209
  parent) · *LE XB1752725 20.8cM. FTDNA's crosscheck knew of 2 such men — this
  pool doubles the L001 lead set.
- Top match: Brendan Barrett A757442, 400.5 cM (= the FTDNA 424cM stranger).

## Added afternoon: SEGMENTS + TRIANGULATION
- segments_20260919.json/.csv — 1,661 segment records, 958 distinct matches
  (kit, chromosome, B37 start/end, cM, SNPs, name, sex). Source: Tier 1
  Matching Segment Search, submitted through the page's own form.
- TRIANGULATION_CLUSTERS.json — 60 shared-stretch clusters (3+ distinct
  people each). First side-sorting signal: clusters containing the
  X-certified mother-side man are MATERNAL piles by arithmetic; a
  Hunter-surnamed match triangulates in the chr3 pile (paternal candidate).
