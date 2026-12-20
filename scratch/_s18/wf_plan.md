## 1. THE FASTEST PATH TO A CLOSED SLOT TODAY

**Direct answer: no document on this disk can fill slot 128 or 129, and the three candidates that looked as if they could were each refuted. Three refutations changed this plan, and here is where.**

*The Moses Hunter will is finished, not unread.* I verified it myself: `record/sources.json` now carries `media/383_1855_will_Jessamine_KY_Will_Book_I_p185_legatee_clause.jpg`, route_id RT0019, captured 2026-09-08T06:53:25, with `verified_against_image` naming **four** passing blind runs — r0486_20260917_112051 (cowork-opus) and r0486_20260917_112103 (cowork-fable), then r0488_20260917_113613 and r0488_20260917_113615 on a 2x re-render — and `record/negatives.json` N047 (route RT0019, dated 2026-09-17) records six named legatees and no Thomas. The "six native-resolution frames, abandoned, the fastest possible move on slot 128" finding was written before the 11:20–11:37 runs and the 12:03 `sources.json` write. Do not re-dispatch frame 466's legatee band.

*The Atha / "Settlements [I] 236" route is dead as framed.* The refutation is load-bearing: page 236 — the left leaf of the frame registered as `media/374` — holds the close of the sale bill of Thos. J. Brown's estate and the 2 Oct 1855 settlement of James Hiter's estate by Melvin L. Hiter. No Hunter is on it. And on `media/349` the "236" stands in the plain SETTLEMENTS column, whose nearest explicit book letter above it is **J**, not I. Cutting the left 2,606 px of that frame would spend two reader families to register a blank.

*The Samuel-Senior relationship word is closed, not hung.* `record/readings.json`, reading_id **SH1848-relword**, records six blind reads over three rounds, the verdict *"The word does not resolve on the ink, and it is not going to,"* and the explicit withdrawal of the earlier exclusion of "son"; `record/sources.json` media/364's caption says the same. The two `pending.json` files under `scratch/vision_test/engine/sh1848-will-relword__cowork-{opus,fable}__20260907_2219{12,13}` are stale shells. Retire them; do not answer them.

**So the one concrete thing for the first hour, on disk, no login, no credit: blind two-reader certification of the Hunter block of the General Index to Wills, starting with `media/349`.** I read the fields today — all five of `media/346`–`media/350` carry `transcription: null` and `verified_against_image: 'Orchestrator read at native resolution, 6 Sep 2026 (night shift); no blind engine read yet.'` Every book-and-page target in this dig derives from that single uncertified read, and the I-236 refutation *proves* at least one of its bracketed ditto book-letters is wrong. `NEXT_SESSION.md` 22.23(2) records that FamilySearch is now signed in and that "SLOT 128 AND EVERY PRIORITY LINE ARE WORKABLE AGAIN" — so the next paid-pace hour will be spent pulling cites that come from this page. Certifying it first is the difference between a correct Lane A hour and another I-236.

Read the registered copy, not the scratch original: `scratch/jess_gi_img038`–`042.jpg` have the same dimensions as `media/346`–`350` but different sha256 (the registered copies were re-encoded), so keep the reading attached to `deploy/main/media/349_Jessamine_KY_General_Index_Wills_H_p4_frame041_Hunter_Nathl_Moses.jpg`.

I have not looked at that page's pixels and I will not invent coordinates. Cut a 1/6-scale overview to measure the bounding box of the Hunter rows, then run, per row-band:

```
python tools\reading_engine.py ask --id jgi-H-hunter-athy-row ^
  --image deploy/main/media/349_Jessamine_KY_General_Index_Wills_H_p4_frame041_Hunter_Nathl_Moses.jpg ^
  --region <X,Y,W,H measured from the overview> --scale 3 --pad 40 ^
  --script "a 19th-century American county clerk's index to wills, handwritten under printed column headings" ^
  --question "Transcribe every cell of this single index row left to right. For EACH page number, state separately whether the BOOK-LETTER cell to its left holds a written letter or a ditto mark, and quote exactly what is in that cell. Do not infer a letter from any row above." ^
  --control "name=hdr1;image=deploy/main/media/349_...jpg;region=<printed heading SALE BILLS>;expect=SALE BILLS;scale=3" ^
  --control "name=hdr2;image=deploy/main/media/349_...jpg;region=<printed heading SETTLEMENTS>;expect=SETTLEMENTS;scale=3" ^
  --reader cowork-opus
```

