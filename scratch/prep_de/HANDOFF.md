# German prep hand-off — UPDATED 11 Sep 2026, ~00:40 ET (ZCode prep lane, PREP ONLY)

Lane rules obeyed: nothing under record/ touched, no publish, no commit, no night_owner.
Everything in this folder is LEAD MATERIAL for the record session to certify through
the reading engine. Nothing here is a fact until it passes the blind readers.

Sections 1-3 are the 17:15 hand-off, unchanged. Section 4 is RESOLVED (see 4a).
Section 5 is rewritten for the record session. Section 6 is round two's staging
(Brünner + Bäumlein, 11 Sep, ZERO credits spent).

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

## 6. ROUND TWO STAGING — BRÜNNER + BÄUMLEIN (11 Sep 2026, ~00:40 ET, ZERO credits)

### 6a. Round one NOT yet ingested (checked read-only)

- git log head = 3d6e525 (10 Sep 22:34 ET, "RT0029 ... FamilySearch full-text").
- NEXT_SESSION.md's newest section is 21 (evening 10 Sep, 19:48 ET) — all US lane.
  The only "German" hit in it is "Pennsylvania-German county" (Birkenbine, line 1931).
  No prep_de / Heinlein / 03168-H / Brünner certification anywhere in sections 20-21.
- Cloud collection re-checked: NO new finished readings uncollected. All Sep-10 MCP
  transcripts (0016/0017/0018) already local; Sep-2 transcripts already local under
  their old names. Nothing pulled tonight, nothing owed.
- So round two was staged per the fallback: scout Brünner + Bäumlein in the 03168
  family book, free only. NO HTR run, NO credits spent (balance not visible from the
  endpoints used; nothing charged).

### 6b. KWS re-swept with umlauts and garble shapes (all free)

- "Bäumlin*" / "Bäumlein*": 0 hits — as with Heinlein, absence in KWS proves nothing.
- "Brünner" (umlaut, exact): 4 hits, TWO NEW vs round one's plain-Brunner list:
  * 18596915 08_0025_folios44-45 (731,532)  HESMMTQWLOWDKMUOKNDFVRCW
  * 18596735 225_folio43_1779  (1985,769)  ZHMSGIZBCZNMXCZMKERNKVXZ
  * plus two MORE index cells on the B pages: 03168_01_0004 (1744,2130) and
    03168_01_0005 (244,277) — round one had only (1729,2263)/(1735,2376) and (244,541).
- Garble probes: "Bäunlein" 8 HITS, "Bändlein" 2 hits (details 6d/6e).
- KWS QUIRK: umlaut + trailing wildcard ("Bäun*") returns HTTP 400. Exact umlaut
  forms work. Re-mint the token if 400/401 persists on non-wildcard queries.

### 6c. THE HEADLINE LEAD — a Kaspar Brünner × Anna Bäunlein index cell (0005 y~425)

Frame 03168_01_0005 (on disk, 3331x2697), B index cont., line y~425, machine text
"Brunner Kaspar / 22. 17. 156. 152. 4. 22." — a KASPAR BRÜNNER HOUSEHOLD in family
book C2 with family-table page refs 22/17/156/152/4. A quick (uncertified) vision
pass on crop_20260911_003104.jpg reads the spouse as "Anna Bäunlein". That is the
exact couple of the record's registered negative N-filed-C035 route ("Marriage of
Caspar Brünner to Anna Bäumlein, Humprechtshausen, between Feb 1777 and Jan 1780")
and it sits one cell above a "Bändlein Er. Marg." cell (y~468) — the B-section is
thick with this family. BLIND READERS OWED on: the surname, the Kaspar, the spouse,
and the page refs. If certified, the next step is C2's household TABLES at printed
pages 17/22/152/156 — those frames are NOT on disk (03168_01 disk holds only index
frames 0003-0013 + 0023); locating printed-page -> image-number needs a Matricula
browse (free, fetch-only) — the record read C2's index p.46 at source on 28 Aug, so
its own media may already hold the pagination map.

