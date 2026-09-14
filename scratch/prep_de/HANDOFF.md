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

## 4c. THE 03168 FAMILY-BOOK H SECTION — CORRECTED 11 Sep ~02:20 (supersedes the 0012-right-half claim)

THE OLD CLAIM (G ends left, H heading bottom-left, H list fills 0012's right
half) IS WRONG - measured, not argued:
- Ink columns on 0012's right page middle (x1660-3150, y700-2045): 0-1 dark
  pixels per column. The right page is BLANK; its only darkness is the scan
  border (x>3150 solid strip) and top/bottom shadow bands.
- Row-cluster test on 0012's left bottom (y1850-2727, x300-1500): ZERO
  text-like clusters (the G region above gives 18). The "H heading at bottom
  left" was shadow.
- Titan AGREES: two dedicated right-half reads (docIds 18789718, 18789895)
  both returned terminal empty transcripts (688-byte no-line XML - not wedged,
  FINISHED with nothing); the full-frame reads never emit right-half lines.
  Do not re-pay for 0012's right half. The H names Heinrich/Haeberle/Hiller/
  Haecker/Hagenbuch listed in old 4c were misplaced - the real H rows sit on
  0013's LEFT page (Hassfurter/Hofmann/Hemmerich/Hepp/Heinrich/Hochrein...).
THE H SWEEP TARGET IS 03168_01_0013 (left page confirmed, right page = I/J
per letter geography 0004-B 0007-D 0010/11-G 0012-G-only 0013-H+I/J).
Its Sep-2 read (102 lines) already holds the Hein-shapes below; a fresh read
is queued anyway.

- The surname-index H section of 03168_01 lives ENTIRELY on frame 0012 (on disk at
  scratch/matricula/03168_01_0012.jpg): G ends mid-left-page, the big H heading sits at
  the BOTTOM of the left half, and the full H list fills the right half (Heinrich,
  Häberle, Hiller, Häcker, Hagenbuch, Hergert, Hessdoerfer...). Frame 0013 starts I/J,
  so 0012 is the complete H sweep for this source.
  [SUPERSEDED 11 Sep ~02:20 - see the corrected 4c above: 0012 is G-only, both its
  right page and bottom-left are blank/shadow. The H list is on 0013's left page.]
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

### 6j. STRUCTURE RE-LEARNED (11 Sep ~02:25 - two wrong models fixed, measured)

MODEL NOW (margin page numbers + letter sampling, all measured tonight):
- 03168_01 = THE SURNAME INDEX A-Z, frames 0003-0035 (A@0003, B@0004-05,
  C@0006, D@0007, E/F@0008-09, G@0010-12, H@0012-13, I/J@0013-14, K@0016-17,
  ...N@0023R(p.30 index), R@0026R(p.33 index), W@0024R/0035, ~Z by 0035).
  Index rows = husband / wife / WIFE'S PARENTS / page refs. 0012 = G-only
  (see corrected 4c). Tail frames 0024-0035 are ONE-LIVE-PAGE spreads
  (left blank) - profile before reading, read only the live page.
- 03168_02 = the household TABLES (Arlet@0003 onward, B-households with
  1820-1852 child-dates @0013-0030, Baeumlein households pp.64-82), also
  one-live-page-per-frame (rights live, lefts blank). 02_0000 is a strip.
- Cross-links found tonight in the INDEX tail reads (all lead-grade):
  * 0023R (N-index p.30): "Niller Kath. Margaretha x NICLAUS BRUNNER" - a
    Brunner husband under an N-wife; also Niclaus/Niklaus households.
  * 0026R (R-index p.33): Rahm Kaspar x Elisabetha Werner; "Kaspar GLUECKORF"
    listed (Glueckert thread); wives' families include Baaeslein/Balheller/
    Balzeller/Bulheller (the Baeumlein cluster spellings).
  * 0035 (W-index, transcript existed): WOHLFART GEORG x [daughter of PETRUS
    BRUNNER & BARBARA SACK] refs 35.16.29.40 (this is the KWS household of
    section 3); "Marg. Baeuslein"; "Joh. Kaspar Goiling"; A. Marg.
    Henneberger; a 1677 date; refs 146/152/154/156/158/159 cluster.
- 03168_01_0017 crop cut: "Kaspar Haeuntein" = HEINLEIN-SHAPE #8 (first name
  Kaspar!) - crop 021447 series in manifest.
- FRAME-READING PROTOCOL (learned on paid reads): full-spread reads FRAGMENT
  on this register (0024 gave 23 lines top-right only). Halve the frame,
  ink-profile both halves (interior x100..W/2-100 / xW/2+100..W-100,
  y450-2300, threshold <170, >3% = live), read ONLY live pages. 0012R/0025L
  taught the inverse lesson: empty XML = blank page, do not re-pay.