then the same line with `--reader cowork-fable`; dispatch each blind folder with `python tools\reader_isolation.py --prompt-file <folder>\prompt.txt --image <folder>\t1.jpg --image <folder>\c1.jpg --image <folder>\c2.jpg --model opus|fable --out <folder>\transcript.txt`, and close with `python tools\reading_engine.py answer --run <run id>`. The printed column headings are the right controls precisely because they answer none of the step's questions — the r0485 SUPERSEDED note is the standard here.

**Second, twenty minutes, also on disk: `scratch/jess_pr_HI_img470.jpg`, the page-192 leaf.** This is N047's own third reopen condition, verbatim: *"page 192 of the same volume (frame 470, the widow's relinquishment) is captured, registered and read, since RT0019's record line covers pages 185 AND 192 and only 185 has been opened."* I measured the frame: 5150 × 3912, and **no missing tiles** (zero uniform-black 512-blocks). The two skeptics disagree about where on that leaf the Hunter item sits — one reads a widow's relinquishment, the other reads the leaf head as a Wm Hager sale bill with the Hunter item lower down — so locate the band on an overview before dispatching, and do not assume the head of the leaf. This completes RT0019's named coverage. It will not fill 128.

**Do not touch `scratch/jess_pr_HI_img467.jpg` for any absence claim.** I confirmed the capture defect by measurement: a 512 × 512 pure-black void at x 1024–1535, y 0–511, sitting above a will's opening line. Absence from a partial image is not absence. Refilling that tile is Lane A.

## 2. THE COUNTY CALL

**Madison County, Kentucky — for the years that decide this. The standing priority's framing is wrong: not its record types, its county and its date window.**

The evidence, all of it already in the record. `record/log.md` line 1082 holds the bond read at source from the film "Madison. Marriage Bonds 1822–1824," images 247–248 of 523 (bond ark 3:1:9398-35L7-G, wrapper ark 3:1:9398-35L7-J, index ark 1:1:V5ZD-6VY): *"between the above bound Thomas and Polly Rentfroe, **both of Madison C[oun]ty**,"* dated the 10th of April 1822, both men signing by mark, Teste Ch. Shackleford D.C. `record/events.json` E0036 (from `media/146`) reads *"Thomas Hunter 50 m Farmer 1500 Ky"* — born Kentucky about 1800. E0227 brackets him 40–49 in the 1840 Jessamine return and E0035 puts him at Jessamine dwelling 325 in 1850, while the record notes he is absent from the 1830 Jessamine index. So his Jessamine residence begins in the 1830s, twenty to thirty years after the estate that would name his father was settled. He was of Madison at majority; his father was in Kentucky by 1800.

Against that, Jessamine has now been worked hard and has said no four times: `record/negatives.json` N044 (Samuel, RT0016), N045 (John, RT0017), N046 (Nathan, RT0020) and N047 (Moses, RT0019) — all `closes_slot: null`, all four now correctly listed as N044[STRONG] through N047[STRONG] against slot 128 in `record/queue_ledger.json` (generated 2026-09-17T11:30:55). Four Jessamine Hunter estates read; none names him. The county is telling you it is not the county. The General Index letter H holding no "Hunter, Thomas" is consistent with the same thing.

Madison, by contrast, is screened only at the will shelf. `record/log.md` line 1127 records the Madison County Will Book A (1787–1813) testator index read verbatim — *"HUGGINS, WILLIAM (Inventory A-301) → HULAND, JOHN (Inventory A-306) → IRVINE, CHRISTOPHER — NO HUNTER OF ANY KIND"* — re-confirmed by a fresh capture at `record/persons.json` line 2528 (*"HAM → HAMILTON → HARRIS admits no HUNTER"*). That same entry names the live target itself: *"If a document naming his children exists, it lives in the POST-1813 order books or the loose probate papers — the county's own court index 1787–1852 (FamilySearch DGS 7857240 / film 1534019) and Order Books ~1815–1835."* I enumerated the whole of `record/routes_log.jsonl`: RT0016–RT0020, RT0022, RT0026, RT0028 and RT0030 are all Jessamine. **There is not one Madison order-book route on the record.** That is the gap, and guardianship is the one record class that states the relationship in words: if his father died before 1821, a Madison guardian appointment names the boy *and* the deceased parent.