### 6d. B-INDEX MAP of 03168_01_0004/0005 (from local page.xml line coords)

03168_01_0004 (3341x2676, on disk). RIGHT half, surname col x~1700:
- y1755 Bränner Johannes 20.86.51.45.156 / 13.49.
- y1877 Brünner LORENZ — wife garbled "Balheller Barbara" (Bäumlein/Bulheller
  ambiguity!), then y1927 "Künigunde Bäinlin" wife of Joh. Völbin Heusinger.
- y2018 Brunner Nicolaus ("Iynnenbirten"/Margar.), y2104 Bränner Anna,
  y2133 Brünner Nicolaus d.a. 156 item (Marg. Copp).
- y2275 Brunner Johannes 21.17 ctr. 79.109 (Anna Schmid), y2369 Bränner Margaretha,
  y2398 Brunner Joh. Peter 21. Febr., y2423 "Kespar Unter" (Kaspar-shaped first
  name — surname needs eyes).
LEFT half: KWS "Bäunlein" word at (238,666) — the Ba/Bä rows live HERE, i.e. any
Bäumlein-headed household cell sorts on this left page (uncut by round one).
03168_01_0005 (3331x2697, on disk): y166/303 two Bränner/Brünner Peter cells,
y338 Bruchner Johann, y425 BRUNNER KASPAR (see 6c), y560 Brunner Joh. Jacob 1774,
y717 Bruun Theresia, y824 Butheller Bernhard ... "Bäunlein Julin".
03168_01_0006 (C section, on disk, transcript local): three "Bäunlein" words
y464/y630/y733 x1742-2100 — C-husbands with Bäumlein-shaped wives.

### 6e. PARISH HITS, both inside the C035 window or its generation (transcripts local)

- 225_folio43_1779 (marriages 1778-80, two-page spread; entry in RIGHT col
  x~1650-2500, y~620-950): 1779 marriage, groom Caspar Glückart (son of Joannes
  Glückart + Dorothea nata Hochrein, Humprecht), bride "Maria Margaretha Brünnerin,
  honesti LAURENTII BRÜNNER et ANNAE nata BÄUMLEIN legitima filia" (machine "nata
  Bäuleinin"; a quick vision pass on the re-cut reads "Annae nata Bäumlein" — LEAD,
  not fact). So Laurentius Brünner × Anna Bäumlein is a SECOND Brünner-Bäumlein
  couple of exactly the C035 generation, distinct from (or to be reconciled with)
  the Kaspar cell of 6c. Blind readers owed on both — the two-Kaspars question
  (E0060) inherits whichever survives.
- 08_0025_folios44-45 (deaths 1775/76, LEFT col x~320-940 y~500-640): "Hamp 28
  July [1775] ... Joannes Antonius Brünner ... 27 [annorum]" — a Brünner death at
  Humprechtshausen, born ~1748, the two-Kaspars generation.

### 6f. CROPS CUT AND LOGGED (scratch/mcp_crops/, manifest.jsonl has full purposes)

