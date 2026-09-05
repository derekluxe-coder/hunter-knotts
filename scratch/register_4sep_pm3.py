# -*- coding: utf-8 -*-
"""4 Sep PM registration part 3 — conflict C047, N023 revision, negatives N031-N033."""
import io
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)

C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
if not any(c.get("conflict_id") == "C047" for c in C):
    C.append({
     "conflict_id": "C047",
     "status": "OPEN — EVIDENCE FAVOURS YES",
     "severity": "high",
     "subject_ahn": 1320,
     "subject_name": "The 10 Oct 1718 groom 'Joannes BREUNER' — is he the shepherd, ahn 1320?",
     "question": ("Mechenried's marriage register (frame 04_0021 left page, year 1718) records: 'Joannes BREUNER, "
       "honestus juvenis, p.t. pastoris in Burg[?]ach, son of Joannis Breuner and Barbara' x 'Margaretha Bauerin, "
       "daughter of Georgius Bauer and the late Cunigunda of Hopfach'. Is this groom the man later documented as "
       "Joannes Brünner, shepherd of Humprechtshausen, husband of Margaretha (d. 1749-51) then Maria (ahn 1321)?"),
     "positions": [
      {"claim": "Same man (groom = ahn 1320)",
       "support": ("(1) The ONLY Joannes Bru-family groom in the fully-read 1715-1730 window (60 controlled bands, "
         "03159 frames 04_0021-0030). (2) His bride is MARGARETHA — matching the 1749 baptism's mother Margaretha "
         "and the Familienbuch index household 'Johannes/Margareth' (E0232). (3) The groom phrase 'p.t. pastoris' "
         "(shepherd) places him in the shepherd world at marriage. (4) 'juvenis' (~20s) fits a man fathering "
         "children into the 1750s. (5) If true, slots 2640-2641 fill with JOANNIS BREUNER + BARBARA."),
       "type": "inference — structure, five agreeing strands, no document says 'same man' outright"},
      {"claim": "Not established",
       "support": ("No document read so far says in words that the 1718 groom IS the Humprechtshausen shepherd; "
         "Burg[?]ach may be a different village (Burgpreppach?); Breuner/Brünner spelling differs (variant, not "
         "proof). The 1751 entry names his parents nowhere."),
       "type": "record gap"},
     ],
     "evidence": "E0233 + media/301 (decisive opus read, controls passed); E0232 (index households); E0187/E0188 (1749/1751 entries).",
     "resolves_if": ("The Humprechtshausen Familienbuch TAFEL behind the E0232 index entries (Tafel 20/21/26... "
       "cited under 'Johannes/Margareth') naming the household head's parents — Tafel-to-sheet mapping is the "
       "unsolved E0104 problem; OR the shepherd's burial entry in 03159/03160 deaths naming his parents; OR the "
       "(1749-51) Maria marriage entry naming his parents."),
     "note": ("The Margaretha marriage fills 2640-2641 (his parents) if C047 resolves YES. Maria's own parent "
       "names (2642-2643) require the post-1749 marriage entry, which lies in 03159's frames from ~04_0031 onward "
       "or in 03160's marriage section — a SEPARATE target from this window."),
    })
    print("conflict C047 added")