`record/priorities.json`, standing[0], slot 128, sixty minutes of every run, lists four routes and all four are Jessamine. Re-aim it: Madison Co. KY 1800–1822 (order books, guardianships, loose probate, the 1797 consent line) for the father; Jessamine retained for the collateral shelf and for the post-1857 land-sale enumeration only.

Two cautions. "Elsewhere" is live: Madison 1822 is his residence at marriage, not his birth county, and `record/log.md` line 1067 has already moved the adjacent hunt to Garrard, Lincoln, Estill, Clark and Fayette. And this call does **not** rest on the age-arithmetic retirement of the Nathan Hunter candidacy — that claim was refuted and I am not leaning on it. It rests on the bond's "both of Madison Cty," the 1850 "Ky" birthplace, the 1830 Jessamine absence, and four STRONG Jessamine negatives.

## 3. THE LANE A WORK LIST — orchestrator only, by hand, at human pace

I did not open, fetch or script familysearch.org or ancestry.com. Naming the routes is my deliverable.

**A1 — Madison County, Kentucky county court index 1787–1852 (FamilySearch DGS 7857240 / film 1534019), letter H; then the Madison Order Books c. 1805–1821.** Looking for a guardian appointment, guardian bond or orphan's order for a minor Thomas Hunter. *Determinate:* an order reading "guardian for Thomas Hunter, orphan of ___" or "son of ___ deceased" fills slot 128 outright. This is the only record class that names the relationship for **that** person, in the right county, in the right window. Most discriminating item on the list.

**A2 — FamilySearch full-text search over Madison County, Kentucky order books and loose probate, 1813–1835** (the same corpus that produced `media/380`, ark 3:1:33SQ-GPST-9PSY): "Thomas Hunter" restricted to Madison Co. KY; then Hunter + guardian; then Hunter + orphan. *Determinate on the same condition.* Record which volumes the corpus actually covers — a full-text miss over an uncovered volume is not a negative.

**A3 — FamilySearch film 851647 item 7, Madison County bonds and consents** (named at `record/log.md` line 1147): the consent/surety line of the 26 Dec 1797 Madison bond that Thomas's card carries as its own №1 candidate couple (`record/persons.json` I4670F9FD45, graded UNVERIFIED — **I propose no one as a parent**). *Determinate for that couple's kin only;* it can bear on 128 only if a separate registered document ties Thomas to that household. Grade LEAD until it does.

**A4 — "Kentucky, County Marriages, 1797-1954," Madison County, 23 July 1826 bond and consent, Richmond Hunter × Rhoda Rentfroe** (Ramsey index row independently verified by Lane B: *Rentfroe, Rhoda | Hunter, Richmond | 160 | Jul 23 1826*). `media/156` gives Richmond P. as 44 in 1850, so 20 at that marriage — under 21, and a written consent naming his father or guardian was required. *Determinate for HIS father.* `record/persons.json` expressly fences the two men: *"a separate man never yet linked to Thomas by any record."* It must never fill 128 alone.

**A5 — Re-capture the 1822 bond and its wrapper at native resolution** from "Kentucky, County Marriages, 1786-1965," Madison. Marriage Bonds 1822–1824, images 247–248. I measured `deploy/main/media/113_Thos_Hunter_Mary_Renfro_marriage.jpeg`: **533 × 471 px, 125,759 bytes**, with `transcription: null` and `verified_against_image: null`, and `record/log.md` line 1087 records that the image *"resisted capture into the record's media store"* (cross-origin-sealed tiles). *Not determinate for 128* — the only Hunter bound is Thomas, and the wrapper is an **age certificate** proven by Peter Rentfroe [Jr.?], i.e. about the bride. It clears the oldest registration debt on the chart: I enumerated all 331 events and there is **no marriage event for ahn 64 or 65**.