- IN FLIGHT: 02_0001R/0002R (tables pp.~1-4 = KASPAR'S p.4 target),
  02_0007R/0009R/0019R.

### 6k. TABLES LOCATED + BR-BLOCK PINNED (11 Sep ~02:30)

RESOLVED STRUCTURE (measured tonight, supersedes 6h's guess about 01-tail):
- 03168_01_0003 -> 03168_02_0002 = THE INDEX, A-Z, ONLY (N@0023R p.30,
  R@0026R p.33, S@0029 L+R, U@0033R, W@0035 + 02_0001R, Z@02_0002R).
  The 01-tail sparse frames are index pages, not tables. 6h's "household
  tables start at 01_0024" was WRONG.
- 03168_02_0003 onward = THE HOUSEHOLD TABLES (Arlet A-block start; Nro. 3/4
  households @0007R/0009R = Barth; Nr. 9 @0019R = Jochim x Maria Anna
  "Dauelin" [Baeumlein/D-ambiguity, cropped]; Baunlein households w/ marriage
  1783 Mai, births 1761-1795, house "9. Beidmannshus[en]", village
  Unterhohenried @0021/0022/0023/0024 = pp.76-79).
- 03168_03 = tables CONTINUING: A-block @0001R (Hager/Beyer/Gernet),
  B-block w/ "Joh. Georg BAERLEIN" 1828-1857 @0002R => THE BR-BLOCK
  (Bruenner households!) begins ~03_0003-0010 - 12 right pages IN FLIGHT.
- Sort order observed: Baer < Baeunlein < Bay(or) < Br => Br lands in vol 03.

NEW INDEX LEADS from tonight's tail reads (all cropped or queued):
- 0033R (U-index): "Ullrich Elisabetha x ANDREAS HEINISCH" + "Unterlach
  Katharina x Nicolaus GLUECKERT". HEINISCH now looks like a REAL local
  surname (3 cells: Heinisch Elisabetha @0013, Andreas Heinisch @0033R,
  + the 0017 'Kaspar Haeuntein' garble) - the Heinlein question may resolve
  to Heinisch/Heinlein coexistence. Blind readers must adjudicate.
- 0029L (S-index): "Schnaus Joh. Georg x Anna BRUEHNER" (Bruenner wife);
  "Schmitt Joh. Adam x Elisabetha 56.142." 0029R: "Spengler Joh Adam x Marg
  GLUECKERT refs 140.109.68.85.42."; "Stinus KASPAR x A.M. Gobler";
  "Saal Leonhard x Ursula 70.11.140.87.154."
- 02_0002R (Z-index): "Zehel Annal Maria x Anton KASPAR"; "Czeislien A Maria
  x Petrus Saal".

### 6l. THE C035 COUPLE FOUND IN THE TABLES (11 Sep ~02:40) — headline of the night

03168_03_0009R (table p.103, between households Nro.16/17) machine-reads:
"Heinrich Boehm x Katharina Kloeffel / Konrad Bohre x Margaretha BRUNNER /
Nicolaus Hofmann x Elisabeth v. Korb / Nicolaus Hofmann x Katharina Klueffel /
Nicolaus Kloeffel x Barbara Scheuring / KASPAR BRUNNER x ANNA BAURLEIN"

That is the registered C035-route couple (Caspar Brünner x Anna Bäumlein,
Humprechtshausen) IN THE FAMILY-BOOK HOUSEHOLD TABLES. Crops cut:
crop_20260911_024347_00/01/02 (Kaspar row, Baurlein row, Margaretha Brunner
row). BLIND READERS OWED on all of it: the surname spellings, whether the
household block carries dates/children on the neighboring columns, and the
Brnkon-Cas household below.

AND ONE GENERATION UP, most likely: 03168_03_0006R (p.96-97) machine-reads a
"Brnkon Cas" (Bruenner Kas[par]-shaped) household whose CHILDREN were born
1741 (Nicolaus), 1748, 1749 (Johannes Georg), 1753 (gemelli Johannes Adam),
1755 (Margaretha), 1756 (Anna Maria), 1758/59 (Sebastian x2), with a
Joh. Georg Stephan 1779 - EXACTLY the two-Kaspars generation (our Kaspar's
putative father's family). Crops 024347_03/04/05.

Br-block reads 03_0003R-0014R complete (12 pages, ~24 credits): Bayer
Nro.14-15, Boegner Nro.16, Boehm, Hofmann, BRAUN Nro.17 (0011R), BRUECKNER
Nro.18 (0013R: Johann x Barbara + Andreas x Anna Schicks + Joh. Georg x
Barbara Stephan; Stephan Sowicks x Katharina GLUECKERT; Caspar Stephan x
Barbara Willinger), children p.111 incl. a "kaspar" + "Bronael Batheller"
(0014R). 0015R-0019R in flight.
1. 03161_03_0018 'hilsmandel' (STRONGEST per round two) - crop 20260910_201739_00
2. 03168_01_0013 'Heinisch Elisabetha' + refs 21.10.78.75.36.42.45.60 - crop 021447_00
3. 03168_01_0013 'Herrein' (bare garble) - crop 021447_02
4. 03168_01_0004 'Ottilia Hemerich' (Braeckner Johannes' wife, refs 19.2.118.152...) - crop 015651_06
5. 03168_01_0013 'Hemmerich Philipp' + 'Hemmerich Ottilia 15.11.19.19.' (own household!) - crops 015932_00/01
6. 03168_01_0005 'Elisabetha Heimich' (Bulheller Johannes' wife) - crop 015651_08
7. 03168_01_0006 'Theresia helleneich' (Baeunlein Gg. Frey's wife) - crop 020553_01
8. 03168_01_0017 'Kaspar Haeuntein' (first name KASPAR + Heinlein-shape
   surname) - crop 021517 series. PLUS 0033R 'Ullrich Elisabetha x Andreas
   HEINISCH' - Heinisch may be the real local surname (see 6k); crop owed.
Also Heinrich Andreas' own household (0013, crop 021447_01) as He- exemplar.
The surname exists in SOME spelling in this parish - the question is only
which cells are Heinlein vs Hemmerich/Heinisch/Henn...

### 6m. BR-BLOCK DEEP RESULTS (11 Sep ~02:50) — 0015R-0019R read, 17 crops cut

- 03_0015R p.112 Nr.19: Johannes Brueckner x OTTILIA HEMMERICH; KASPAR
  BRUECKNER x Dorothea Huempfner (the index's second Kaspar, refs 19.2.118.
  152); PHILIPPUS HEMMERICH x Ursula (Hemmerich as HEAD). Machine-grade;
  crops 025318_00..03.
- 03_0016R p.113-114: Nr.19's children - Johann Georg 1766, Andreas 1768,
  Maria 1778, Kaspar 180x, Anna 1803 m. "Karp. Bartel", Marg. Halbig IN
  AUHAUSEN (OUTSIDE-PARISH LEAD - note, do not chase).
- 03_0018R p.117 Nro.20: THE BRUENNER BLOCK - Johannes Brunner x Margaretha;
  LORENZ BRUNNER x KUNIGUNDE BAENDLER (= the index's Bruenner Lorenz x
  Kuenigunde Baeinlin; Baendler/Baeundlein/Baeumlein spelling family);
  Nicolaus Bruenner x Barbara Mohr; Nicolaus Brunner x Kath. Marg. Noellen;
  JOHANNES HAUNLEIN x Korina (HEINLEIN-SHAPE HEAD OF HOUSEHOLD - census #9);
  Magdalena Schnau(r) x Joh. Gg. Werk. Crops 025318_04..08(+dups).
- 03_0019R p.119: children of the block - "1. KASPER GLUECKERT * 22 Apr
  1779", Nicolaus 1756, Maria Margar. 1784 Sep - chronology vs the 1779
  marriage (groom Caspar Glueckart) is the TWO-KASPARS/E0060 crucible;
  blind readers owed. Crops 025318_09..12.
- 03_0017R p.115-116: another household's children (Johann 1827, Maria
  Dorothea 1853-56, m. Dorothea Haftfurter) - Br-block adjacent.

### 6n. THE LORENZ BRUNNER HOUSEHOLD TABLE READ (11 Sep ~03:00) — 03_0019L

The table (machine-grade, crop owed+cut below) gives the FULL household:
- Hausvater LORENZ BRUNNER (dates nearby: 1719 / 1781 / 1852 Sept - binding
  needs eyes), Eltern: JOHANNES BRAENNER x Margaretha; "Nicolaus Bruenner
  Eltern obige" (same parents - Nicolaus is Lorenz's brother, matching the
  Nro.20 block's Nicolaus Bruenner x Barbara Mohr).
- Hausmutter: "lungunde BAUNLEIN" (= Kunigunde Baeumlein), Eltern:
  JOHANNES BAEUSLEIN x ROSINA - HER PARENTS NAMED.
- Copulations col: 1752 Juni, 1760 Mai, 1815 Sept, 1831.
- "Magdalena Werb nach [Sohn]ans witten der Joh. Ge. Werb. FOL. 156" - an
  explicit Fol.156 cross-ref (Kaspar's ref 156 = a Werb-continuation page,
  i.e. in 03168_04; that batch is in flight).
THE ANNA/KUNIGUNDE QUESTION, now precise: the 1779 parish entry (225_folio43)
says Laurentius Bruenner's bride is filia of "Laurentii Bruenner et ANNAE
natae BAEUMLEIN"; the family book says Lorenz Brunner x KUNIGUNDE nata
Johannes Baeuslein. Possibilities for the record session: (a) the 1779
Laurentius is a DIFFERENT (younger) Bruenner - son of Laurentius x Anna,
another couple; (b) Anna was wife#1, Kunigunde wife#2 of the same Lorenz;
(c) the Latin Annae is a misread. All frames now cropped for adjudication.
Also: 03_0006L = Michael Bayer household (SACHSENHEIM lead - outside parish,
noted not chased); 03_0004L: Adam Bayer x Marg. Weigand, Georg Franz Stephen
x Anna Doroth Baumarm V. UNTERHOHENRIED (outside-parish lead noted).

### 6o. VOLUME 04 READ (11 Sep ~03:10) — pp.144-161, incl. the Fol.152/156 targets

- 04_0001R p.144 Nr.29: KASPAR BULHELLOR x Katharina Koeffel; Kaspar Mueller
  x Eva Doroth Stephan. Crops 030142_00/01.
- 04_0002R p.146: children incl. a "KASPER LORENTZ" (both thread names in
  one person) - crop 030142_02.
- 04_0004R p.149: Hepp household children 1770-1791 (incl. Kaspar Lang 1800
  m.? "in Aberfeld" - outside-parish lead).
- 04_0006R p.152 = KASPAR'S REF 152: children 1764-1810 of a household
  (head on 0006L, unread - QUEUED).
- 04_0007R p.153: GEORG WERB x MARGARETHA BAEURLEIN (Werb-Baeumlein
  household!) + Joh. Valt Haeuringer x A. Maria Stephan (Haeuringer =
  Heinlein-shape #10). Crops 030142_04/05/06.
- 04_0009R p.156 = THE FOL.156 TARGET: Franz Engelbroesel x MARGAR. WERB;
  Michael Engelbrecht x Katharina Hofmann; Joh. Georg Hofmann x Margaretha
  Fuglein. This is the Werb continuation the Lorenz-Brunner table cites
  (6n), and matches the 0004-index row "Brackner A. Dorothea x Valentin
  Werb refs 156.157". Crops 030801_00..03.
- 04_0010R p.158 (children 1855-78), 04_0011R p.159 Nro.33 (Fusser/
  Burkard), 04_0012R p.161 (Stephanus children 1761-73, copulirt 1810
  Joh. Gg. Stephan).
- STILL OWED HERE: 04_0006L (p.152 household head), the live LEFT pages of
  04 (0002/0004/0006/0008/0010/0012L), and the W-block tables (Werb/
  Wohlfart households ~pp.190+, later 04/05 frames).

### 6p. NIGHT LEDGER — FINAL, 11 Sep 2026 ~04:10 ET (supersedes the interim version above)

90 FRESH TITAN TRANSCRIPTS on disk (tk_results/*_titan.*), 121 CROPS cut and
manifest-logged tonight (11 Sep; manifest total 137 incl. earlier rounds).
~75 paid reads (~150 credits est., incl. 2 wasted on blank 0012R before the
ink-profile protocol) + 1 free stray pull + several free server pulls.
Lane discipline held: nothing under record/, no commits, no night_owner touch.

WHAT THE RECORD SESSION NOW HAS (all lead-grade until blind readers confirm):
- The C035 couple at table grade (Kaspar Brunner x Anna Baurlein, p.103).
- The Lorenz Brunner household complete with BOTH couples' parents +
  Fol.156 pointer; Anna/Kunigunde question precisely framed.
- One generation up (Brnkon Cas, children 1741-79) + the Nr.20-23 cluster
  incl. "frater Laurits Brüner fol.10" and "haspar grünner x Anna Baunlein".
- The second Kaspar (Brückner x Hümpfner) + the Hemmerich family (3 cells).
- Heinlein census: 10 cells incl. Haunlein household head + Haeuringer;
  Heinisch emerging as the real local surname.
- Complete index A-Z at machine grade (E/F/H fresh; N/R/S/U/W/Z fresh;
  03161_03 death index complete incl. K-Z tail).
- Ref-number model: household Nrs (not pages) + in-table folio cross-refs.

STILL OWED (next session, in priority order; ~170 credits left):
1. fol.10 target (the frater Laurits pointer) - not in vol-02 early tables;
   identify what folio numbering the tables use (maybe = printed pp. of the
   ORIGINAL bound volume, i.e. our p-numbers shifted by front matter).
2. W-households at table grade: Wohlfart Georg x [Brunner/Sack daughter],
   the Werb families (vol 07 p.374 has Heinrich Herrmann x A. Maria Werb;
   the W households sit late in the vol-08-12 run - use Nr. arithmetic:
   if Nr.79 = vol07 start, W ~ Nr.150-170 => vols 09-11).
3. 03168_01_0009L + 0013L: Transkribus returned terminal-empty twice on each
   (0013L's content is still covered by the Sep-2 full-frame read). The
   blind-reader path was NEVER tried on these frames - stage bands and run
   the standard procedure before treating them as stuck. The old "HUMAN
   EYES" note is retired (14 Sep, Derek's correction): the eye pass in this
   project is the record session's vision, and Derek reads nothing.
4. Vol 03_0028-0035R + 04_0013-0029R + all unread LEFT pages (breadth).
5. 03168_01 index gaps 0001/0002/0003/0015/0016/0018-0022; vol 02_0031.
6. Volumes 09-12 entirely (Nr. 130+, pp. 490+) - breadth for new threads.

OUTSIDE-PARISH LEADS (noted, not chased): Sachsenheim, Abersfeld x2,
Auhausen, Unterhohenried x2, Bergrheinfeld, Beckertshausen, Kleinmünster,
Marktsteinach, Ebertshausen, Tilstern.

### 6q. THE Nr.20-23 BRÜNNER CLUSTER + THE REF-NUMBER MODEL (11 Sep ~04:00)

03_0020R-0027R read (8 pages). The block after Nro.20 (the Bruenner block
of 6m) is DENSE with the thread families (all cropped, crop_20260911_*):
- 0020R p.120 Nr.21 region: PETRUS BRUENNER x Cunigunde GLUECKERS; Joh. Peter
  Brunner x Marg. Raeblin (+ Anna Maria Kaiser); Joh. Georg GLUECKERT x
  Maria Marg. Guetlein; Andreas Weiper x Barbara Mueller. (The 0004-index
  rows for Brunner Joh. Peter + the Glueckert cluster, now at table grade.)
- 0021R p.122: Nr.21's children - Kaspar b.1752, Petrus 1756, ismund 1765,
  Balthasar 1789, Matthaeus 1796, Kaspar Baunach 1802 - AND the row "Joh.
  Pitz... FRATER LAURITS BRUENER, FOL. 10": the table NAMES Laurentius as a
  brother and cites fol.10. Not in the already-read vol-02 early tables
  (grep clean) - fol.10's location is an OPEN QUESTION, crop cut.
- 0022R p.123: HASPAR GRUENNER x ANNA BAUNLEIN (Brunner/Gruenner ambiguity =
  directly feeds two-Kaspars); Joh. Jacob Brunner x Margaretha Schmidt;
  Sigismund Baeuslein x Abatha Scheuring.
- 0023R p.125: child "Anna Dorothea m. VALENTIN WERB 1777 Febr" (the
  Brackner-Dorothea x Werb anchor; spelled Brueckner-ish here - spelling
  tension for blind readers); Michael Werb 1831; Marg. Mueller in Tilstern
  (outside parish).
- 0024R p.126 Nro.23: the Bulheller cluster (Jacob x Eva Hochrein, Bernhard
  x Maria Barb. Striffski, parents incl. Adam Hochrein x Katharina Kloeffel,
  Georg Raeth x Eva Niklaus, Franz Engert x Margaretha Zink).
- 0026R p.129: Kaspar Bulheller x Katharina Kloeffel + Kaspar Batheller x
  Eva Marg. Stephan (the 0005-index Bulheller Kaspar rows).

REF-NUMBER MODEL (now measured, supersedes the page-ref model of 6h):
the index cells' trailing numbers are HOUSEHOLD Nrs (continuous across
volumes: Nr.3-9 vol02, Nr.13-27 vol03, Nr.28-44 vol04 starting p.144,
Nr.79=p.374 vol07, ...) MIXED with folio cross-refs written IN the tables
("Fol. 156", "fol. 10"). Kaspar's cell "22.17.156.152.4.22." => Nr.22 is in
THIS cluster region (Nr.21 @p.120, Nr.23 @p.126); Nr.17 = the Braun block;
Nr.4 = Barth @02_0009R; 152/156 = high Nrs in later volumes (or folios).
The vol-start map: 05=p.197, 06=p.320, 07=p.374 (H-households, Nr.79, incl.
Heinrich Herrmann x A. Maria WERB), 08=p.428.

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


## 7. CONTROLS MANUFACTURED + RELIABILITY INFRA (11 Sep, reliability build session)

THE CERTIFICATION BLOCKER IS ADDRESSED. "Manufacturing the control" (section 6p /
NEXT_SESSION 22) is now a tool: tools/make_control.py. It deskews each line band
by its own polygon angle, segments words by core-row ink profiles (neighbor
lines and pad ink excluded), bounds each crop to the word's OWN ink extent with
+50% headroom, and pre-scales 3x. Two candidates machine-verified end-to-end
(single unclipped word, transcription == expect): Joannes (12x in frame) and
nata (11x) on 225_folio43_1779.

CONTROL CANDIDATES cut and manifest-logged (CONFIRM BY EYE BEFORE USE — the
expect value is the machine's consistent reading; one human glance confirms):
- 216_folio97_1777 (the 1777 Kaspar folio, frame fetched to
  scratch/matricula/216_folio97_1777.jpg): parocho (4x), Levante (4x),
  Margaretha (4x), baptizante (3x)
- 225_folio43_1779 (the 1779 marriage folio, frame fetched likewise):
  nata (11x, VERIFIED), Joannes (12x, VERIFIED), Georgius (5x), conjugum (4x)

CERTIFICATION ORDER for the record session (unchanged from section 5 + 6g,
now unblocked): (0) eye-confirm 2-3 controls above; (1) the 1777 Kaspar entry
(crop_20260910_170847); (2) the 1779 entry (crops 003126/003402); (3) the C035
table couple 03_0009R p.103 (crops 024347_00..02); (4) the Lorenz household
03_0019L; (5) the Heinlein/Heinisch cells (section 6m list).

INFRASTRUCTURE the certification lane now has (built this session, all
self-tested, committed):
- tools/tk_broker.py — async submit/poll/collect, jobId journal, credit cap
  (TK_CREDIT_CAP, default 60/24h), reconcile recovers server-side orphans
  (168 recovered today, 0 credits); token auto re-mints on 401.
- record/work_ledger.json + tools/ledger_status.py — 395 prepped / 287
  registered / 0 certified. The certification backlog is now VISIBLE.
- record/queue_ledger.json — 123 open slots; progress gate v2 reads it
  (fail-closed; BREAK_GLASS for legitimate stops).
- guard v5 denies git add -A and record/ writes under z.ai routing;
  commit-msg hook blocks names/dates; checkpoint hook auto-banks writes;
  HK-Night Windows task (01:03, WakeToRun); NEXT_SESSION.md rewritten lean
  (session logs -> NEXT_SESSION_ARCHIVE/).

CREDIT LEDGER: ~170 remain. Policy (default, overridable by Derek):
certify-first — thread-critical reads only (W-households, fol.10 hunt) until
the 395-item backlog is worked. Volumes 09-12 stay unread until then.

Minor debt: make_control CLAHE witness silently failed (preprocess.process
signature mismatch); raw crops verified clean without it.


## 8. PREP TRIAGE — all 397 prepped work-ledger items (12 Sep, staging lane)

CERTIFICATION ENTRY POINT (12 Sep ~17:45): certification now runs from
RUNSHEET.md steps 1-10 — steps 1-5 as before, steps 6-10 staging the
two-Kaspars crucible frames listed below. This section's per-frame notes
remain the background map; the run-sheet is the operating order.

Ledger state at triage: 397 prepped / 0 certified / 287 registered; 234 items
stale >24h. Method: content-aware classification (every .txt opened; tiny
right-page table reads are REAL - one-live-page spreads hold ~6 household
rows), then an adversarial verification round (4 independent lenses: cert-path
completeness, dead-lead risk, hidden-thread-in-breadth, mechanical arithmetic)
that moved 23 items and killed 3 classifier bugs. Every placement is traceable
to a handoff section; item-level detail with ledger ids + reasons lives in
scratch/prep_de/triage_draft.json (regenerate: scratch/prep_de/triage_prepped.py).

FINAL COUNTS: (a) 181 thread-critical | (b) 23 dead/superseded | (c) 193 breadth.

### (a) THREAD-CRITICAL, 181 items, in certification order

- STEP 1 - 1777 Kaspar entry: 216_folio97_1777 (read + entry crop YPOZ... +
  4 control crops: parocho/Levante/Margaretha/baptizante).
- STEP 2 - 1779 entry: 225_folio43_1779 (read + crops 003126/003402 +
  controls nata/Joannes MACHINE-VERIFIED, Georgius/conjugum candidates).
- STEP 3 - C035 couple p.103: 03168_03_0009R (reads plain+titan + crops
  024347-series; ledgered under 023736_00..02 - naming discrepancy, same
  frames) - NEW CONTROLS 12 Sep: Nicolaus/Hofmann/Brunner CLEAN
  (ctrl_20260912_144023_00/02/03); 'ffel' = FRAGMENT, VOID.
- STEP 4 - Lorenz household p.118: 03168_03_0019L (reads + 025614_00..05) -
  NEW CONTROLS 12 Sep: Brunner/Johannes/Nicolaus/Mohr/Werb CLEAN
  (ctrl_20260912_143916_01/02/04/06/07); 'Eltern' = PRINT-RISK (table label,
  likely printed hand - eye must confirm hand before use); 'nner'/'der' VOID
  (fragment / function word).
- STEP 5 - Heinlein/Heinisch cells: 03161_03_0018 + 0019 (+deathindex7783
  variants), 03168_01_0013, 03168_01_0017 ('Kaspar Haeuntein'),
  03168_01_0033R (Andreas Heinisch), + cell crops (201739_00..07,
  021219_*, 021448_*, 023154_*).
- TWO-KASPARS CRUCIBLE (E0060): 03_0006R (Brnkon Cas), 03_0019R (Kaspar
  Glueckert b.1779), 03_0021R (frater Laurits fol.10), 03_0022R (Haspar
  Gruenner x Anna Baunlein), 04_0002R (KASPER LORENTZ), 04_0006R + 04_0006L
  (ref-152 children + household head - 0006L was 6o-queued, nearly buried
  in breadth, promoted), 04_0009R (Fol.156), 08_0025_folios44-45 (Brünner
  death 1775; crop-read crop_folio45_bottom = its only prepped read),
  228_folio39_1776 + 08_0027/08_0028 (1776-78 death window; NOT handoff-named
  - kept for the window incl. 'Vidua Barbara Bruecknerin'; record session may
  demote), 220_death_index_1770-1783 (same caveat), 03161_03_0009
  (kurrent27457 read: B-register rows, Lorenz x Kunigunde class).
- BR-BLOCK TABLE RUN: 03168_03_0003R-0027R right pages (reads + crops
  023736/024111/041650 series) + 04_0012R (Stephanus children, copulirt 1810
  Joh. Gg. Stephan).
- BAEUMLEIN TABLES vol-02: 03168_02_0013-0026 + 0007R/0009R (Barth Nr.3/4 =
  Kaspar ref Nr.4) + 0019R (Jochim x 'Dauelin') + 6f cell crops
  (003143/003159/003205/003212/003220/003228 garble keys).
- W/WERB (6p owed #2, section-7 policy): 03168_07_0001R (Nr.79 p.374,
  Heinrich Herrmann x A. Maria WERB), 03168_02_0001R + 02_0001_household
  (W index, five Werb households), 04_0001R, 04_0007R (Werb x Baeurlein +
  Haeuringer), 01_0035 (+household; Wohlfart x Brunner/Sack daughter),
  01_0029L (Schnaus x Anna BRUEHNER), 01_0024 (Valentin Werk/Werb refs
  156.157 - the 6o anchor; kept (a) on content against a superseded-map
  demote claim).
- INDEX CELLS WITH THREAD ROWS: 01_0004/0005/0006 (Kaspar cells, Lorenz x
  Kuenigunde, Baeunlein wives; 0004's transcript is local but NOT a ledger
  item), 01_0014 (Barb. Brunner column), 01_0023R (NICLAUS BRUNNER),
  01_0026R (Kaspar GLUECKORF - Glueckert thread), 01_0029R (GLUECKERT +
  Stinus KASPAR), 02_0002R (Anton KASPAR) + section-2 KWS crops
  (FIRJ/UQKG/CQHT/OJUY/YPOZ/ZHMS/HESM).
- prep_de tooling bundle (infra enabling cert, not itself evidence).
- entry_dispute_2x: TEST artifact holding the ONLY read anywhere of
  'vidua Eva Brunlein de Homb[rechtshausen]' - C035 surname/parish;
  re-stage as evidence crop before any ledger cleanup.
- p128_agnes_half: uncertain half-page read, kept on-thread - handoff 5
  step 3b makes a Heinlein daughter Agnes x Bruenner cell DECISIVE for the
  two-Kaspars reading; re-aim the crop, do not bury (doctrine 5).

### CONTROLS, 12 Sep second pass (SUPERSEDES the 12 Sep first-pass control
lines in (a) above - read before using any ctrl_ card)

Three make_control defects found and fixed this pass (all measured, tool
committed):
1. ASCII-only tokens split words at umlauts ('Klöffel'->'Kl'+'ffel',
   'Bränner'->'Br'+'nner') - the root cause of the 'ffel'/'nner' fragment
   cards this file recorded earlier today.
2. The merged-blob guard (segment > 0.6x line width rejected) also rejected
   every ONE-WORD-per-line index cell, so 03161_03_0018 yielded zero
   candidates. Full-width segments are now admitted on single-token lines
   only; the blob guard stays on multi-token lines.
3. zip(want, segs) paired the first wanted token with the first segment
   whatever its position. CONSEQUENCE FOR THE FIRST-PASS CARDS: 143916_01
   'Brunner' frames LORENZ ink, 144023_03 'Brunner' frames KASPAR+Anna ink,
   143916_06 'Mohr' frames BARBARA ink. Those batches (143829/143916/144023)
   are UNSAFE with their written expects - the re-cuts below supersede them.
   Rule that follows: a control runs only when its expect matches the ink
   the eye actually sees in the crop.
Also fixed: CLAHE witnesses had silently failed since 11 Sep (stale
preprocess.process call swallowed) - fixed + backfilled, 116 witnesses now
exist for every cut.

V2 CUTS + GRADES (49 cards, ctrl_20260912_153* batches; full per-card detail
in scratch/prep_de/ctrl_grades_12sep_v2.json; contact sheets
ctrl_sheet_v2_1..5.png; RUNSHEET.md carries the per-step CLEAN lists):
- 03168_01_0013: 7 CLEAN (Maria/Georg/Hepp/Elisabetha/Hofmann/Nicolaus/
  Katharina; 'Kath.' VOID abbreviation).
- 03168_01_0017: 3 CLEAN (Jacob/Katharina/Jaeger).
- 03168_01_0005: 6 CLEAN (Johann/Kaspar/Anna/Bauer/Eva/Johannes) + Marg
  CLEAN-with-note + Bulheller VOID (3x stacked instances).
- 03161_03_0018 (death index): ONE clean control - Gehling (153055_03).
  Everything else VOID: printed fraktur headers, abbreviations, 3x stacks.
- 03161_03_0019 (death index): Jakob + Adam CLEAN (eye-confirm Adam's
  capital); 'Johannes' and 'Mai' SPLIT grades (panel CLEAN, chair VOID at
  full size - expect not crisply legible / trailing dot) - treat as
  unavailable unless a human eye passes them.
- 03168_03_0009R: Nicolaus/Hofmann/Klöffel CLEAN; 'Brunner' card is CLEAN
  BUT graders report umlaut-like dots over the u (eye confirms; the dots
  are what the reads adjudicate) - do not use it on a read whose question
  concerns that spelling (26a).
- 03168_03_0019L: Eltern (graded kurrent; eye confirms hand before use)/Alter/Name/Johannes/
  Nicolaus/Mohr CLEAN; 'Brunner' CLEAN-flagged (possible dots - eye
  confirms); 'der' VOID.

STAGING-GRADE CAVEAT: the grading panel was same-model (Z.AI routing) - NOT
the two-family independence the record lane requires. Every card still says
CONFIRM BY EYE BEFORE USE; the record session's eye pass remains the gate.

OWED cuts (free, minutes): 03168_01_0033R controls
(make_control --stem 03168_01_0033R); re-cut of the 0013 'Heinisch
Elisabetha' + Heinrich-Andreas household cells (6l's '021447' series is not
on disk under that name; 6j's '021517' = the 021448 files).

### (b) DEAD / SUPERSEDED - 23 items, never re-pay

- BLANK machine-verified (4c/6j ink measurements): 01_0025L reads x2;
  matricula:03168_01_0012 crops (201739_08/09 - superseded by corrected 4c,
  right half + bottom-left are blank/shadow).
- EMPTY re-read with surviving real transcript: 01_0016.jpg (Sep-2 K-index
  transcript stands in (c)).
- EMPTY left page (spread protocol): 01_0008L x2 (E/F right page has a real
  read in (c) - check E/F completeness there).
- SHELL/STRIP: 03_0000.
- ZERO-BYTE crops: crop_bi10L/R, crop_di10-12 x13.
- DUPLICATE TEST read: 0009_kurrent27457_test (byte-identical primary to the
  kept real read; nothing lost).
- HUMAN EYES (not ledger items - their failed reads were never ledgered):
  01_0009L + 0013L machine-unreadable twice (6p #3); frames go to Derek's
  eyes; 0013L content is covered by the Sep-2 full-frame read (in (a)).

### (c) BREADTH - 193 items

Index completeness (E/F/G/K-Z tails incl. 01_0012 stray G-only read),
03158-03160 non-thread frames, 03161_01/02/04 index frames, vol-02 A-block
+ 0027-0030, 03_0001/0002 A-block, 03159_04 (concurrent-lane frames, out of
prep scope). PROMOTION NOTES: 03161_03_0013/0014_b1783 -> (a) if the 1779
marriage certifies (C035 children window); 03161_03_0016/0017 demoted here
per 4a's explicit negative BUT 4b's caveat stands (KWS absence proves
nothing) - a blind sweep may restore them.

### pile (c) certification costs — one line per item (staging breadth
pass, 12 Sep; regenerate: scratch/prep_de/cert_costs.py). Cost model:
fresh HTR ~2 cr/frame (measured 4a/6p); frame fetch, control cuts,
cell crops and the blind pair are all free, so a frame whose read is
already local certifies for 0 cr. Readers per policy: ONE
cowork-opus + ONE cowork-fable blind pair per target (two votes;
courier is an optional third, never required). Twin entries (same
read re-ledgered as .jpg / _titan / _deathindex* / _kurrent27457 /
_household) certify JOINTLY - one control + one blind pair covers
them all.

Totals: 193 items = 8 crop items, 91 twins
(no extra cost), 1 artifact-id keys to locate,
0 frames to fetch (free), 0 reads needing a fresh
HTR pass. Base total: ~0 credits. PLUS two CONDITIONAL
items (03161_03_0016/0017, the 4a-negatives): ~2 cr EACH if a blind
sweep restores them - so worst case ~4 cr, well inside the ~170 remaining (Oct 1 adds 200).
- WL-fc372c24 03158_01_0003: read local (57 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-4d81ca1c 03158_01_0003: read local (57 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-fc372c24 - certify jointly, no extra cost
- WL-13951bf6 03158_01_0006: read local (51 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-6c619b54 03158_01_0006: read local (51 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-13951bf6 - certify jointly, no extra cost
- WL-adcd8983 03159_01_0008: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-a1225a93 03159_01_0008: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-adcd8983 - certify jointly, no extra cost
- WL-bce5aa9f 03159_01_0020: read local (109 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-6cf33cb1 03159_01_0020: read local (109 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-bce5aa9f - certify jointly, no extra cost
- WL-0df2a0ae 03159_03_0005: read local (107 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-417aa5f5 03159_03_0005: read local (107 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-0df2a0ae - certify jointly, no extra cost
- WL-d79e5cb2 03159_04_0011: read local (117 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-a76e5fcc 03159_04_0011: read local (117 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-d79e5cb2 - certify jointly, no extra cost
- WL-1ab06202 03159_04_0024: read local (99 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-72526d64 03160_08_0023: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-137f1fed 03160_08_0023: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-72526d64 - certify jointly, no extra cost
- WL-a8d3d610 03160_08_0024: read local (112 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-bb9781fa 03160_08_0024: read local (112 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-a8d3d610 - certify jointly, no extra cost
- WL-3bbae7d2 03160_09_0001: read local (139 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-f44c7d62 03160_09_0001: read local (139 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-3bbae7d2 - certify jointly, no extra cost
- WL-1ba5d2f1 03160_09_0006: read local (90 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-96f6c959 03160_09_0006: read local (90 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1ba5d2f1 - certify jointly, no extra cost
- WL-e685a6cc 03160_09_0012: read local (170 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-05c6a2e3 03160_09_0012: read local (170 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e685a6cc - certify jointly, no extra cost
- WL-2c70dabc 03160_10_0001: read local (271 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-2128f57f 03160_10_0001: read local (271 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-2c70dabc - certify jointly, no extra cost
- WL-1539edde 03161_01_0009: read local (125 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-c97fd575 03161_01_0009: read local (125 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1539edde - certify jointly, no extra cost
- WL-ea241055 03161_01_0009: read local (125 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1539edde - certify jointly, no extra cost
- WL-cd19fcb6 03161_01_0010: read local (121 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-51958789 03161_01_0010: read local (121 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-cd19fcb6 - certify jointly, no extra cost
- WL-a90d017a 03161_01_0010: read local (121 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-cd19fcb6 - certify jointly, no extra cost
- WL-c83b0500 03161_01_0011: read local (141 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-306c2966 03161_01_0011: read local (141 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-c83b0500 - certify jointly, no extra cost
- WL-c8bd9d45 03161_01_0011: read local (141 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-c83b0500 - certify jointly, no extra cost
- WL-f4678cb1 03161_03_0001: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-2d62a1b5 03161_03_0001: read local (120 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-f4678cb1 - certify jointly, no extra cost
- WL-0e962073 03161_03_0002: read local (128 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-542d0014 03161_03_0002: read local (128 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-0e962073 - certify jointly, no extra cost
- WL-8cf3cf3e 03161_03_0003: read local (27 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-1c268df4 03161_03_0003: read local (27 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-8cf3cf3e - certify jointly, no extra cost
- WL-abf5e20f 03161_03_0004: read local (6 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-a95dde70 03161_03_0004: read local (6 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-abf5e20f - certify jointly, no extra cost
- WL-56e27988 03161_03_0005: read local (72 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-27c6e62b 03161_03_0005: read local (72 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-56e27988 - certify jointly, no extra cost
- WL-98452577 03161_03_0006: read local (122 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-45a7731e 03161_03_0006: read local (122 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-98452577 - certify jointly, no extra cost
- WL-f1c791f6 03161_03_0008: read local (207 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-c9e5dbc1 03161_03_0008: read local (207 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-f1c791f6 - certify jointly, no extra cost
- WL-4fe7804b 03161_03_0010: read local (202 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b1e509ae 03161_03_0010: read local (202 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-4fe7804b - certify jointly, no extra cost
- WL-55df7d07 03161_03_0011: read local (215 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-3e7b782d 03161_03_0011: read local (215 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-55df7d07 - certify jointly, no extra cost
- WL-06778b66 03161_03_0012: read local (204 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-d2d5a605 03161_03_0012: read local (204 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-06778b66 - certify jointly, no extra cost
- WL-39f3fffb 03161_03_0013: read local (203 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | promotes to (a) if the 1779 marriage certifies
- WL-ca952679 03161_03_0013: read local (203 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-39f3fffb - certify jointly, no extra cost; promotes to (a) if the 1779 marriage certifies
- WL-a059dde4 03161_03_0014: read local (145 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | promotes to (a) if the 1779 marriage certifies
- WL-b35337f4 03161_03_0014: read local (145 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-a059dde4 - certify jointly, no extra cost; promotes to (a) if the 1779 marriage certifies
- WL-43b7784c 03161_03_0016: read local (206 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | 4a-negative; a blind sweep restoring it costs a fresh read ~2 cr
- WL-3029b5b4 03161_03_0017: read local (206 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | 4a-negative; a blind sweep restoring it costs a fresh read ~2 cr
- WL-065f4c60 03161_03_0020: read local (211 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-dbee0dc9 03161_03_0020: read local (211 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-065f4c60 - certify jointly, no extra cost
- WL-fbc34124 03161_03_0021: read local (207 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b696013c 03161_03_0021: read local (207 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-fbc34124 - certify jointly, no extra cost
- WL-d7477e44 03161_03_0022: read local (142 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-d926a5d1 03161_03_0023: read local (171 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-26120caa 03161_03_0023: read local (171 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-d926a5d1 - certify jointly, no extra cost
- WL-b0a682d8 03161_03_0024: read local (203 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-8e500e7b 03161_03_0024: read local (203 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-b0a682d8 - certify jointly, no extra cost
- WL-16d6252b 03161_03_0025: read local (203 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-780afc5d 03161_03_0025: read local (203 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-16d6252b - certify jointly, no extra cost
- WL-4bcd84bc 03161_03_0026: read local (201 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b7c0f952 03161_03_0026: read local (201 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-4bcd84bc - certify jointly, no extra cost
- WL-1ccb8359 03161_03_0027: read local (205 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-17a09d03 03161_03_0027: read local (205 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1ccb8359 - certify jointly, no extra cost
- WL-a4c0cf34 03161_03_0028: read local (184 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-fc073450 03161_03_0028: read local (184 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-a4c0cf34 - certify jointly, no extra cost
- WL-264495f3 03161_03_0029: read local (215 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-7dd969db 03161_03_0029: read local (215 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-264495f3 - certify jointly, no extra cost
- WL-3a31a654 03161_03_0030: read local (184 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b0c1588e 03161_03_0030: read local (184 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-3a31a654 - certify jointly, no extra cost
- WL-16503c77 03161_03_0031: read local (114 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-11c03a11 03161_03_0031: read local (114 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-16503c77 - certify jointly, no extra cost
- WL-e848191c 03168_01_0007: read local (41 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-bea6abe5 03168_01_0008R: read local (70 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-02887e50 03168_01_0008R: read local (70 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-bea6abe5 - certify jointly, no extra cost
- WL-886a6f92 03168_01_0009R: read local (36 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-d23f6796 03168_01_0009R: read local (36 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-886a6f92 - certify jointly, no extra cost
- WL-2493b335 03168_01_0012: read local (47 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-25f1b0d0 03168_01_0012: read local (47 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-2493b335 - certify jointly, no extra cost
- WL-29265e64 03168_01_0012: read local (47 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-2493b335 - certify jointly, no extra cost
- WL-f6a4060a 03168_01_0013R: read local (105 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b6e1ab24 03168_01_0013R: read local (105 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-f6a4060a - certify jointly, no extra cost
- WL-c319e170 03168_01_0016: read local (4 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b752da42 03168_01_0027L: read local (80 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-6ac1251f 03168_01_0027L: read local (80 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-b752da42 - certify jointly, no extra cost
- WL-e500df1a 03168_02_0001: read local (102 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-f6177df9 03168_02_0001: read local (102 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e500df1a - certify jointly, no extra cost
- WL-bc715c2f 03168_02_0003: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-2d70e145 03168_02_0003: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-bc715c2f - certify jointly, no extra cost
- WL-7c659ea8 03168_02_0004: read local (34 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-ece3bf8d 03168_02_0004: read local (34 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-7c659ea8 - certify jointly, no extra cost
- WL-0f3333f1 03168_02_0005: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-ae2dec33 03168_02_0005: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-0f3333f1 - certify jointly, no extra cost
- WL-24638de8 03168_02_0006: read local (43 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-39132ffc 03168_02_0006: read local (43 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-24638de8 - certify jointly, no extra cost
- WL-e249d2f9 03168_02_0008: read local (39 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-a195d328 03168_02_0008: read local (39 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e249d2f9 - certify jointly, no extra cost
- WL-58c73aea 03168_02_0010: read local (61 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-48c08bbd 03168_02_0010: read local (61 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-58c73aea - certify jointly, no extra cost
- WL-5317beee 03168_02_0011: read local (18 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-46ec360d 03168_02_0011: read local (18 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-5317beee - certify jointly, no extra cost
- WL-e8e21371 03168_02_0012: read local (74 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-33776870 03168_02_0012: read local (74 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e8e21371 - certify jointly, no extra cost
- WL-220bd133 03168_02_0027: read local (13 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-db3e1015 03168_02_0027: read local (13 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-220bd133 - certify jointly, no extra cost
- WL-1a4297e8 03168_02_0028: read local (92 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-05a602ca 03168_02_0028: read local (92 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1a4297e8 - certify jointly, no extra cost
- WL-53899a32 03168_02_0029: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b0204564 03168_02_0029: read local (8 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-53899a32 - certify jointly, no extra cost
- WL-2a395ca8 03168_02_0030: read local (61 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-3e0e5110 03168_02_0030: read local (61 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-2a395ca8 - certify jointly, no extra cost
- WL-fe6cb62f 03168_03_0001: read local (12 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-344519b1 03168_03_0001: read local (12 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-fe6cb62f - certify jointly, no extra cost
- WL-98f17fed 03168_03_0001R: read local (14 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-17a213b0 03168_03_0001R: read local (14 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-98f17fed - certify jointly, no extra cost
- WL-8acd0c4c 03168_03_0002R: read local (17 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-ce4ca9dc 03168_03_0002R: read local (17 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-8acd0c4c - certify jointly, no extra cost
- WL-908e5c3e 03168_03_0004L: read local (39 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-1a81943a 03168_03_0004L: read local (39 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-908e5c3e - certify jointly, no extra cost
- WL-4584604c 03168_03_0006L: read local (41 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-32240327 03168_03_0006L: read local (41 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-4584604c - certify jointly, no extra cost
- WL-5f084ceb 03168_03_0008L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-a58ea1f5 03168_03_0008L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-5f084ceb - certify jointly, no extra cost
- WL-ab8a924b 03168_03_0010L: read local (37 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-8efa325a 03168_03_0010L: read local (37 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-ab8a924b - certify jointly, no extra cost
- WL-3065d72e 03168_03_0012L: read local (40 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-8595705c 03168_03_0012L: read local (40 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-3065d72e - certify jointly, no extra cost
- WL-5feae8df 03168_03_0014L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-9e82f064 03168_03_0014L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-5feae8df - certify jointly, no extra cost
- WL-dab80d8b 03168_03_0016L: read local (52 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-863fce77 03168_03_0016L: read local (52 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-dab80d8b - certify jointly, no extra cost
- WL-e6b9e3cc 03168_03_0017L: read local (43 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-3a982c9b 03168_03_0017L: read local (43 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e6b9e3cc - certify jointly, no extra cost
- WL-74f15d57 03168_04_0002L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-2b231c52 03168_04_0002L: read local (38 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-74f15d57 - certify jointly, no extra cost
- WL-eb49f75b 03168_04_0003R: read local (13 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-9a13f524 03168_04_0003R: read local (13 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-eb49f75b - certify jointly, no extra cost
- WL-1c33d3e3 03168_04_0004L: read local (39 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-00af2c8f 03168_04_0004L: read local (39 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1c33d3e3 - certify jointly, no extra cost
- WL-08e6ba34 03168_04_0004R: read local (53 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-8270811c 03168_04_0004R: read local (53 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-08e6ba34 - certify jointly, no extra cost
- WL-1d054547 03168_04_0005R: read local (10 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b6815334 03168_04_0005R: read local (10 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-1d054547 - certify jointly, no extra cost
- WL-04b62380 03168_04_0008L: read local (51 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-541b6a63 03168_04_0008L: read local (51 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-04b62380 - certify jointly, no extra cost
- WL-4dd9dde5 03168_04_0008R: read local (49 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-fbf547d8 03168_04_0008R: read local (49 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-4dd9dde5 - certify jointly, no extra cost
- WL-983c028c 03168_04_0010L: read local (31 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-8b09e560 03168_04_0010L: read local (31 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-983c028c - certify jointly, no extra cost
- WL-50f7476f 03168_04_0010R: read local (35 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-28657ad9 03168_04_0010R: read local (35 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-50f7476f - certify jointly, no extra cost
- WL-becc48f2 03168_04_0011R: read local (8 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-d6844674 03168_04_0011R: read local (8 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-becc48f2 - certify jointly, no extra cost
- WL-47f7c260 03168_04_0012L: read local (24 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-52018990 03168_04_0012L: read local (24 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-47f7c260 - certify jointly, no extra cost
- WL-f7087248 03168_04_0030R: read local (49 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-60c111f9 03168_04_0030R: read local (49 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-f7087248 - certify jointly, no extra cost
- WL-af9b8a84 03168_04_0031R: read local (8 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-541c3171 03168_04_0031R: read local (8 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-af9b8a84 - certify jointly, no extra cost
- WL-bec26137 03168_04_0032R: read local (17 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-b9f5f2c6 03168_04_0032R: read local (17 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-bec26137 - certify jointly, no extra cost
- WL-22356e21 03168_04_0033R: read local (24 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-02734474 03168_04_0033R: read local (24 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-22356e21 - certify jointly, no extra cost
- WL-0a8dd80d 03168_04_0034R: read local (30 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-c1a4e555 03168_04_0034R: read local (30 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-0a8dd80d - certify jointly, no extra cost
- WL-e58d4e8c 03168_04_0035R: read local (13 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-91027726 03168_04_0035R: read local (13 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-e58d4e8c - certify jointly, no extra cost
- WL-f1b75712 03168_05_0001R: read local (43 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-7175d772 03168_05_0001R: read local (43 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-f1b75712 - certify jointly, no extra cost
- WL-c6d5a719 03168_06_0001R: read local (31 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-840a6873 03168_06_0001R: read local (31 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-c6d5a719 - certify jointly, no extra cost
- WL-c528efcb 03168_08_0001R: read local (35 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr
- WL-ece273e4 03168_08_0001R: read local (35 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | twin of WL-c528efcb - certify jointly, no extra cost
- WL-e3df6237 03168_02_0022: read local (67 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003205.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-46250cee 03168_01_0006: read local (66 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003120.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-2ae27761 03168_02_0021: read local (14 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003159.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-94a4ba23 03168_02_0016: read local (67 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003220.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-6e16b5cc 03168_02_0015: read local (12 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003143.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-72889cca 03168_02_0025: read local (4 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003212.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-fa360286 03168_02_0026: read local (33 ln), frame disk (calibration/) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_003228.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it
- WL-700286af crop_folio46_top: read local (20 ln), frame n/a (artifact id) | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | key is an artifact id, not a frame - locate its frame from the ledger entry before certifying
- WL-ab16e2c5 03168_01_0007: read local (41 ln), frame disk | certify: same-hand ctrl + cell crops (free) -> blind pair opus+fable | est 0 cr | crop already cut (C:\Users\derek\hunter-knotts\scratch\mcp_crops\crop_20260911_015932_08.jpg) - certify the crop as-is; blind pair on the crop, re-cut from the frame only if a read requests it; shares frame with WL-e848191c - may certify together

### Ledger gaps found while triaging (input fixes for the next ledger pass)

- Handoff-named frames with NO prepped ledger item (transcript local in
  tk_results or frame fetched, never ledgered - do not hunt for them):
  03168_01_0004, 08_0025_folios44-45 (reads), 01_0009L/0013L (failed reads),
  01_0012R, 03161_03_0000, 01_0001/0003, 02_0002, 03_0015, 04_0000.
- 6l's crop series '024347' is ledgered as '023736' (same frames/purposes).
- make_control output names use second-resolution timestamps: two runs in the
  same second OVERWRITE each other (bit this session: 0009R's first wide run
  was clobbered by 0019L; re-cut after). Manifest keeps both base_ids - newest
  timestamp per base_id wins.

## 9. CREDIT BALANCE CONFIRMED (13 Sep ~21:30 ET, from Derek directly)

**223 credits.** API cannot show the balance (verified: all endpoints 401/404
on this plan); Derek checked the Transkribus web UI. Authorization given for
thread-critical reads while the Opus session certifies. Policy stays
certify-first; breadth only after the thread-critical pile shrinks.
14 Sep infra session spent 19 (volume-09-12 W-block hunt, section 6r below)
=> ~204 remain. Broker journal cap 19/60 per rolling 24h.

## 6r. THE W-BLOCK HUNT (14 Sep infra session, 19 credits, all lead-grade)

VOLUME GEOGRAPHY, now measured (probe reads, margin numbers machine-read):
- vol07 starts H, Nr.79, p.374 (known). vol09 starts Nr.112, p.480 (Roth/
  Stadelmann). vol10 starts Nr.126, p.533 (Schleicher/Schnau). 11_0001R is
  odd (column headers + teachers "Kasper Gerhard, Lehrer" / "Adam Weder,
  Lehrer" + W names mixed - possibly a special section; both pages live).
  11_0035L is BLANK (paid 1 credit to learn; profile said live, was shadow).
- THE W-BLOCK STARTS AT 12_0001L: Johann Werb household, parents
  "Joh. Georg Werb x Marg. Beauelein" (another Baumlein-shaped marriage),
  Nr.158, then Wienheimer Nr.159 (12_0002R, p.641), Waechner/Wuechner
  Nr.160 (12_0005R, p.646). THE W SECTION IS NOT INTERNALLY ALPHABETICAL
  (Werb < Wienheimer < Waechner at consecutive Nrs) - letter-walking does
  not work inside it; only Nr order rules.
- 12_0003L/0004L (Nr.159 children): Wienheimer x Willinger cluster incl.
  outside-parish leads (v. Ostheim, v. Kreuzthal, Ebertshausen reference).

THE W-INDEX DECODED (01_0035 household transcript, already local - free):
- TWO "Wohlfart Georg" cells: (1) x [daughter of Petus Brunner x Barbara
  Sack] refs "35.16.29.40" - THE THREAD HOUSEHOLD; (2) x [v. Joh. Butheller
  x A. Marg. Henneberger] refs "26. Uff / 25.16.29.40.". Plus Wohlfart
  Johann x [Joh. Bulheller x Elisab. Kuempfen] "21. Uff".
- "Werb Georg x Marg. Baeuslein b.7.1 fl." refs 35.36.29.80 - a FOURTH
  Werb-Baumlein marriage for the C035 cluster.
- "Werb Veltin ... 22.37.102.156.158. 10ff." - Valentin Werb (the 1777
  Brackner-Dorothea groom, 6q) WITH A "10ff." REF. The W cells' trailing
  small numbers ("21. Uff", "26. Uff", "10ff.", 35.16.29.40) are FOLIO-
  SHAPED, NOT late-volume Nrs; "Uff" garbles "ff." What volume those folios
  index is NOT settled (see 6p item 1 analysis below - all computable
  readings of "fol. 10" land on already-read frames with no hit).
- IN FLIGHT at write time: 12_0006L..12_0012L (Nr.160+ run) to bracket the
  Wohlfart households and the five Werb cells of the W-index (02_0001R).
  Collect: python tools/tk_broker.py collect.

FINAL RESULTS of the 14 Sep spend (24 credits total, all lead-grade):
- 12_0002R Nr.159 p.641 Wienheimer; 12_0003L/0004L Nr.159 children (mixed,
  outside-parish leads v. Ostheim / v. Kreuzthal); 12_0005R Nr.160 p.646
  Waechner/Wuechner; 12_0006L-12_0012L Nr.160+ with 1800s families
  (12_0010R is a children table b.1861-1892). The W households of the
  1700s thread generation are NOT in 12_0002-0012.
- Vol-11 bracketed by probes: 11_0002R=Nr.143 p.588 (Stephan), 11_0017R=
  Nr.150 p.611 (Stuehler) -> vol-11 = Nr.143-157, letters S/St. Werb@158
  (12_0001L) is therefore the FIRST W household of the run, exactly.
- THE VOL-04 HEADS (6o's owed left pages, now read):
  * 04_0006L = CASPAR ENDRES x Barbara Mueller (copul. 1772 June; parents
    Jacob et Elisabetha; wife's parents Sebaldus et Barbara; a Margaretha
    Schneider v. Beckertshausen) - so the p.152 children of "Kaspar's ref
    152" belong to the ENDRES household, not a Bruenner. The record session
    must reconcile what "152" in Kaspar's index cell actually cites.
  * 04_0007L = BLANK (terminal-empty; the Georg Werb x Margaretha Baeurlein
    household at p.153 has NO left-page head - do not re-pay).
  * 04_0002L = NICOLAUS BUTHELLEN household (parents Kaspar Bulheller x
    Katharina Kloeffel; a Kaspar Mueller v. Kleinmuenster) - thread-adjacent
    via the W-index cell "Wohlfart Georg v. Joh. Butheller".
- WHERE THE THREAD WOHLFART STILL HIDES (next session's frontier): (a) the
  unread OPPOSITE halves of vol-12 (12_0003R 9.84%, 12_0004R 6.92%,
  12_0006R 9.26%, 12_0008R 10.56%, 12_0012R 6.55% - all above the 3%
  live-bar on their side); (b) 11_0030-11_0034 (Nr.155-157 if the St-run
  ends early); (c) KWS cannot help - those pages are unread server-side.
  Any of these is a 1-2 credit read aimed by this map.

FOL.10 HUNT, narrowed by elimination (free, from local transcripts):
- printed p.10 = index B-section page (tables start ~p.48; index = pp.1-44)
  -> impossible for a household.
- table-folio restart counting (one live folio per frame from 02_0003):
  fol.10 = 02_0012 -> read, holds Baumach households, no Brunner/Lorenz.
- two-page-spread counting: fol.10 ~ 02_0014 -> read, Baunlein households
  ("Casper Laurentius" b.1866 is a LATER descendant, dead end).
- in-table citation style ("Fol. 156" from p.118 -> p.156 verified) implies
  folio == printed page -> contradicts the two readings above only if the
  index's small refs are table pointers. UNRESOLVED CLASS: the pointer may
  use the ORIGINAL BINDING's foliation (pre-microfilm), not computable from
  disk. KWS "frater" has exactly ONE hit corpus-wide (03_0021R itself).
  RECOMMENDATION: record session adjudicates the W-index cell reading first
  (the "10ff." sits in a WERB cell - if Valentin Werb's household is what
  "fol.10" points at, the 12_0006-12_0012 reads may literally contain it).

## 10. MATRICULA FETCH METHOD — SOLVED (14 Sep infra session; supersedes the
##     13 Sep "owed documentation" note)

THE 8 MISSING VOL-03 TAIL FRAMES ARE ON DISK. No browser, no JS reverse-
engineering was ever needed: the URL pattern was already recorded, just not
where the 13 Sep session looked.

THE METHOD (the standing recipe, now written down):
- The register's browse page is JS, yes — but the ORIGINAL FETCHER never used
  it. It used per-frame maps at record/archives/matricula_<vol>_frames.json
  (vols 03158/03159/03160/03161/03168; 416 keys for 03168), each value a
  base64url-encoded direct image URL. Decode + fetch with
  scratch/bg_matricula_fetch.py <volume> <frame> ... (human-paced 2.5 s,
  appends scratch/matricula/fetch_log.jsonl).
- THE PATTERN ITSELF (for frames not in any map):
  http://hosted-images.matricula-online.eu/images/matricula/DE-ABW/images/
  03168_Mechenried/DAW_Amtsbuecher-aus-Pfarreien_<vol>_<fiche>_<NNNN>.jpg
  — host hosted-images.matricula-online.eu (NOT data.; that is why the 13 Sep
  guesses 404'd), DE-ABW = Staatsarchiv Bamberg holding, series
  "DAW_Amtsbuecher-aus-Pfarreien". No login, no token, Mozilla UA.
- R/L halves: local crops at native scale, x = W//2 to W (R) / 0 to W//2 (L),
  JPEG q90. Verified against the existing 0027 pair (crop origin W/2).

DELIVERED 14 Sep ~00:00 ET (fetch_log.jsonl has the receipts):
- 03168_03_0028..0035 full frames (0.5-1.1 MB each, real content).
- 03168_03_0028R..0035R right halves cut per convention.
- Ink profiles (6j protocol: interior cols, y450-2300, <170, pct dark) in
  scratch/matricula/vol03_tail_profile.json: 0028/0030/0032/0034 right-page-
  live (L 2.1-4.0%); 0029/0031/0033/0035 live BOTH pages (L 9.9-14.1%) —
  profile again before paying for a read; some "both-live" may be shadow.
- These frames are BREADTH (BR-block continuation tables pp.130-137), not
  thread-critical. Thread-critical reads for the W-households and vol-04
  left pages are ALREADY DONE.