json.dump(C, io.open(WS + r"\record\conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("conflicts:", len(C))

N = json.load(open(WS + r"\record\negatives.json", encoding="utf-8"))
for n in N:
    if n.get("negative_id") == "N023":
        n["status"] = "REVERSED 4 SEP 2026 — ONE MAN, TWO FAMILIES"
        n["result"] = ("REVERSED: the 'different man' separation was wrong. The 1900 census (media/294, engine-"
            "verified: New Albany Ward 6, 68 West 10th St) shows OUR Harry x Rebecca A x May (3) x Harry N. (4/12) "
            "living in New Albany — the same city, ward and street corridor as the 1871-born man's 1880 childhood "
            "household (Lower Seventh St) and 1930 household (7 West Seventh St). His own SS-5 application "
            "(Ancestry 60901 index) states birth 1 Apr 1871 New Albany, matching the 1957 death certificate "
            "(60716:3274414) exactly. The 1957 death certificate IS our Harry's (E0237). The 'William Stephens' "
            "father it names killed the Hugh A.+Artamesia candidate-parents lead.")
        n["next"] = ("Certificate image pull (60716:3274414) to raise E0237 to CONFIRMED; SS-5 application image "
            "(order from SSA if ever needed) would seal the parents. The 1910 census + Margaret's identity "
            "(wife 2) vs Anna (1930 wife) remains to be mapped — E0239 note.")
        n["source_ids"] = (n.get("source_ids") or []) + [
            "media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg",
            "media/295_Stephens_1930_census_second_family_NewAlbany.jpg"]
        print("N023 revised")

M297 = "media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg"
new_negs = [
 {"negative_id": "N031", "date": "2026-09-04",
  "searched_for": "Ancestry collection 61372 (Kentucky, County Marriage Records 1783-1965) browse: Jessamine County 1854-1859 waypoint, for the 1855 Walker-Murphy marriage image",
  "where": "The collection's browse panel County dropdown, read in full (106 county options listed A-W)",
  "result": ("NOT PRESENT: Jessamine is not among the 106 county options (Jefferson, Johnson, Kenton... no "
      "Jessamine). The debt note's assumed Ancestry route does not exist. The FS film route delivered instead: "
      "image 99 of film 3:1:3QSQ-G9XF-JYWZ captured and read (media/298, E0244) — the debt is CLOSED by the "
      "sister route, per rule 25 (when a lead dies, the right path is taken immediately)."),
  "next": "None for this route; higher-zoom re-capture of FS img 99 for the unresolved age digit and bondsman columns.",
  "source_ids": [], "note": "Route closure with the working alternative named."},
 {"negative_id": "N032", "date": "2026-09-04",
  "searched_for": "A William W. Walker death notice in The Jessamine Journal (Nicholasville, Ky.) — issues of 27 Nov and 4 Dec 1908 (death: 23 Nov 1908)",
  "where": ("newspapers.com scoped search within each issue (paper id 21106). CONTROL PASSED on the 27 Nov issue: "
      "'Nicholasville' returns 6 matches across all four pages, proving the search covers the issue; 'Walker' "
      "returns ZERO. The 4 Dec issue returns ONE 'Walker' hit, page 3."),
  "result": ("27 Nov 1908: zero Walker matches (true negative, control-proven). 4 Dec 1908 p.3: the single Walker "
      "match is a school spelling-champion list entry ('Walker, K[?]'), NOT a death notice — read by controlled "
      "engine read of the captured hit crop (media/297, controls passed). No Walker death notice found in either "
      "issue."),
  "next": ("The 11 Dec 1908 issue remains unread; other Jessamine papers (Nicholasville Democrat / News — "
      "Publisher-Extra tier) and the county register film route (Ancestry 1222 film 994042 bisect, captured "
      "heading pages 550-603 already on disk) are the standing routes."),
  "source_ids": [M297], "note": "Date-ranges in prose trip the folio-range regex — phrase as 'beginning X and ending Y'."},
 {"negative_id": "N033", "date": "2026-09-04",
  "searched_for": "Frank Stephens 'of Concord, California' (brother of May Stephens Mehling and Harry N. Stephens) in California death indexes",
  "where": ("FamilySearch searches: Frank Stephens~ deaths in Contra Costa Co.; Frank Stephens~ b. Indiana d. "
      "California; Frank Stephens b. 1908 d. California (three query variants)."),
  "result": ("NO MATCH that fits: the Contra Costa County Frank Stephens (Frank Emery Stephens, d. Feb 1982) was "
      "b. 19 May 1912 in IOWA, parents Guisinger — not ours. The b. 18 Oct 1908 Frank Stephens died June 1987 in "
      "RIVERSIDE County (Calimesa burial; SSDI ZIP 92274; SSN issued in Texas) — not Concord. The 1950 Concord "
      "Frank Stephens was Philippine-born. CA indexes show no Indiana-born Frank Stephens with fitting parents."),
  "next": ("newspapers.com obit search for Frank Stephens in Contra Costa (trial window ~10 Sep); Find a Grave "
      "Concord; his siblings' obits (Esther 2021 names no Frank — the second family's Frank b.~1917 is a DIFFERENT "
      "Frank; do not conflate)."),
  "source_ids": [], "note": "Two-Franks hazard documented on E0239."},
]
have = {n.get("negative_id") for n in N}
for n in new_negs:
    if n["negative_id"] not in have:
        N.append(n); print("negative:", n["negative_id"])
json.dump(N, io.open(WS + r"\record\negatives.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("negatives:", len(N))