**A6 — Jessamine County original Will Book A p. 304 (Henry Hunter, 15 Oct 1810, probated Jan 1811), with appraisement A 347 and sale bill A 345.** There is no A–C film on this disk — `scratch/jess_pr_*` covers F-G, H-I and J-K only. N047's `what_this_bounds` says it in the record's own words: this is one of *"the two Jessamine Hunter units that remain unopened … whose contents are known only from a typewritten published abstract."* *Determinate:* the only Jessamine estate whose death date falls while a boy born ~1800 was a minor.

**A7 — Jessamine Guardians' Settlements, Will Book H p. 413 ("Hunter, Mary E.") and H p. 422 ("Hunter, Henry's Children")** — N047's other named unopened unit. Relationship statements, but Book H dates them c. 1849–1865, i.e. the wrong generation for 128.

**A8 — RT0026 / RT0030: Jessamine court order books 1851–1878**, for the order and report of sale of the home place (undivided as of April 1857 per `media/380`). N044's second reopen condition. *Determinate:* a partition or commissioner's sale must enumerate "all my Children or their heirs" by name, and the 1848 will's advancement clause is exactly why the five-name $33 distribution of 1851 cannot exclude anyone.

**A9 — the finding aid the project does not know exists.** The 1940 WPA inventory (exploreuk.uky.edu/catalog/xt74xg9f598g, printed pp. 164–166) states that the General Index to Wills (entry 233) indexes **only** the Will Book series. The loose **"ESTATES, 1799--, 120 f.b."** (entry 242), *"showing: date, names of estate, fiduciary, and HEIRS,"* has its own separate **"INDEX TO ESTATES, 1799--, 1 vol., 400 pp."** (entry 243), and all pre-1860 guardian appointments sit in **ORDER BOOK COUNTY COURT** (entry 229, 25 vols. A–X). Pull the letter-H page of entry 243. *Determinate:* an intestate Thomas Hunter who died in the 1870s leaves no Will Book line and no General-Index line — but he leaves an Estates packet and an Index-to-Estates line.

**A10 — refill the missing tile of `scratch/jess_pr_HI_img467.jpg`** from the same film that produced it (the holder named in RT0019). Housekeeping, but until it is done that frame can support no negative.

## 4. THE ROUND-ROBIN ORDER FOR THE REST OF THE SESSION

`record/priorities.json` gives five lines plus the standing dig. One top open slot each, in this order.

**Standing dig, slot 128 — first sixty minutes: A1, Madison order books.** Not Jessamine. Before that hour starts, spend twenty minutes on the index certification in §1 so the hour is aimed correctly.

**Line ahn 3 (Sally Kay Knotts) — slot 96: Joseph Knotts's own Indiana death certificate (RT0024, written 2026-09-10).** Lane B measured that no free index reaches it: the Research Indiana Indexes hold no death, probate or marriage series at all across 1,557,781 records. Slots 98/99 are **not** the bottleneck — RT0033's certificate is captured and registered, and `NEXT_SESSION.md` 22.23(4) records, by measurement, that it cannot supply a control-grade single word; that is a control problem, not a search. Also widen `NEXT_SESSION.md` US-lane route 1: add Pipe Creek / Duck Creek Twp., Madison Co. IN to the 1850 Delaware-couple sweep.

**Line ahn 22 (Harry Stephens) — slots 90/91: the free West Virginia route, zero login, zero credit.** Lane B verified a retrievable free image (`http://images.wvculture.org/863796/00444.jpg`, HTTP 200, 4476 × 4262, 1,093,191 bytes) for the 7 Apr 1855 Ohio Co., WV age affidavit, index id 12407157, plus **eighteen** free Stephens birth-register images for Ohio Co. 1853–1868 whose register pages carry parent columns. Cheapest genuinely new evidence on the chart today; it bears on the record's open JONES-vs-JOHNSON question and on C059/C060. The affidavit itself names no parents — the birth registers may.

**Line ahn 23 (Rebecca Birkinbine) — slots 184/185: David Birkinbine's own death record, and his 1870 household.** `record/events.json` E0080's note withdrew the Richland Twp. 1870 page as a Rebecca lead and the household was never recaptured as his own; he has no 1870 enumeration on the record at all. Lancaster County, Pennsylvania is the wrong state — see §5.