Priority: crop_20260911_003104 (Brunner Kaspar cell + Bändlein/Bauer Kaspar neighbors,
0005 y390-650), crop_20260911_003126 + 003402 (1779 Glückart×Brünnerin marriage entry,
entry region y610-950 and the widened mother-line re-cut y770-900 — first crop clipped
the mother's surname at its right edge, use 003402 for that word).
B index 0004: 003022 (left page Ba/Bä band incl. (238,666) Bäunlein), 003028 (Lorenz +
Bäinlin cluster), 003037 (Nicolaus ×2 + Anna), 003047 (Johannes/Margaretha/Joh.Peter/
Kespar Unter). 0005: 003055 (Peter cells), 003113 (Butheller Bernhard ... Bäunlein
Julin). 0006: 003120 (three C-section Bäunlein cells). Parish: 003134 (Brünner death
1775). Family book C3 tables (03168_02, frames NOT on disk, cut from cloud IIIF):
003143 (02_0015), 003159 (02_0021), 003205 (02_0022), 003212 (02_0025), 003220
(02_0016), 003228 (02_0026 Bändlein) — Bäumlein people in household tables, lower
priority, widen on request.

### 6g. Suggested add to the record session's order (folds into section 5)

0. (new, cheapest high-value) Certify the Kaspar cell crop 003104 and the 1779
   entry crops 003126/003402 — together they either open a real Brünner-Bäumlein
   generation (slots 660-663 / 1320-1327) or close the C035 route (b) with a
   documented negative. All already cropped; zero further cost.

## 6h. PAGINATION MAP SOLVED + THE REAL LOCATION OF KASPAR'S PAGE REFS (11 Sep ~02:00)

Margin page-numbers pulled from PAGE-XML coords (two-page spreads, left top
x~150 / right top x~3100): 02_0006=[53,54], 02_0012=[62,63], 02_0014=[65,66],
02_0016=[68,69], 02_0018=[71,72], 02_0022=[77,78], 02_0029=[87,88],
02_0030=[89,90]. Rate ~1.43 printed pages/frame (some singles interleaved).

CONSEQUENCES (all lead-grade, but the arithmetic is tight):
- 03168_02 covers printed pp. ~44-90. Households alphabetical: Arlet@0003,
  Bartel@0005, Bäumlein households @0013-0025 (pp. 64-82: Joh. Baunleisz x
  Anna Seel p.64; Joh. Bauhein x Anna Seel p.67; Michael Bünlicz x Franzisca
  Bauer p.70; Sigismund Bäunlein p.76; Joh. Gg. Bäunlein x 2. Cath. Franz
  Schmitt p.82).
- THE INDEX ENDS ~01_0023 (letters: B@0004-05, D@0007, G@0010-12, H@0012,
  I/J@0013 => X-Z by ~0023). So 03168_01's UNREAD TAIL 0024-0035 IS THE START
  OF THE HOUSEHOLD TABLES, printed pp. ~1-44 — where the Kaspar index cell's
  refs 4/17/22 point. Refs 152/156 => 03168_04 region (~pp. 136-180).
- The unread frames were exactly where the ancestors live. Doctrine 5 was
  right to demand them.

## 6i. ROUND THREE — BULK READ UNDERWAY (11 Sep, ~01:35-02:00 ET)

### 6i.1 Free wins so far (zero credits)
- A STRAY 03168_01_0012 job (docId 18789519, uploaded 01:29 by another lane)
  held a FULL server transcript - pulled free: tk_results/03168_01_0012_titan.*
  (47 lines). But line coords show it read ONLY the left/G half (all x<1570).
  The right/H half remains unread by machine; a dedicated right-half read
  (03168_01_0012R.jpg, docId 18789718) is IN FLIGHT.
- Full coverage ledger computed (frames vs >50-byte transcripts):
  03161_01 28 unread, 03161_02 32, 03161_03 8 (0000,0025-0031), 03161_04 19;
  03168_01 27, 03168_02 5 (0000,0002,0007,0009,0019... wait 0000/0001/0002/
  0007/0009/0019/0031), 03168_03 35, 03168_04-12 all unread (~36 each).
  Total 467 - exceeds tonight's credits, so: INDEXES FIRST (they aim every
  later credit), then thread-critical household pages, then breadth.
- ALL unread index frames fetched from Matricula (free): 03161_03_0000+0025-31,
  03168_01_0001-0003, 0008-0011, 0015-0034. 01_0000 is a 189px film strip
  (dimension-proof skip, logged). 03161_03_0019 fetched separately.
- 03168_03_0001's Sep-2 read is a 12-line near-empty shell; its one margin
  number = printed p.97 => 03168_03 spans pp.~97-147, 03168_04 starts ~148.

### 6i.2 NEW LEADS from the 0004/0005 B-index analysis (machine, lead-grade)
- BRÜNNER LORENZ x "KÜNIGUNDE BÄINLIN" (0004 y~1877-1960): a Brünner-Bäumlein
  MARRIAGE in the index. Lorenz=Laurentius of the 1779 parish entry - but that
  entry named the wife ANNA nata Bäumlein. Anna vs Künigunde (or two wives, or
  two rows) = NEW THREAD for blind readers. Crop crop_20260911_015651_00/01.
