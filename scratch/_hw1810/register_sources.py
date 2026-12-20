"""Register the three register pages of the 1810 Henry Hunter will in sources.json.

Writes ONLY to record/sources.json at the workspace root. Writing to a deploy
tree is the documented 2 Sep failure: every publish silently reverts it.
Atomic tmp+replace, matching tools/atomic_json.py practice.
"""
import json
import os
import tempfile

SRC = "record/sources.json"

CAP = "2026-09-20T17:18:00"
CAP2 = "2026-09-20T17:20:00"

REPO = ("Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' "
        "(collection 9066), browse Jessamine > Probate Records, Vol A-C, 1799-1826, "
        "media 004818849; original microfilm by the Genealogical Society of Utah "
        "from the county clerk's volumes. Viewer "
        "https://www.ancestry.com/imageviewer/collections/9066/images/004818849_00167")

COMMON_TAIL = (
    " THE WILL RUNS ACROSS THREE PAGES - 304 (opening), 305 (bequests) and 306 "
    "(the children by the first wife, the executor, the signature and the probate) - "
    "and the text is continuous across all three: page 304 ends 'by the almighty', "
    "page 305 opens 'power of God'; page 305 ends 'my two sons nathan and', page 306 "
    "opens 'Henry as much schooling'. "
    "WHY THIS CAPTURE EXISTS: the project already held images 130 and 131, which the "
    "record described as the will. They are NOT the will - they are one page of a "
    "compiled 20th-century TYPESCRIPT ABSTRACT volume (Internet Archive item "
    "jessaminecountyk17991826slsn, printed page 14), which summarises the will in five "
    "typed lines. This is the clerk's register copy itself, read for the first time by "
    "this project on 20 Sep 2026."
)