**Line ahn 21 (Martha Moore) — slots 84/85: blocked upstream; pull New Albany 1850/1860/1870 for James W. Moore.** `record/persons.json` ahn 42 carries `life_string "1813 – 1875"` with `page.src "Member trees only"`; his only two events, E0253 and E0324, are attributes taken from children's certificates; N043 found no such man in the Fairview register 1866–1880. Lane B closed the two obvious free routes with working controls (all 2,583 Floyd Co. citizenship entries hold no James W. Moore; the PEI PARO baptism database returns zero James Moore in any year). A birthplace has to be fixed before 84/85 is even a searchable question.

## 5. WHAT IS STALE OR WRONG IN THE PROJECT'S OWN NOTES

`record/priorities.json` standing[0]: all four routes Jessamine; three worked to their kill conditions. Re-aim to Madison per §2.

`record/veins.json` is literally `{"veins": []}` (462 bytes, mtime Sep 6 00:22) while its own `_comment` describes the frame-level read/not_read tracking that is missing. And the figure in circulation — "48 orphan frames, 164.2 MB" — is stale by exactly one frame: `scratch/jess_pr_HI_img466.jpg` is now `media/383`. The true census is **13 read / 47 not_read**. If a vein is built, do not make "the 60 frames on disk" its unit universe — that is a range of convenience the coverage law forbids, and no record file states any film's total image count.

`record/sources.json` `media/346`–`350`: five pages, `transcription: null`, "no blind engine read yet," and media/349's own caption warning that the bracketed book letters are dittos "to be confirmed on the page." One of them is now demonstrably wrong — "Hunter, Athy … Settlements [I] 236" points at a leaf holding a Brown sale bill and a Hiter settlement, and the cell's column resolves to J. Mark that cite unresolved and stop treating bracketed letters as citations.

`media/350`'s caption — "NO 'Hunter, Thomas' on any of the five H pages" — is true and is being over-read. Per the WPA inventory (entry 233) that index covers **only the Will Book series**: not the loose Estates (entry 242, indexed separately at 243), not the loose Wills (entry 230, "No index"), not the Order Books (entry 229). Narrow the claim to "no entry in the General Index to Wills." A negative written on the wider claim would be false.

Richmond Hunter's card in `record/persons.json` asserts *"1880 return: he reported his FATHER born in Kentucky and his MOTHER BORN IN VIRGINIA. That single line is the test that sorts the two Richmonds."* I checked: there is **no 1880 Hunter census image anywhere in `record/sources.json`** — the only four 1880 captures are media/227, 296, 299 and 381 — and no event cites one. The chart's discriminator between the two Richmonds rests on uncaptured narration. Capture it or downgrade the sentence; and note an 1880 return gives birthplaces only, so it can never fill 128/129.

The 1822 bond: `media/113` is cited by zero events, and card prose attributes to it a consent "signed with Peter Jr and John Rentfroe." `record/log.md` line 1087 — the record's own read of the film — says flatly *"the filmed packet holds the bond and its wrapper-certificate ONLY. No signed consent letter bearing 'Peter Rentfroe Jr and John ?' appears in these frames, and no 'John' is legible anywhere in the packet."* **This also corrects a premise in my tasking: the surety is on the bond; the consent is not, and the wrapper is an age certificate.** Fix the card or mark the consent abstract-derived.

`tools/daily_check.py` (lines ~95–104) counts any directory holding a `pending.json` older than four hours as a transcript owed, never reconciles against `record/readings.json`, and never reads the `DISCARDED.txt` / `SUPERSEDED.txt` markers that six of the ten directories carry. That is a metric that cannot be right being reported as if it were. Fix both.

Already fixed, so any note to the contrary is stale: `record/queue_ledger.json` (generated 2026-09-17T11:30:55) now lists N044[STRONG] through N047[STRONG] on slot 128.