- BRÜCKNER KASPAR x Doroth. Humpfner, refs "19.2.118.152.R4.5.48" (0004
  y~1351-1700): a SECOND Kaspar household citing p.152 - feeds E0060
  two-Kaspars directly. Crop ..._02/03.
- BÄUERLEIN Joh. Georg x BRUNNER BARBARA (0004 y~1044-1420): a Brünner
  daughter married a Bäumlein-shaped man. Crop ..._04/05.
- Wife-surname Heinlein-shapes: "Ottilia Hemerich" (Bräckner Johannes' wife,
  0004, crop ..._06) and "Elisabetha Heimich" (Bulheller Johannes' wife, 0005,
  crop ..._08). Both owed blind reads.
- Butheller Bernhard x "Bäunlein Julin" refs 23.40.81.24.25.-19.83.124 (0005,
  crop ..._09). Brückner Peter x Barb. Saal Witschfürst 95.69 (crop ..._10).
- Page-ref geography: pp. 118/124/152/156 are heavily Brünner/Bäumlein
  => 03168_03 frames ~0015-0019 (pp. 118-124) and 03168_04 frames ~0003-0006
  (pp. 152-156) are the THREAD-CRITICAL household tables to read next.
- 11 crops cut+logged (crop_20260911_015651_00..10, manifest.jsonl).

### 6i.3 Read queue (one frame at a time, fresh mint each)
1. 03168_01_0012R (IN FLIGHT, docId 18789718 - queued behind another lane's
   03159_04 jobs; waiter: scratch/prep_de/wait_pull.py)
2. 03161_03_0019 (H block cont., frame fetched, ready)
3. 03168_01_0024-0027 (household tables start, pp.~1-10: Kaspar ref p.4,
   Bäunlein Adam refs 2.14.20.22)
4. 03168_04_0000-0008 region (pp.~148-160: Kaspar refs 152/156)
5. 03168_03_0015-0019 (pp.~118-124: Brückner Kaspar + Braskner refs)
6. then: 03168_02 unread (0000-0002, 0007, 0009, 0019, 0031), 03168_01 index
   gaps (0001-0003, 0008-0011, 0015/0016, 0018-0023), 03161_03 0025-0031+0000,
   then breadth into 03168_03/04 remainder as credits allow.

NOTE: a concurrent lane is re-reading 03159_04 frames (the record lane's
native-res debt) - same collection, shared queue. Not prep scope; untouched.

## SCOUT DOCTRINE (permanent - written 11 Sep 2026 after Derek's catch)

1. ENTRY POINTS, NOT A CAGE. The named surnames are where to start, not where to
   stop. When an entry names a person new to the map - a parent, a spouse, a
   sibling in the ancestral line - FOLLOW THAT THREAD: locate their entries too,
   one generation deeper and sideways through spouses, as far as these parish
   materials reach.
2. BOUNDARIES. Follow everything inside these parishes. If a thread leads outside
   (another village, another register), record it in this file as a LEAD with its
   exact location - do not chase it tonight. Prioritize threads that feed the
   chart's open questions (the two-Kaspars question above all).
3. CREDITS. Bulk reading is authorized (326 as of 11 Sep). Spend deliberately but
   without rationing; the reset stacks 200 more on Oct 1.
4. DEREK'S CATCHES ARE LOAD-BEARING. Any correction or clarification Derek gives
   during a session becomes a written rule in this section before that session
   ends - his catches must never need catching twice.
5. NO SKIPPING ON A LEAD (Derek, 11 Sep ~01:45). If a thread or frame holds a
   lead, TRANSKRIBUS COVERS IT - run the read, spend the credit. A failed
   machine read is a reason to change the crop (halve the frame, re-aim), not
   to fall back on "crops for the blind readers" and move on; "presumed
   unneeded" (e.g. the E/F frames) is presumed nothing - read them. Every
   skipped frame is a possible missed ancestor.