ENTRIES = [
    {
        "id": "media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg",
        "image": "media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg",
        "thumb": "mediacat/390_t.jpg",
        "on_server": True,
        "route_id": "RT0042",
        "captured": CAP,
        "caption": (
            "CAPTURED 20 Sep 2026 17:18 ET at native resolution (research browser, tile "
            "capture) from Ancestry 9066, Jessamine Probate Records Vol A-C, media "
            "004818849, frame 167 = pages 304-305, under route RT0042 (written 20 Sep "
            "16:49 ET, BEFORE the capture - check P). JESSAMINE COUNTY, KENTUCKY, WILL "
            "BOOK A, page 304. The LOWER HALF of this page carries the OPENING of the "
            "LAST WILL AND TESTAMENT OF HENRY HUNTER: 'In the name of God aman I Henry "
            "Hunter of Jessamine county and state of Kentucky - being weak in boddy but "
            "of perfect mind and memory'. NO LEGATEE IS NAMED ON THIS PAGE - it is the "
            "religious preamble only, and it ends mid-sentence at 'by the almighty'. "
            "THE UPPER HALF OF THE PAGE IS A DIFFERENT TESTATOR and is not part of this "
            "will: the close of the will of MARTIN DICKINSON (by his mark), dated 21 "
            "July 1810, witnesses Wm McDowell and Jno Thomas, proven August court 1811, "
            "Test Leslie Combs DC. That Dickinson material is registered here only "
            "because it shares the leaf; it is not claimed as read. Page 304 is the page "
            "the county's own General Index to Wills cites for this testator ('Hunter, "
            "Henry - Wills A 304', image 346, certified read). Every quoted region of the "
            "Hunter will on this page was read BLIND by cowork-opus AND cowork-fable "
            "with a same-hand single-word control; controls passed (engine ledger). "
            "RESEARCH CONTEXT on ahn 64 (Thomas Hunter): NO THOMAS HUNTER is named "
            "anywhere in this will." + COMMON_TAIL
        ),
        "repository": REPO,
        "citation": (
            "Jessamine County, Kentucky, Will Book A, p. 304, opening of the last will "
            "and testament of Henry Hunter, written 15 October 1810, proven January Court "
            "1811, continued on pp. 305-306; Ancestry collection 9066, Jessamine County "
            "Probate Records Vol A-C 1799-1826, image 167 (frame 167 = pp. 304-305); "
            "captured 20 Sep 2026 after the route line RT0042 was written."
        ),
        "transcription": (
            "[304, lower half] In the name of God aman I Henry Hunter of / Jessamine "
            "county and state of Kentucky - being / weak in boddy but of perfect mind and "
            "memory - / thanks be given to God - there fore knowing that / that it is "
            "appointed for all men once to Die - / Do make and ordain this my last will "
            "and / Testament. that is to say first of all I Give and / Recommend my soul "
            "unto the hands of God / that Gave it. and as to my Bodey I recommend / it to "
            "a Decent christian Buriel at the Discretion / of my Executers, hopeing that I "
            "shall Receive / the same at the Resurection by the almighty "
            "[page ends mid-sentence; continues on page 305]"
        ),
        "people": [{"id": "P0056", "basis": "context"}],
    },
    {
        "id": "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg",
        "image": "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg",
        "thumb": "mediacat/391_t.jpg",
        "on_server": True,
        "route_id": "RT0042",
        "captured": CAP,
        "caption": (
            "CAPTURED 20 Sep 2026 17:18 ET at native resolution from Ancestry 9066, "
            "Jessamine Probate Records Vol A-C, media 004818849, frame 167 = pages "
            "304-305, under route RT0042 (check P). JESSAMINE COUNTY, KENTUCKY, WILL BOOK "
            "A, page 305: the BEQUESTS of Henry Hunter's 1810 will. Debts first; then to "
            "his wife SARAH HUNTER one bay horse five years old next spring, his stock of "
            "cattle sheep and hogs and their increase, all his farming tools and all his "
            "household and kitchen furniture, DURING HER NATURAL LIFE OR WIDDOWHOOD; then "
            "to his two sons by his present wife, NATHAN HUNTER one sorrel colt with a "
            "small star and HENRY HUNTER one sorrel mare colt with a blazed face, each to "
            "him and his heirs for ever; the rest of the horse beasts to be sold and the "
            "money loaned at interest until the two sons come of age, then collected and "
            "equally divided between them; if they are not of age, the widow's dowry with "
            "its increase to be sold and divided between them at their majority. "
            "THE ONLY CHILDREN NAMED ON THIS PAGE ARE NATHAN AND HENRY. A clerk's "
            "catchword '(turn over)' appears mid-page, copied from the original loose "
            "will. A LIMIT OF THE SOURCE, STATED RATHER THAN HIDDEN: this is a right-hand "
            "leaf and several lines run to the extreme fore-edge, where the final letter "
            "or two of the line is cut by the edge of the leaf itself (for example 'sold "
            "by m[y]', 'natha[n]', 'sha[ll]'). Those truncations are in the original "
            "binding, not in the capture, and each is a word whose full form is fixed by "
            "the sentence and by its own repetition elsewhere on the page. Read BLIND by "
            "cowork-opus AND cowork-fable with a same-hand single-word control; controls "
            "passed. RESEARCH CONTEXT on ahn 64 (Thomas Hunter): NO THOMAS HUNTER is "
            "named on this page." + COMMON_TAIL
        ),
        "repository": REPO,
        "citation": (
            "Jessamine County, Kentucky, Will Book A, p. 305, bequests in the last will "
            "and testament of Henry Hunter, written 15 October 1810, proven January Court "
            "1811; Ancestry collection 9066, Jessamine County Probate Records Vol A-C "
            "1799-1826, image 167 (frame 167 = pp. 304-305); captured 20 Sep 2026."
        ),
        "transcription": (
            "[305] power of God, and as to such worldly Estate where with it has / pleased "
            "God to bless me with in this life. I devise and Dispose / of in following "
            "manner and form - in the first place / it is my will and I Do Desire that all "
            "my Just Debts which / are but few and small. shall be paid and satisfied / "
            "Item I Give and bequeath unto my well be loved wife / Sarah Hunter one bay "
            "horse five years old Next spring / also my stock of cattle sheep and hogs and "
            "there / Increase and all my forming [farming] tolls [tools]. and also all my "
            "/ househould and kitchen furniture. During her / natural life or widdowhood - "
            "Item I Give unto / my two sons. by my present [word struck through] wife "
            "Sarah / Hunter two colts ( to wit to my son nathan Hunte[r] / I Give one "
            "sorrel colt with a small star to him / and his Heirs for Ever - I also Give "
            "unto my son Henry / Hunter one sorrel mare colt a blazed fase to him / and "
            "his Heirs for Ever - Item it is my will and Desire / that the rest of my hors "
            "beasts shall be sold by m[y] / Executors and the mony ariseing from the sale "
            "/ of them shall be Loaned at Interest. (turn over) / untill my two sons nathan "
            "Hunter Henry Hunte[r] / shall come of age and when they become of age; / it is "
            "my will & desire that the mony so Loand out / and the Interest shall be "
            "collected and Equally / divided between my two sons nathan Hunter / & Henry "
            "Hunter - if they should have become / of age at the time - if not the Dowry "
            "bequethed / my wife with the Increase shall be sold and / the mony ariseing "
            "from the sale there of sha[ll] / be Equally Divided between my two sons "
            "natha[n] / and Henry when they shall become of age - / Item it is also my "
            "will and desire that my / wife shall give my two sons nathan and "
            "[continues on page 306]. Letters in [] at a line end are cut by the fore-edge "
            "of the leaf."
        ),
        "people": [{"id": "P0056", "basis": "context"}],
    },
    {
        "id": ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
               "_p306_heirs_signature_probate.jpg"),
        "image": ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
                  "_p306_heirs_signature_probate.jpg"),
        "thumb": "mediacat/392_t.jpg",
        "on_server": True,
        "route_id": "RT0042",
        "captured": CAP2,
        "caption": (
            "CAPTURED 20 Sep 2026 17:20 ET at native resolution from Ancestry 9066, "
            "Jessamine Probate Records Vol A-C, media 004818849, frame 168 = pages 306 and "
            "the facing leaf, under route RT0042 (check P). JESSAMINE COUNTY, KENTUCKY, "
            "WILL BOOK A, page 306: THE DECISIVE PAGE OF THE 1810 WILL OF HENRY HUNTER. "
            "It closes the schooling provision, then states in the testator's own "
            "enumeration: 'it is my will and Desire. that neither of my three children by "
            "my first wife (to wit) William Hunter Charles Hunter and peggey Bartlet - "
            "shall not have any part of my present small Estate - my Reason for it is that "
            "I have Give Each of them more than my preasent small Estate amount to which I "
            "have willed to my two sons by my present wife Nathan and Henry'. THE COUNT IS "
            "WRITTEN OUT IN WORDS - 'three children' - AND IS FOLLOWED BY '(to wit)' AND "
            "EXACTLY THREE NAMES, so the enumeration checks itself and cannot turn on a "
            "misread digit. FIVE CHILDREN IN ALL ARE NAMED BY THIS WILL AND NO OTHERS: "
            "William, Charles and Peggy (Bartlet) by the first wife; Nathan and Henry by "
            "the present wife Sarah. The executor is 'my well beloved and trusty FRIEND "
            "Samuel Hunter' - named a friend, not a son, brother or kinsman, which bears "
            "directly on the separate Samuel Hunter estate papers (images 364 to 367). "
            "Dated 'this fifteenth Day of october in the year of our lord one thousand "
            "Eight hundred and ten'. THE TESTATOR SIGNED BY MARK ('Henry [his mark] "
            "Hunter'), so he could not write. Witnesses present: Jacob Hunter, Phillip "
            "Roberts, and Clem Hutcheson (also by mark). Probate below: 'Jessamine county "
            "sct January court 1811 - The within last will and testament of Henry Hunter "
            "deceased was this day produced in court proven by two of the subscribeing "
            "witnesses thereto and ordered to be recorded - Test Samuel H. Woodson'. NO "
            "CODICIL is mentioned in the probate clause. Read BLIND by cowork-opus AND "
            "cowork-fable with a same-hand single-word control; both controls passed and "
            "the two families returned word-for-word identical transcriptions of the "
            "children clause. RESEARCH CONTEXT on ahn 64 (Thomas Hunter): NO THOMAS "
            "HUNTER is named in this will, and this page is where a son of that name "
            "would have had to appear." + COMMON_TAIL
        ),
        "repository": (
            "Ancestry.com, 'Kentucky, U.S., Wills and Probate Records, 1774-1989' "
            "(collection 9066), browse Jessamine > Probate Records, Vol A-C, 1799-1826, "
            "media 004818849, frame 168; original microfilm by the Genealogical Society of "
            "Utah from the county clerk's volumes. Viewer "
            "https://www.ancestry.com/imageviewer/collections/9066/images/004818849_00168"
        ),
        "citation": (
            "Jessamine County, Kentucky, Will Book A, p. 306, conclusion, attestation and "
            "probate of the last will and testament of Henry Hunter, written 15 October "
            "1810, proven January Court 1811; Ancestry collection 9066, Jessamine County "
            "Probate Records Vol A-C 1799-1826, image 168 (frame 168 = p. 306 and facing "
            "leaf); captured 20 Sep 2026 after the route line RT0042 was written."
        ),
        "transcription": (
            "[306] Henry as much schooling as in her power to / be paid for out of the "
            "Dowry which I have / bequethed my wife - Item it is my will and / Desire. that "
            "neither of my three children by my / first wife (to wit) William Hunter "
            "Charles / Hunter and peggey Bartlet - shall not have / any part of my present "
            "small Estate - my / Reason for it is that I have Give Each of / them more than "
            "my preasent small Estate / amount to which I have willed to my two / sons by "
            "my present wife Nathan and Henry - / and lastly I be constitute and appoint my "
            "/ well beloved and trusty friend Samuel Hun- / ter. my sole Executor of this "
            "my last will and / Testament. in wittness whereof I have here / unt set my "
            "hand and seal this fifteenth Day / of october in the year of our lord one "
            "thousand / Eight hundred and ten. - // wittnesses present // Jacob Hunter // "
            "Phillip Roberts // Clem [his mark] Hutcheson // Henry [his mark] Hunter // "
            "Jessamine county sct January court 1811 / The within last will and testament "
            "of / Henry Hunter deceased was this day / produced in court proven by two of "
            "/ the subscribeing witnesses thereto and / ordered to be recorded - / Test "
            "Samuel H. Woodson"
        ),
        "people": [{"id": "P0056", "basis": "context"}],
    },
]

rows = json.load(open(SRC, encoding="utf-8"))
have = {r.get("id") for r in rows}
added = 0
for e in ENTRIES:
    if e["id"] in have:
        print("already registered, skipped:", e["id"][:60])
        continue
    rows.append(e)
    added += 1
    print("registered:", e["id"][:70])

fd, tmp = tempfile.mkstemp(dir="record", prefix=".sources.", suffix=".tmp")
with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
    json.dump(rows, f, indent=1, ensure_ascii=False)
    f.flush()
    os.fsync(f.fileno())
os.replace(tmp, SRC)
print(f"\nsources.json now holds {len(rows)} entries (+{added})")
