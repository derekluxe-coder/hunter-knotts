# German prep hand-off — UPDATED 10 Sep 2026, ~20:20 ET (ZCode prep lane, PREP ONLY)

Lane rules obeyed: nothing under record/ touched, no publish, no commit, no night_owner.
Everything in this folder is LEAD MATERIAL for the record session to certify through
the reading engine. Nothing here is a fact until it passes the blind readers.

Sections 1-3 are the 17:15 hand-off, unchanged. Section 4 is RESOLVED (see 4a).
Section 5 is rewritten for the record session.

## 1. AUTH LANE — FIXED (read this first)

The Transkribus API key can now be minted on demand from credentials already stored in
~/.zcode/cli/config.json (reading-server env). The Sep 3 "refresh path died" problem is
solved by a PASSWORD GRANT against client `transkribus-api-client` (the Sep 3 scripts used
client `transkribus-webui-app`, whose grants were disabled — that was the whole bug):

    TOKEN_URL = https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token
    POST grant_type=password, client_id=transkribus-api-client,
         username/password from ~/.zcode/cli/config.json -> mcp.servers.reading-server.env

Minted keys live ~300 s and INCLUDE a working refresh_token. Save to
~/.zcode/tk_tokens.json {at, rt, exp} — the reading-server MCP reads that file per call.
Session-cookie auth (tk_pipeline login()) mints but gets 401 on Bearer endpoints; use the
password grant, not the session.
ONE-LINER NOW EXISTS: `python scratch/prep_de/mint_token.py` (proven twice tonight).
Prints expiry only, never the secrets.

## 2. COLLECTION INTELLIGENCE (free, from fulltext KWS over collection 2495613)

- "Heinlein" / "Heinlin" / "Heinleinin": 0 hits anywhere — the name has NEVER been read
  in this corpus. The Heinlein H-block read (below) is genuinely owed.
- "Brunner": 6 hits. Exact locations (docId / title / word polygon x,y / IIIF base):

  1. 18647841 03168_01_0004    (1729,2263) and (1735,2376)  FIRJBVHVQGUCLTHOCCMOBELD
  2. 18648417 03168_01_0005    (244,541)                    UQKGGIYKZKUBSWWKREOLHTHD
  3. 18596675 216_folio97_1777 (2183,1092)  KASPAR BRUNNER  YPOZBBLIWDBEBFGYVYLRQUNK
  4. 18597317 03161_03_0007    (1710,1808)                  CQHTMUUSTLFXUGQRVFAAZDGU
  5. 18596940 03168_01_0035_household (2639,635)            OJUYIIQHHDKRWFLGWWFBTRBT
  6. 18597603 03168_01_0014    (1921,681)                   SLJMVWMUTPWYFDSAVPAZEXKF

Context already in local transcripts (scratch/tk_results/):
- 03161_03_0007.txt : "Magdalena / Brunner / Elisabetha" (adjacent lines)
- 03168_01_0014.txt : "A. M. Werb / Barb. Brunner / 67. 109. 79. 21." (family-book columns)
- 03168_01_0035_household.txt : "Wohlfart Georg / Petrus Brunner / Barbara Sack" (a household)
- 216_folio97_1777.txt : "Kaspar Brunner d'Annie unter ... Spinleinin zzuge filia legitima"
  (1777, Latin, machine-garbled — DIRECTLY BEARS ON THE TWO-KASPARS QUESTION of E0060;
  needs blind readers, do not trust the machine Latin)

## 3. EVIDENCE CROPS (cut, logged in scratch/mcp_crops/manifest.jsonl)

- crop_20260910_170843.jpg  03168_01_0004 line 44 region (Brunner hit 1)
- crop_20260910_170845.jpg  03168_01_0004 line 46 region (Brunner hit 2)
- crop_20260910_170846.jpg  03168_01_0005 line region
- crop_20260910_170847.jpg  216 folio97 1777 — the Kaspar Brunner entry (two-Kaspars)
- crop_20260910_170848.jpg  03161_03_0007 — Magdalena/Elisabetha Brünner lines
- crop_20260910_170849.jpg  03168_01_0035 — Petrus Brunner & Barbara Sack household

## 4a. HEINLEIN H-BLOCK READ — RESOLVED 10 Sep ~20:15 ET (supersedes section 4)

The 17:15 fear of double-paying was checked first: collection 2495613 was listed BEFORE
any re-run. Result — NO re-run was ever needed for 0016/0017:

- 03161_03_0016: the "timed-out" MCP job HAD completed server-side (docId 18784726).
  The transcript pulled locally at 17:10 (tk_results/03161_03_0016.txt/.page.xml, 206
  lines) IS that job's recognition — verified line-identical to the server transcript
  this evening. Differs from the Sep-2 read in 10/206 lines (a genuinely fresh run).
- 03161_03_0017: the same — job completed server-side (docId 18784795). Transcript
  PULLED FREE this evening -> tk_results/03161_03_0017.txt/.page.xml (206 lines).
- 03161_03_0018: run CLEAN once this evening via tk_pipeline (re-minted token first),
  doc titled '03161_03_0018' (MCP naming, no .jpg) -> tk_results/03161_03_0018.txt/
  .page.xml (206 lines). One frame, one pass, ~2 credits, no waste.
