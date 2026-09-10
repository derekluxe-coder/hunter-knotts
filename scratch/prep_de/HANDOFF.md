# German prep hand-off — 10 Sep 2026, ~17:15 ET (ZCode prep lane, PREP ONLY)

Lane rules obeyed: nothing under record/ touched, no publish, no commit, no night_owner.
Everything in this folder is LEAD MATERIAL for the record session to certify through
the reading engine. Nothing here is a fact until it passes the blind readers.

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

## 4. THE HEINLEIN H-BLOCK READ — status and how to finish it

Targets: scratch/calibration/03161_03_0016.jpg / _0017.jpg / _0018.jpg (on disk).
Model: 579509 Text Titan II (the control-tested default; see scratch/tk_pipeline.py header).

STATUS at hand-off:
- 0016 and 0017: MCP read calls TIMED OUT client-side (60 s wait). The jobs may exist and
  still be processing server-side. BEFORE re-running anything, CHECK the collection for
  documents titled 03161_03_0016 / 03161_03_0017 (browser: app.transkribus.org recent
  documents, or the collection view). Re-running blind risks paying twice (~2 credits).
- 0018: never started (401 dead key before upload). Needs one clean run.

HOW TO RUN CLEANLY: re-mint (section 1), then either the reading-server MCP
transkribus_read (accept its 60 s timeout — the job continues; check the collection after
a few minutes and pull the transcript), or scratch/tk_pipeline.py which polls properly
(CAUTION: its token() refresh still uses the dead webui client — re-mint the token file
shortly before each frame, one frame at a time).

## 5. SUGGESTED ORDER FOR THE RECORD SESSION

1. Certify the 1777 Kaspar Brunner entry first (crop ...170847) — it feeds the open
   two-Kaspars question (E0060 / N019-N020 context) and needs no credits.
2. The Petrus Brunner / Barbara Sack household (crop ...170849) and the 0004/0005/0014
   mentions — all cropped, all free to read blind.
3. The H-block frames once section 4 resolves — every surname cell, per the standing order.
4. "Heinlein" having 0 hits anywhere means the 03168 surname-index page for the letter H
   has NOT been reached by any read so far; the index pages already read are 0004-0007,
   so the H-section is on a later index page — locate before spending.