`record/work_ledger.json` is `"generated": "2026-09-12T14:22:38"` — the dashboard's "397 prepped" is a five-day-old snapshot and it is 100 % German lane (351 transkribus_read, 45 crop, 1 german_prep; zero Hunter/Jessamine/Madison/Renfro hits). Do not mine it for slot 128. `tools/build_work_ledger.py` scans only `scratch/tk_results`, `scratch/mcp_crops/manifest.jsonl`, `snap/main/media` and `scratch/prep_de`, so `scratch/jess_pr_*.jpg` and the 45 `scratch/madison_*` frames are structurally invisible to it.

`NEXT_SESSION.md` line 259 (US-lane route 5, "Lancaster Co. PA Birkenbine records 1818-1843") contradicts the record's own settled C052 — Ohio, on two of his own enumerations (E0261, E0279). Re-aim or delete.

Two housekeeping facts worth one line each so future sessions stop tripping: there is **no top-level `media/` directory** in this tree (every "media/NNN" is a `sources.json` id; the bytes are under `deploy/main/media/`, `deploy/share/media/`, `snap/main/media/`), and `record/negatives.json` keys on `negative_id`, not `id`, so audit tooling keyed on `id` returns nothing for all 46. Run-id prefixes are also reused — three distinct runs share "r0486"; only the full timestamped id is unique.

## 6. WHAT CANNOT BE DONE TODAY, WITH THE BLOCKER NAMED

**Filling 128 or 129 from this disk.** Blocker: no captured registered document here names a parent for Thomas Hunter, and the three candidates that looked as if they might were refuted (§1).

**Anything through Ancestry collection 9066 or FamilySearch, by me.** Blocker: my hard rules. Named and stopped: A1–A10.

**Registering any reading while a second writer is live in this tree.** Blocker: CLAUDE.md never-list rule 5. The evidence is current: `record/sources.json` mtime 12:03, `record/RESUME.md` 12:11, `record/completion.json` 12:12, `record/deploy_manifest.json` 12:19, `record/.tool_hashes.json` 12:20 today, and `scratch/browser_shots/s18_anc_probe.png` at 11:40. Run `python tools\night_owner.py` and require QUIET, and `python tools\status_dashboard.py` must show anthropic-direct before any reader vote counts (never-list rule 1).

**Reading `media/130` or `media/131` with the two-reader path.** Blocker: there is no ink. Both are scans of the same typewritten abstract page (printed page number 14), the reading is complete in the captions, and as a compiled abstract neither can fill or close a slot. That finding survived the skeptics three to nothing.

**Any absence claim from `scratch/jess_pr_HI_img467.jpg`.** Blocker: the missing tile I measured (512 × 512 uniform black at x 1024–1535, y 0–511).

**Declaring the Jessamine will-book films exhausted.** Blocker: no record file states any film's total image count, so the denominator can only be read off the holder's browse UI — Lane A.

**The 1820 Madison age brackets.** Blocker: the captures cannot support it. `media/153` (leaf 78) is a 2100 × 715 strip with the printed headings and the totals row cropped away — four methods already failed, recorded in `record/persons.json`; on `media/152` (leaf 64) the tally line abuts and is overwritten by the totals row. These need a better scan, not a better method.

**Any 1830 screen.** Blocker: the record holds zero 1830 captures — no source in `record/sources.json` mentions 1830 — and NARA's free series is "Copies of the 1840–1870 Population Schedules" only. The load-bearing "Thomas does not appear in Jessamine in 1830" is an index statement with no captured page behind it.

**Burns, *Record of marriages of Madison County, Kentucky, 1785-1851*** (HathiTrust htids `uiug.30112047654394` and `nyp.33433082582457`, both rightsCode pdus / Full view). Blocker: babel.hathitrust.org and catalog.hathitrust.org return HTTP 403 to curl and to WebFetch. Public domain, free, **needs only a human browser, not a login** — and it is the probable origin of the "Peter Rentfroe Jr and John ?" signers the film does not contain, so it would settle that correction.

**Google Books and archive.org cross-corpus full-text.** Blocker: Books API 429, daily quota exhausted for this IP by a sibling agent; `ia-fts.archive.org` does not resolve. The workaround was a locally downloaded 256-volume corpus, so that coverage is title-driven, not full-text.

**usgwarchives.net (Jessamine and Madison KY file sets).** Blocker: host unreachable from this machine on both ports. Unchecked, **not** empty.