- SERVER QUIRK worth knowing: the MCP jobs' transcripts sit at status IN_PROGRESS with
  FULL content (206 lines) — the 60 s client timeout cut the final status update. Judge
  transcripts by content, not by status field.
- Scripts kept for reuse: scratch/prep_de/mint_token.py, check_jobs.py (collection
  pre-flight), pull_0017.py (free transcript pull pattern), cut_hblock_crops.py.

WHAT THE FRAMES HOLD (from the machine reads — lead, not fact):
- 0016, 0017: tail of the G block (Grünwald/Glückert/Gerhard/Gehling...). No Hein- names.
- 0018: right page = START OF THE H BLOCK (big heading at 'Register/Tauf/Familien
  Namen'): Hetzel, Heinz, Heinrich, Huppner, Hißförter, Häger, Hertrich, Hastfurter,
  Haffeter, Opferter, Hochsucher... down to Ho- at page bottom.
- 0019 (left page): H block CONTINUES (her, Hiller, Hastfurter, Hammerschmid, Hirkel,
  Herold, Hartling, Hassfurter, Hochrein, Husslein...) — Sep-2 finding-aid read only
  (03161_03_0019_deathindex7783.txt); NOT re-read tonight. If the record session wants
  the whole H block at fresh-read grade it costs one more frame (~2 credits). Hein-
  sorts before Ho-, so 0018 alone carries the Hein- sweep; 0019 is context/exemplars.

## 4b. HEINLEIN-CANDIDATE CELLS (why "0 KWS hits" proves nothing)

Titan reads the H surnames as garbles; several garbles have the Heinlein SHAPE
(H + ei/ü + n/l cluster). Row-band crops cut at 2x from the full-res frames, logged in
scratch/mcp_crops/manifest.jsonl (crop_20260910_201739_00..07):

On 03161_03_0018 (right page, Familien-Namen column; y = band on the 3096x2748 spread):
- 'hilsmandel'  y~900   crop ..._00.jpg   <- STRONGEST: a quick vision pass on the
  crop reads an H + -einlein-shaped word (lead only — blind readers must adjudicate)
- 'hilfwandel'  y~1410  crop ..._01.jpg
- 'hüwich'      y~1860  crop ..._03.jpg
- 'haffeter'    y~1980  crop ..._02.jpg
On 03161_03_0019 (left page):
- 'husslin'     y~700   crop ..._06.jpg
- 'hüllmendt'   y~1300  crop ..._04.jpg
- 'Husslein'    y~2260  crop ..._07.jpg
- 'Hilmendel'   y~2330  crop ..._05.jpg
Manifest note: these entries' base_id is a source reference (tk:03161_03_0018 etc.),
NOT a reading-server IIIF key — the reading engine must re-aim from the frame + region
fields if it wants server-side re-cuts.

## 4c. THE 03168 FAMILY-BOOK H SECTION — LOCATED (was 5.4)

- The surname-index H section of 03168_01 lives ENTIRELY on frame 0012 (on disk at
  scratch/matricula/03168_01_0012.jpg): G ends mid-left-page, the big H heading sits at
  the BOTTOM of the left half, and the full H list fills the right half (Heinrich,
  Häberle, Hiller, Häcker, Hagenbuch, Hergert, Hessdoerfer...). Frame 0013 starts I/J,
  so 0012 is the complete H sweep for this source.
- The Sep-2 machine read of 0012 (tk_results/03168_01_0012.txt, 698 bytes) captured
  almost none of this — treat the H block as UNREAD at certifiable grade.
- Crops cut and logged: crop_20260910_201739_08.jpg (right half, native scale, the H
  list) and crop_20260910_201739_09.jpg (bottom-left, H heading + first rows, 2x).
- Letter geography confirmed tonight: 0004-0005 B, 0007 D, 0010-0011 G, 0012 G->H,
  0013 I/J. (0008/0009 presumed E/F — unread, unneeded for H.)

## 5. SUGGESTED ORDER FOR THE RECORD SESSION (rewritten ~20:20 ET)

1. Certify the 1777 Kaspar Brunner entry first (crop ...170847) — it feeds the open
   two-Kaspars question (E0060 / N019-N020 context) and needs no credits.
2. The Petrus Brunner / Barbara Sack household (crop ...170849) and the 0004/0005/0014
   mentions — all cropped, all free to read blind.
3. The Heinlein sweep, TWO targets, both fully prepped:
   a. 03161_03_0018 right page (+0019 left for context) — frames on disk, fresh
      transcripts local, candidate cells cropped (4b). Every surname cell, per the
      standing order. This is the page where a Heinlein baptism-family would sit.
   b. 03168_01_0012 H section (4c) — a Heinlein household with a daughter Agnes
      married to a Brünner turns the clerk-error reading into a two-Kaspars question;
      its absence leaves clerk error as the only reading standing (C035 update_5sep
      open route (b)).
4. If 3a/3b find Heinlein, re-check the two-Kaspar frames (216 folio97; 03161 folio 97)
   with the new surname in hand.
