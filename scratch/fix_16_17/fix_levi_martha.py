#!/usr/bin/env python3
"""fix_levi_martha.py - the corrections queued by the 5 Sep 2026 audit of ahn 16 (Levi L. Hunter)
and ahn 17 (Martha Ellen Walker), applied 6 Sep 2026. Source: scratch/integration/
AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md section 7, amended by the four controlled blind
reads of media/157 on 6 Sep (engine runs m157-age-days / m157-death-day, two strong readers).

Every change is a string replacement that ASSERTS the old text is present, so a drifted record
stops the script instead of being silently half-edited. Writes record/persons.json, events.json,
conflicts.json, sources.json, readings.json. Run once, through the runner, then publish.
"""
import json, os, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REC = os.path.join(ROOT, "record")
TODAY = "2026-09-06"


def load(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def save(n, obj):
    p = os.path.join(REC, n)
    json.dump(obj, open(p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(p, "a", encoding="utf-8", newline="\n").write("\n")


def one(lst, key, val):
    hits = [x for x in lst if x.get(key) == val]
    assert len(hits) == 1, f"{key}={val}: {len(hits)} hits"
    return hits[0]


def rep(obj, field, old, new):
    s = obj.get(field) or ""
    assert old in s, f"{field}: expected text not found: {old[:60]!r}"
    obj[field] = s.replace(old, new, 1)


persons = load("persons.json"); events = load("events.json"); conflicts = load("conflicts.json")
sources = load("sources.json"); readings = load("readings.json")
changes = []

# ------------------------------------------------------------------ MARTHA (ahn 17)
m = [p for p in persons if p.get("ahn") == [17]]; assert len(m) == 1; m = m[0]
pg = m["page"]
assert pg["sum"].startswith("<b>Martha Ellen Walker (1860–1920s)</b>")
pg["sum"] = ("<b>Martha Ellen Walker (1860–1917)</b> was born 16 August 1860 in Jessamine County, Kentucky, "
             "married Levi L. Hunter there about 1881, bore ten children (nine living in 1910), and was found dead in her bed "
             "at the family farm northwest of Boxleytown, Tipton County, Indiana, in October 1917, aged fifty-seven. "
             "Her own death certificate names her parents, <b>William W. Walker</b> and <b>Mary Murphy</b>; her obituary in the "
             "Noblesville Ledger (19 Oct 1917) names them again as William and Polly. She lies with Levi under one stone at Salem. "
             "<b>Proven:</b> her birth, her parents, her marriage and children, her death and burial. <b>Still open:</b> the exact day "
             "of death (C048: the certificate's day box against its own age arithmetic and the obituary), her birth county (C026), "
             "and whether the Walker monument (1829–1929 / 1832–1908) is her parents' stone (C030).")
changes.append("ahn 17 page.sum rewritten from the events (W1)")
assert pg["src"] == "Death cert 1917 roll 18 rec 4163284 · 1900 census · 1922+1940 certs"
pg["src"] = ("Indiana death certificate 1917, Reg. No. 81, Tipton Co. (image 157) · Noblesville Ledger obituary 19 Oct 1917 (image 269) · "
             "1900 and 1910 censuses (images 159, 161) · Salem joint stone (image 165) · her children's certificates 1900, 1918, 1955 (images 168, 169, 160)")
changes.append("ahn 17 page.src replaced (W2)")

# notes
n = m["notes"]
i = [k for k, t in enumerate(n) if t.startswith("THE SAME DOCTOR SIGNED FOR THEM BOTH")]; assert len(i) == 1; i = i[0]
n[i] = ("THE SAME DOCTOR SIGNED FOR THEM BOTH: Dr. L. H. Ross of Atlanta, Ind., who by his own certification attended Martha from "
        "20 March 191[6] to 1 February 1917 and last saw her alive on 20 August 1917 (she was found dead about two months later), "
        "attended her daughter Ada's influenza fourteen months after Martha's death and signed that certificate too (Ada's cert, image "
        "filed here). Ada was buried at Salem beside her. [6 Sep 2026: an earlier version of this note said 'March to October 1917' and "
        "'to the end'; the certificate says otherwise - corrected against image 157.]")
changes.append("ahn 17 note 'THE SAME DOCTOR' corrected (W6)")
i = [k for k, t in enumerate(n) if t.startswith("SHE LIES AT SALEM, WITH HIM")]; assert len(i) == 1; i = i[0]
rep_old = "Her certificate's \"East Kokomo\" is preserved as written and reconciled as locality shorthand; the stone at Salem, Howard Twp., is decisive for where she rests."
assert rep_old in n[i]
n[i] = n[i].replace(rep_old, "Her certificate's burial line reads \"Salem 3 M. East of Kokomo\" - Salem, three miles east of Kokomo - which is this cemetery; an earlier reading of that line as a place called \"East Kokomo\" was a misreading, corrected 6 Sep 2026 against image 157.")
changes.append("ahn 17 note 'SHE LIES AT SALEM' - East Kokomo misreading corrected (W5)")
i = [k for k, t in enumerate(n) if t.startswith("3 SEP 2026 — HER OBITUARY")]; assert len(i) == 1; i = i[0]
n[i] = n[i] + (" || SUPERSEDED 6 SEP 2026: all ten children are named across the held records (see Levi's card, 4 Sep note); "
               "'the record carries three' was true only of this card's own docs list. The obituary capture is a viewer screenshot with the left "
               "margin cut off, no headline and no children's paragraph - the headline text and the children's names come from the page as "
               "seen on screen on 3 Sep, not from the saved image; a full recapture is owed (route R-C in the audit).")
changes.append("ahn 17 note '3 SEP HER OBITUARY' superseded (W13, W12)")
n.append("HER DEATH DAY, READ BLIND, 6 SEP 2026: two strong readers were given only magnified crops of her certificate with three control "
         "figures each. The AGE line's DAYS box: one reader (Fable, controls passed) reads '2'; the other (Opus) failed a control and casts no vote. "
         "So the certificate's age is read as 57 years 2 months 2 days, which from 16 Aug 1860 computes to 18 October 1917 - the obituary's "
         "'Thursday morning' (the paper is dated Friday 19 Oct). The DATE OF DEATH line's DAY box: one reader (Fable) reads a single figure '6' "
         "with a faint unreadable mark to its left; the other (Opus, controls passed) calls it unresolvable. A '[1]6' would mean 16 October - "
         "the earlier reading behind C048. The certificate therefore disagrees with itself at this resolution, and the chart keeps the month "
         "(October 1917) until a native-resolution capture is read the same way. Engine runs m157-age-days and m157-death-day.")
changes.append("ahn 17 note: the 6 Sep blind reads recorded")

# docs: drop the 1796 bond (W14), put the obituary first with an honest caption
docs = pg["docs"]
before = len(docs)
docs[:] = [d for d in docs if not d[0].startswith("media/068_")]
assert len(docs) == before - 1
assert not any(d[0].startswith("media/269_") for d in docs)
docs.insert(0, ["media/269_Hunter_Martha_Ellen_obit_NoblesvilleLedger_19Oct1917.jpg",
                "HER OBITUARY - The Noblesville Ledger, Friday 19 Oct 1917, p. 1: found dead in bed Thursday morning about 4 o'clock at her home "
                "northwest of Boxleytown, an attack of heart trouble after a long dropsical condition; fifty-seven; born Jassamin [Jessamine] county, Ky., "
                "maiden name Walker, father William, mother Polly; married L. L. Hunter in 1881 in Kentucky; to the Boxley neighbourhood about 24 years "
                "before. THIS CAPTURE is a viewer screenshot: the first word of each line, the headline and the children's paragraph are cut off - recapture owed."])
m["source_ids"] = [s for s in m["source_ids"] if not s.startswith("media/068_")]
changes.append("ahn 17 docs: 1796 Murphey bond detached (W14); obituary listed first with an honest caption")

# ------------------------------------------------------------------ LEVI (ahn 16)
l = [p for p in persons if p.get("ahn") == [16]]; assert len(l) == 1; l = l[0]
lpg = l["page"]
rep(lpg, "sum", "His 1948 obituary names <b>ten children</b> and two sisters still living in Kentucky.",
    "His 1948 obituary names his <b>seven surviving children</b> (three sons, four daughters) and two sisters still living in Kentucky; the 1910 census counts ten children borne, nine living.")
changes.append("ahn 16 page.sum: 'ten children' -> seven surviving (W9)")
ln = l["notes"]
i = [k for k, t in enumerate(ln) if t.startswith("4 SEP 2026 — Martha's ten children are now ALL NAMED")]; assert len(i) == 1; i = i[0]
old = "THE ONE UNPLACED NAME IN THE OBIT IS 'WILLARD HUNTER OF MIAMI COUNTY' (E0007) — no Willard appears in the 1900 or 1910 households; he is either a post-1910 child (Martha was 49 in 1910), a previously-unnamed child who left home before 1900, or an obituary's error. The FS indexes (MM16-TMP, MKP9-S2S) now corroborate both households and carry no Willard. Route: the 1920 census (Jefferson Twp., Tipton Co. — FS result seen 4 Sep) and Miami-Co. records."
assert old in ln[i], "4 Sep Willard sentence not found"
ln[i] = ln[i].replace(old, "'WILLARD HUNTER OF MIAMI COUNTY' in the 1948 obituary (E0007) IS the eldest son: CLERY WILLARD HUNTER, whose 1942 draft card (image 163, on this card) places him in Union Twp., Miami County, farming, b. 7 Nov 1882 'Jesman. Co. Ketucky' - the 'Clery W.' of the 1900 household. [6 Sep 2026: an earlier version of this note called Willard an unplaced name; the card's own draft card answers it.]")
changes.append("ahn 16 note: Willard = Clery Willard (W10)")
# kin: merge Willard into Clery Willard; Jessie Mae relabelled
for kin in (l["kin_raw"], lpg["kin"]):
    w = [k for k in kin if k[0] == "Willard Hunter"]; assert len(w) == 1
    w[0][0] = "Clery Willard Hunter"
    w[0][1] = "7 Nov 1882 (draft card) / Nov 1881 (1900 census) – 1952"
    w[0][2] = "the eldest son: 'Clery W.' in the 1900 household, 'Willard Hunter of Miami county' in the 1948 obituary; his 1942 draft card (Union Twp., Miami Co., Macy R.R. 1, wife Margret) is on this card. Birth year 1881/1882: C057."
    j = [k for k in kin if k[0] == "Jessie Mae Hunter"]; assert len(j) == 1
    j[0][2] = "a broken, dateless stone at Kempton (image 174). NO record ties this stone to Levi and Martha: the 1910 census row this card once read as 'Jessie' is read BESSIE by the FamilySearch index, and the ten children are otherwise all named. Not counted among the ten; a controlled re-read of the row on a native-resolution capture is owed."
changes.append("ahn 16 kin: Willard merged with Clery Willard; Jessie Mae relabelled unverified (W10, W11)")

# ------------------------------------------------------------------ EVENTS
e = one(events, "event_id", "E0017")
rep(e, "quote", "AGE 57 years 2 months |", "AGE 57 years 2 months 2 days |")
e["note"] = (e.get("note") or "") + " || 6 SEP 2026: the DAYS figure of the age line was read blind by a strong reader (engine m157-age-days, cowork-fable, controls passed: '2'; the cowork-opus run failed a control and casts no vote). An earlier quote omitted the days figure."
changes.append("E0017 quote: '2 days' restored (W4)")

e = one(events, "event_id", "E0018")
e["note"] = (e.get("note") or "") + (" || 6 SEP 2026, BLIND READS OF THE DAY BOX (engine m157-death-day): cowork-opus (controls passed) - unresolvable, a single "
                                     "thin figure; cowork-fable (controls passed) - a single figure read '6' with a faint unreadable mark to its left. The AGE line reads "
                                     "57y 2m 2d (see E0017), which computes to 18 Oct 1917 and agrees with the obituary's Thursday; the day box, if '[1]6', says 16 Oct. "
                                     "The certificate disagrees with itself at this resolution; the month stands, the day is C048.")
changes.append("E0018 note: blind reads recorded; date stays 1917-10")

e = one(events, "event_id", "E0016")
assert e["quote"].startswith("PLACE OF BURIAL OR REMOVAL: Salem, Kokomo — DATE OF BURIAL 10-20-1917.")
e["quote"] = e["quote"].replace("PLACE OF BURIAL OR REMOVAL: Salem, Kokomo — DATE OF BURIAL 10-20-1917.", "PLACE OF BURIAL OR REMOVAL: Salem 3 M. East of Kokomo — DATE OF BURIAL 10-20-1917.", 1)
rep(e, "basis", "Certificate burial block gives date 10-20-1917 and place Salem, Kokomo.", "Certificate burial block gives date 10-20-1917 and place 'Salem 3 M. East of Kokomo' (Salem, three miles east of Kokomo).")
changes.append("E0016 quote/basis verbatim (W5)")

e = one(events, "event_id", "E0019")
rep(e, "basis", "He attended her from March 1916, and last saw her alive 20 Aug 1917.", "He certifies attending her from 20 March 191[6] to 1 February 1917, and last seeing her alive on 20 August 1917.")
changes.append("E0019 basis: the physician's dates as written (W6)")

e = one(events, "event_id", "E0020")
rep(e, "quote", "MAIDEN NAME OF MOTHER — Mary 'Polly' Murphy, Ky.", "MAIDEN NAME OF MOTHER — Mary Murphy | (birthplace) Ky.")
e["note"] = ((e.get("note") or "") + " || 6 SEP 2026: an earlier quote inserted the chart's nickname 'Polly' into the certificate's words; the certificate writes Mary Murphy. "
             "E0122 records the same fact from the same document and carries the obituary's corroboration (father William, mother Polly); count the two as one.").strip(" |")
changes.append("E0020 quote verbatim; duplicate noted (W7)")
e = one(events, "event_id", "E0122")
e["note"] = "DUPLICATE OF E0020 (same document, same fact; 6 Sep 2026) - kept for the obituary corroboration it carries; never count the two as independent. || " + (e.get("note") or "")
changes.append("E0122 marked duplicate of E0020")
e = one(events, "event_id", "E0126")
e["note"] = "DUPLICATE OF E0005 (same document, same fact; 6 Sep 2026) - kept for its verbatim county spelling; never count the two as independent. || " + (e.get("note") or "")
changes.append("E0126 marked duplicate of E0005")

e = one(events, "event_id", "E0001")
rep(e, "quote", "9. Birthplace — Jessamine Co., Kentucky", "9. Birthplace — Jammomine Co., Kentucky")
e["note"] = ("QUOTE RESTORED 6 SEP 2026: field 9 is TYPED 'Jammomine Co., Kentucky' (re-read at 5x in the 5 Sep audit; E0126 quotes it the same way). "
             "The 3 Sep 'correction' to 'Jessamine' changed a true transcription into what the document should have said - the reader normalized the word. "
             "The fact (Jessamine County) stands on the obituary's independent 'Jessamine county, Ky.'; the quote is what the clerk typed.")
changes.append("E0001 quote restored to the typed 'Jammomine' (W8)")

e = one(events, "event_id", "E0031")
rep(e, "quote", "9 children born, 7 living", "[8 or 9 - figure not legible in this capture] children born, 7 living")
e["note"] = (e.get("note") or "") + " || 6 SEP 2026: the children-born figure is NOT legible in the held capture (2085 px for a full page; 8 or 9). Eight fits the 1910 count (10 borne, 9 living after Eldo 1901 and Inez ~1905) and the eight children named by 1900; nine does not. Native-resolution capture owed (audit route R-B)."
changes.append("E0031 quote: children-born figure marked illegible (section 4)")

e = one(events, "event_id", "E0034")
e["note"] = (e.get("note") or "") + " || 6 SEP 2026 audit: at 5x the mother-of cells read 10 / 9 to one uncontrolled look (as the 22 Aug prose said), and the 'Jessie Dau' row is read BESSIE (12) by the FamilySearch index; both owed a controlled two-reader read on a native-resolution capture before the quote changes."
changes.append("E0034 note: mother-of and Jessie/Bessie owed controlled reads")

e = one(events, "event_id", "E0007")
e["note"] = (e.get("note") or "") + " || 6 SEP 2026: the notice opens 'Levi L. Hunter, 88, prominent farmer in Ervin township for many years, died about 4 o'clock Tuesday afternoon at the home of his nurse, in Kokomo, of a complication of ailments' - his residence, Ervin Township, Howard County, recorded here from the same page (no separate event)."
changes.append("E0007 note: Ervin Township residence recorded (section 5)")

e = one(events, "event_id", "E0032")
e["note"] = (e.get("note") or "") + " || 6 SEP 2026: record/log.md (16 Aug) cites the KYGenWeb TRANSCRIPTION of the Jessamine County marriage register - 'Walker, Martha Ellen, daughter of William Walker', married L. L. Hunter 1 Dec 1880 - a derivative source without an image, so it is not a source here; the register image (FamilySearch, Kentucky County Marriages 1797-1954) is the route that would make this event CONFIRMED. 1880 vs 1881: C058."
changes.append("E0032 note: the transcription and the register route named")

# ------------------------------------------------------------------ CONFLICTS
c = one(conflicts, "conflict_id", "C048")
c["question"] = "Did she die on 16 October 1917 (the certificate's day box, read '[1]6') or on 18 October 1917 (the certificate's own age arithmetic, the obituary's 'Thursday morning', and the cemetery list)?"
c["observation"] = ("Her Indiana death certificate (Reg. No. 81, image 157) carries two statements that do not agree at the resolution held. The DAY box of DATE OF DEATH: "
                    "read blind on 6 Sep 2026 by two strong readers with controls - cowork-fable reads a single figure '6' with a faint unreadable mark to its left; "
                    "cowork-opus, controls passed, calls it unresolvable (a thin single figure; 6, 1 or 4 possible). The AGE line reads 57 years 2 months 2 DAYS "
                    "(cowork-fable, controls passed; E0017), which from her birth on 16 Aug 1860 computes to 18 Oct 1917. Her obituary (image 269), printed Friday 19 Oct, "
                    "says she was found dead 'Thursday morning about 4 o'clock' - Thursday was 18 Oct. The record's notes also cite the Salem reading list and the Kokomo "
                    "Tribune obituary index as 18 Oct (neither re-examined). An earlier version of this conflict stated the certificate 'carries October 16' as if it were a clean read.")
c["positions"] = [
    {"claim": "16 Oct 1917 (Tuesday)", "support": "the DAY box of the certificate if its single figure is '6' preceded by a faint '1' (engine m157-death-day: fable '6' + faint mark; opus unresolvable)", "type": "record"},
    {"claim": "18 Oct 1917 (Thursday)", "support": "the certificate's own age, 57y 2m 2d from 16 Aug 1860 (engine m157-age-days, fable, controls passed); the obituary's 'Thursday morning'; the Salem reading list and Tribune obit index per the record's notes", "type": "record"},
]
c["note"] = "Not resolved - the chart publishes the MONTH (E0018, 1917-10) and neither day. The registrar's date and the family's date may both be true of different things (registration vs finding), or the day box is a '1' with a flourish and the age is exact; nothing held decides it."
c["resolves_if"] = "A native-resolution capture of the certificate (Ancestry tiles) read blind by two strong readers, or the Tipton County registrar's book, or a funeral-home record naming the day."
c["updated"] = TODAY
changes.append("C048 restated with the blind reads (W3)")

c = one(conflicts, "conflict_id", "C027")
c["resolution"] = c["resolution"] + " || 6 SEP 2026 audit: the 1900 'children born' figure is NOT legible in the held capture (8 or 9 - E0031). The count of at least ten rests on the 1910 census (10 borne, 9 living) and the ten named children, not on a 1900 'nine'."
changes.append("C027 resolution qualified (section 4)")

nums = sorted(int(x["conflict_id"][1:]) for x in conflicts if str(x.get("conflict_id", "")).startswith("C") and x["conflict_id"][1:].isdigit())
nxt = nums[-1] + 1
conflicts.append({
    "conflict_id": f"C{nxt:03d}", "status": "OPEN", "severity": "low", "subject_ahn": 16,
    "subject_name": "Clery Willard Hunter, eldest son of Levi and Martha - birth year",
    "question": "Was Clery Willard Hunter born in November 1881 or on 7 November 1882?",
    "positions": [
        {"claim": "Nov 1881", "support": "1900 census (image 159): 'Clery W. Son W M Nov 188[1?] 18' - age 18 in June 1900 requires 1881", "type": "record"},
        {"claim": "7 Nov 1882", "support": "his own 1942 draft registration card (image 163): 'Nov. 7 1882, Jesman. Co. Ketucky', in his own hand", "type": "record"},
    ],
    "evidence": ["media/159_1900_census_Levi_Hunter_household_Center_Howard.jpg", "media/163_1942_Clery_Willard_Hunter_WWII_draft_card.jpg"],
    "note": "Opened by the 6 Sep 2026 audit. Both are his family's statements twenty years apart; neither is a birth record. Bears on the marriage date (C0%02d): a Nov 1881 birth is eleven months after a Dec 1880 wedding." % (nxt + 1),
    "resolves_if": "A Kentucky birth or baptism record, or his 1952 death certificate's stated birth date (already cited on the record for his identity) read against both.",
    "opened": TODAY,
})
conflicts.append({
    "conflict_id": f"C{nxt+1:03d}", "status": "OPEN", "severity": "low", "subject_ahn": 16,
    "subject_name": "Levi L. Hunter x Martha Ellen Walker - year of marriage",
    "question": "Were they married on 1 December 1880 (the transcribed Jessamine County register) or in 1881 (both censuses' duration statements and her obituary)?",
    "positions": [
        {"claim": "1 Dec 1880", "support": "KYGenWeb transcription of the Jessamine County marriage register, cited in record/log.md (16 Aug 2026): 'Walker, Martha Ellen - daughter of William Walker', m. L. L. Hunter 1 Dec 1880 - a derivative source, no image held", "type": "index"},
        {"claim": "1881", "support": "1900 census 'M 19' and 1910 census 'M1 29' (E0032); her obituary: 'united in marriage to L. L. Hunter in 1881'", "type": "record"},
    ],
    "evidence": ["media/159_1900_census_Levi_Hunter_household_Center_Howard.jpg", "media/161_1910_census_Levi_Hunter_household_Clay_Howard.jpg", "media/269_Hunter_Martha_Ellen_obit_NoblesvilleLedger_19Oct1917.jpg"],
    "note": "Opened by the 6 Sep 2026 audit. A December 1880 wedding and '1881' are one month apart and both may be honest; the register image decides.",
    "resolves_if": "The Jessamine County marriage register / bond, Hunter x Walker, Dec 1880 - FamilySearch 'Kentucky, County Marriages, 1797-1954' (the same series as the standing dig's Hunter x Rentfroe bond) - captured and read.",
    "opened": TODAY,
})
changes.append(f"C{nxt:03d} (Clery's birth year) and C{nxt+1:03d} (marriage 1880/1881) opened")

# ------------------------------------------------------------------ SOURCES
s = one(sources, "id", "media/269_Hunter_Martha_Ellen_obit_NoblesvilleLedger_19Oct1917.jpg")
rep(s, "caption", "READ 3 Sep (controlled engine read, TWO passing votes = TIER B)", "READ 3 Sep (controlled engine read: two runs by ONE reader, opus = one vote, tier SINGLE - corrected 6 Sep 2026)")
rep(s, "caption", ", under the headline MRS. L. L. HUNTER FOUND DEAD IN BED", " (the headline MRS. L. L. HUNTER FOUND DEAD IN BED was seen on screen on 3 Sep; it is NOT in this capture, whose left margin, headline and children's paragraph are cut off)")
s["caption"] += " &#183; 6 SEP 2026: the Ancestry index of this clipping reads the mother as &#8216;Polly Murphy Walker&#8217; &#8212; the word is cut off in this capture; if the paper prints Murphy it is a second record naming her mother&#8217;s maiden name. Full recapture owed."
changes.append("media/269 caption: headline claim removed, one-vote corrected, Murphy lead noted (W12)")
s = one(sources, "id", "media/123_Hunter_Marth_Ellen_Walker.jpeg")
s["caption"] = "READ · Martha Ellen (Walker) Hunter — the family's photograph of her, farm setting; identified by family provenance (Derek), no label in the image: PROBABLE"
changes.append("media/123 caption: provenance stated (W15)")
s = one(sources, "id", "media/068_Murphy_Marriage_Certificate.jpeg")
assert "I2AA7435DC2" in s["attached_to"]
s["attached_to"] = [x for x in s["attached_to"] if x != "I2AA7435DC2"]
changes.append("media/068 detached from ahn 17 (W14)")
s = one(sources, "id", "media/174_Jessie_Mae_Hunter_broken_stone_Kempton.jpg")
s["caption"] = s["caption"] + " &#183; 6 SEP 2026: NO record ties this stone to Levi and Martha&#8217;s family &#8212; the 1910 row once read &#8216;Jessie&#8217; is read BESSIE by the FamilySearch index; not counted among the ten children."
changes.append("media/174 caption: unconnected stone (W11)")

# ------------------------------------------------------------------ READINGS
r = one(readings, "reading_id", "E0227-martha-1917-obit")
rep(r, "note", "TWO passing votes (tier B): first at article zoom, second at 3x zoom.", "Two runs by ONE reader (opus) = one vote, tier SINGLE (corrected 6 Sep 2026; a second strong reader is owed). The headline and subheads in text_read were seen on screen on 3 Sep and are NOT in the saved capture.")
changes.append("reading E0227 note corrected (W12)")

save("persons.json", persons); save("events.json", events); save("conflicts.json", conflicts); save("sources.json", sources); save("readings.json", readings)
print(f"fix_levi_martha: {len(changes)} changes applied {dt.datetime.now():%Y-%m-%d %H:%M}")
for c in changes:
    print("  -", c)
