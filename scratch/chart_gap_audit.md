# Chart Gap Audit — Hunter-Knotts Record

Computed 2026-09-02, from the files only (no narrative): `deploy/main/record/persons.json` (125 persons),
`events.json` (203 events), `sources.json` (151), `conflicts.json` (45), `negatives.json` (17),
`RESUME.md`, `CONFIDENCE_POLICY.md`, `VALIDATION.txt`, `.last_scorecard.json`.

**Headline:** 112 of 1,321 chart slots are filled. 1,209 are empty — 103 of them are *root gaps*
(the parent is already on the chart, so the slot is fillable now); the other 1,106 are blocked behind
those gaps. The deepest **complete** generation is 5 (slots 1–31, all filled). 60 chart persons carry
**no document at all** (empty `source_ids`). 36 of 45 conflicts are open. Structural consistency is
clean: zero dangling parent ids, zero ahn-arithmetic violations, zero events pointing at nonexistent ahn.

---

## 0. Population counts (from the files)

| Count | Value | Source |
|---|---|---|
| persons in persons.json | 125 | 112 with an ahn slot (one slot each), 13 off-chart |
| off-chart persons | 13 | German in-laws (Laurentius Brünner, Kunigunda Brünner née Bäulein, Joannes Glückert, Dorothea Glückert née Hochrein, Anna Bäumlein née Seel, Agnes Brünner née Heinlein, Joannes Bäumlein, Franz Ignaz Engelbrecht, Joannes Brünner shepherd fl. 1749, Margaretha Brünner, Anna Klöffel née Brünner, Nicolaus Brünner) + Mildred Bybee née Wright. **12 of the 13 have no `id` field at all** — they cannot be referenced by `father_id`/`mother_id` until ids exist. |
| persons_joined.json | 138 | what the scorecard's "138 people" counts (adds 26 non-chart names: siblings/auxiliaries such as Ada Zoner Hunter P0126, Clara L. Hunter P0125) |
| events | 203 | 165 with `person_ahn`, 38 with null (10 flagged `subject_is_not_a_person`, 28 about named non-chart relatives) |
| max ahn | 1321 (gen 11) | ahn 1320 Joannes Brünner, ahn 1321 Maria Brünner — the German Brünner line is the deepest |

---

## (a) The missing-ahn map, 1..1321

Generation completeness (slots 1..1321):

| Gen | Slots | Filled | Empty | Notes |
|---|---|---|---|---|
| 1 | 1 | 1 | 0 | Derek |
| 2 | 2–3 | 2 | 0 | |
| 3 | 4–7 | 4 | 0 | |
| 4 | 8–15 | 8 | 0 | |
| 5 | 16–31 | 16 | 0 | **deepest complete generation (31/31)** |
| 6 | 32–63 | 28 | 4 | 44, 45, 52, 53 |
| 7 | 64–127 | 17 | 47 | |
| 8 | 128–255 | 20 | 108 | |
| 9 | 256–511 | 10 | 246 | |
| 10 | 512–1023 | 4 | 508 | |
| 11 | 1024–1321 | 2 | 296 | only 1320/1321 filled |

**Totals: 112 filled / 1,209 empty.** Every empty slot is the descendant of exactly one root gap,
so the 1,209 partition exactly into the 53 subtrees below. Side split of the 103 root gaps:
**64 paternal** (through ahn 2, Jeffrey W. Hunter), **39 maternal** (through ahn 3, Sally Kay Knotts).

### Complete root-gap map (fill these and the subtree beneath becomes reachable)

Each line: parent on chart → slots to fill → every empty slot unlocked beneath it (inclusive).

**62-slot blocks (the five biggest holes in the chart):**
| Parent (ahn) | Fill slots | Unlocks (all currently empty) |
|---|---|---|
| 22 Harry Stephens (paternal) | 44, 45 | 44-45, 88-91, 176-183, 352-367, 704-735 |
| 26 Gilbert A. Brunton (maternal) | 52, 53 | 52-53, 104-107, 208-215, 416-431, 832-863 |
| 34 William W. Walker (paternal) | 68, 69 | 68-69, 136-139, 272-279, 544-559, 1088-1119 |
| 37 Elizabeth Vandevender (paternal) | 74, 75 | 74-75, 148-151, 296-303, 592-607, 1184-1215 |
| 40 George Mehling (paternal) | 80, 81 | 80-81, 160-163, 320-327, 640-655, 1280-1311 |

**30-slot blocks (gen-7 couples):**
| Parent (ahn) | Fill | Unlocks |
|---|---|---|
| 42 James W. Moore (paternal) | 84, 85 | 84-85, 168-171, 336-343, 672-687 |
| 43 Harriet Barnaby (paternal) | 86, 87 | 86-87, 172-175, 344-351, 688-703 |
| 46 Nathaniel Birkenbine (paternal) | 92, 93 | 92-93, 184-187, 368-375, 736-751 |
| 47 Margaret Birkenbine (paternal) | 94, 95 | 94-95, 188-191, 376-383, 752-767 |
| 48 Joseph Knott(s) (maternal) | 96, 97 | 96-97, 192-195, 384-391, 768-783 |
| 49 Susanna Knott(s) (maternal) | 98, 99 | 98-99, 196-199, 392-399, 784-799 |
| 50 James Black (maternal) | 100, 101 | 100-101, 200-203, 400-407, 800-815 |
| 51 Emaline Black (maternal) | 102, 103 | 102-103, 204-207, 408-415, 816-831 |
| 54 Enos Hutson (maternal) | 108, 109 | 108-109, 216-219, 432-439, 864-879 |
| 56 Charles Kilgore (maternal) | 112, 113 | 112-113, 224-227, 448-455, 896-911 |
| 57 Mary J. Leer (maternal) | 114, 115 | 114-115, 228-231, 456-463, 912-927 |
| 58 A.J. "Andy" Walker (maternal) | 116, 117 | 116-117, 232-235, 464-471, 928-943 |
| 59 Anna Duncan (maternal) | 118, 119 | 118-119, 236-239, 472-479, 944-959 |
| 60 Eli Hatton (maternal) | 120, 121 | 120-121, 240-243, 480-487, 960-975 |
| 61 Mattie Ray (maternal) | 122, 123 | 122-123, 244-247, 488-495, 976-991 |
| 62 Myra McDermott (maternal) | 124, 125 | 124-125, 248-251, 496-503, 992-1007 |
| 64 Thomas Hunter (paternal, HUNTER line proper) | 128, 129 | 128-129, 256-259, 512-519, 1024-1039 |
| 67 Mariah Jones (paternal) | 134, 135 | 134-135, 268-271, 536-543, 1072-1087 |
| 71 Susannah Stinnett (paternal) | 142, 143 | 142-143, 284-287, 568-575, 1136-1151 |
| 72 Adam Bouse (paternal, BYBEE/BOUSE line) | 144, 145 | 144-145, 288-291, 576-583, 1152-1167 |
| 78 Archibald Montgomery (paternal) | 156, 157 | 156-157, 312-315, 624-631, 1248-1263 |
| 79 Synthia Montgomery (paternal) | 158, 159 | 158-159, 316-319, 632-639, 1264-1279 |

**15-slot:** 55 Malvina Garner (maternal) → fill 111 → 111, 222-223, 444-447, 888-895.

**14-slot blocks (gen-8 couples):**
| Parent (ahn) | Fill | Unlocks |
|---|---|---|
| 126 Jacob Helms (maternal) | 252, 253 | 252-253, 504-507, 1008-1015 |
| 131 Hester Rentfroe (paternal) | 262, 263 | 262-263, 524-527, 1048-1055 |
| 132 Thomas Reynolds (paternal) | 264, 265 | 264-265, 528-531, 1056-1063 |
| 133 Catherine Willis (paternal) | 266, 267 | 266-267, 532-535, 1064-1071 |
| 140 John Murphey Sr (paternal) | 280, 281 | 280-281, 560-563, 1120-1127 |
| 141 Polly Yarbrough (paternal) | 282, 283 | 282-283, 564-567, 1128-1135 |
| 147 Mary Shoulders (paternal) | 294, 295 | 294-295, 588-591, 1176-1183 |
| 152 Matthew Jones (paternal) | 304, 305 | 304-305, 608-611, 1216-1223 |
| 153 Mary "Molly" Crumpler (paternal) | 306, 307 | 306-307, 612-615, 1224-1231 |
| 155 Mary Lee Norman (paternal) | 310, 311 | 310-311, 620-623, 1240-1247 |

**7-slot:** 146 Johann "John Dolly" Dahle (paternal, DOLLE line) → fill 293 → 293, 586-587, 1172-1175;
154 Cornelius "Neilly" Bybee (paternal) → fill 309 → 309, 618-619, 1236-1239.

**6-slot blocks:** 166 Jacob Brünner → 332-333, 664-667 · 167 Maria Margaretha Schmitt → 334-335, 668-671 ·
220 Enoch Garner → 440-441, 880-883 · 254 Thomas Cartwright → 508-509, 1016-1019 · 255 Bathsheba Cartwright →
510-511, 1020-1023 · 260 William Renfro → 520-521, 1040-1043 · 261 Elizabeth Cheney → 522-523, 1044-1047 ·
292 Guy Jerome Dolly → 584-585, 1168-1171 · 308 DISPUTED — Bybee father → 616-617, 1232-1235 ·
328 Valentin Werb the elder → 656-657, 1312-1315 · 329 Kunigunda Ott → 658-659, 1316-1319.

**2-slot:** 442 Edom Ratcliff → 884-885 · 443 Rachel Cashatt → 886-887.

### By line (inferred from names)

- **Hunter proper (paternal):** blocked at 128/129 — parents of Thomas Hunter (ahn 64). Nothing above gen 7 on the surname line itself.
- **Knotts (maternal):** blocked at 96-99 (both Joseph and Susanna Knott(s), ahn 48/49, have no parents).
- **Kilgore (maternal):** blocked at 112/113 (Charles Kilgore, ahn 56).
- **German Brünner-Werb (paternal, via Margaretha Werb ahn 41):** blocked at 332-335 and 656-659 — but this is the line that already reaches gen 11 (1320/1321) and the Mechenried/Humprechtshausen registers are proven fetchable, so depth here is cheapest per hour even though slot counts are small.
- **Bybee/Bouse (paternal):** blocked at 144/145 (Adam Bouse) AND the 309 father-of-Neilly gap plus the DISPUTED placeholder at 308.
- **Dolle/Dahle (paternal):** blocked at 293 (father of Johann "John Dolly" Dahle) and 584/585 (Guy Jerome Dolly's parents).

---

## (b) Sourcing per chart person

Definition: a chart person is **zero-source** when `source_ids` is empty. That is **exactly 60 of 112**
(matches RESUME.md's "The 60-odd people with no document at all"). A stricter cut — no documents AND no
sourced event referencing their ahn — gives **27**; the other 33 of the 60 are held up only by events
whose sources are `prose:card-narrative`-style or single records not attached at the person level.

Sourced-event distribution over the 112 chart persons: 0 events ×34, 1 ×39, 2 ×18, 3 ×11, 4 ×4, 5 ×1, 6 ×1, 8 ×2, 13 ×1, 19 ×1.

### The 60 zero-source people, ranked by ahn (closest to Derek first)

| ahn | Person | Sourced events | Note |
|---|---|---|---|
| 1 | Derek Michael Hunter | 0 | living (privacy) |
| 2 | Jeffrey W. Hunter | 0 | living |
| 3 | Sally Kay Knotts | 0 | living |
| 5 | Mary Lou Mehling | 0 | living |
| 4 | William Lawson Hunter | 1 | **C025 critical: the Derek→William→Eldo link's birth/death certs cited but not imaged** |
| 6 | Cecil Duane Knotts | 1 | |
| 7 | Carolyn Sue Kilgore | 1 | |
| 10 | George Dewey Mehling Sr. | 4 | |
| 11 | May Philomena Stephens | 1 | |
| 12 | Henry J. Knotts | 1 | |
| 13 | Evaline Louise Brunton | 3 | C039 open |
| 15 | Margaret Hatton | 1 | |
| 20 | Michael G. Mehling | 0 | |
| 21 | Martha "Mattie" Moore | 0 | |
| 23 | Rebecca Birkinbine | 3 | |
| 24 | Grover C. Knotts | 3 | C045 open |
| 25 | Lydia Lenora Black | 4 | |
| 26 | Gilbert A. Brunton | 1 | L005 legacy-untriaged |
| 29 | Hazel M. Walker | 1 | |
| 31 | Myrtle McDermott | 1 | |
| 36 | Sylvanus Bouse | 1 | L008 |
| 37 | Elizabeth Vandevender | 1 | |
| 39 | Ellen Montgomery | 1 | |
| 48 | Joseph Knott(s) | 1 | |
| 49 | Susanna Knott(s) | 0 | C038: Susanna Sherry or Sarah Sheery? |
| 54 | Enos Hutson | 1 | |
| 55 | Malvina Garner | 2 | |
| 58 | A.J. "Andy" Walker | 1 | |
| 60 | Eli Hatton | 0 | |
| 61 | Mattie Ray | 0 | |
| 62 | Myra McDermott | 0 | grade UNVERIFIED |
| 66 | Willis Reynolds | 3 | |
| 67 | Mariah Jones | 2 | grade UNVERIFIED |
| 70 | John Murphy Jr | 1 | |
| 71 | Susannah Stinnett | 1 | |
| 76 | Thomas V. Jones | 1 | |
| 77 | Frances Bybee | 1 | |
| 110 | Vincent R. Garner | 1 | |
| 130 | Peter Rentfroe | 0 | UNVERIFIED |
| 131 | Hester Rentfroe | 0 | UNVERIFIED |
| 134–135 | (parents of Mariah Jones) | — | empty slots |
| 141 | Polly Yarbrough | 2 | |
| 146 | Johann "John Dolly" Dahle | 2 | |
| 147 | Mary Shoulders | 0 | UNVERIFIED |
| 152 | Matthew Jones | 0 | |
| 153 | Mary "Molly" Crumpler | 0 | L014 |
| 154 | Cornelius "Neilly" Bybee | 0 | L015; pension record exists (nara:RW-pension-W8184) but not attached |
| 155 | Mary Lee Norman | 0 | UNVERIFIED |
| 220 | Enoch Garner | 2 | L016 |
| 221 | Elizabeth Ratcliff | 1 | |
| 254 | Thomas Cartwright | 1 (E0154) | CANDIDATE |
| 255 | Bathsheba Cartwright | 1 (E0170, `prose:card-narrative`) | CANDIDATE |
| 260 | William Renfro | 0 | CANDIDATE |
| 261 | Elizabeth Cheney | 0 | CANDIDATE |
| 292 | Guy Jerome Dolly | 0 | CANDIDATE |
| 308 | DISPUTED — Bybee father | 0 | placeholder person, L018 |
| 442 | Edom Ratcliff | 0 | CANDIDATE |
| 443 | Rachel Cashatt | 0 | CANDIDATE |

(One row above is the 134/135 empty-slot marker, inserted to keep ahn order readable; the count of
zero-source *people* is 60.) The six CANDIDATE/DISPUTED slots 260, 261, 292, 308, 442, 443 sit on the
chart with **zero events and zero documents**.

Conversely, 7 chart persons have documents but no events: ahn 18 Alexis Asberry Bouse, 19 Della Mae Jones,
33 Paulina Reynolds, 41 Margaretha Werb, 166 Jacob Brünner (12 docs), 329 Kunigunda Ott, 1321 Maria Brünner.

---

## (c) Consistency checks

**Clean — zero breaks of these kinds:**
- `father_id`/`mother_id` pointing nowhere: **0** (all resolve in persons.json).
- Ahn arithmetic (father = 2N, mother = 2N+1): **0 violations** across all 112 slots.
- Events whose `person_ahn` has no chart person: **0**. Dangling `spouse_ahn`: **0**.
- The 38 null-`person_ahn` events are all about named non-chart subjects (Ada Zoner Hunter, Clara L. Hunter,
  uncles/cousins of the Werb household, method findings); 10 carry `subject_is_not_a_person`, 28 do not
  but match auxiliary persons in persons_joined.json (P0125, P0126, P0127, P0128, P0129, P0105, P0130–P0137, …).
- 1 withdrawn event: E0103 (method_finding, Petrus Brünner marriage search) — carried with `withdrawn_reasoning`.

**Soft breaks / observations (all verified in the files):**
1. **14 filled parent slots have no `father_id`/`mother_id` link** (chart renders, database doesn't record the link):
   ahn 23 Rebecca Birkinbine → 46/47; ahn 25 Lydia Lenora Black → 50/51; ahn 164 Valentin Werb → 328/329;
   ahn 165 Dorothea Brünner → 330/331; ahn 330 Caspar Brünner → 660/661; ahn 331 Anna Brünner née Bäulein → 662/663;
   ahn 660 Petrus Brünner → 1320/1321.
2. **One man, two entries.** "Joannes Brünner, shepherd of Humprechtshausen" exists on-chart at ahn 1320
   (d. before Aug 1751, source media/232, whose note says he is "THE SAME MAN" as the 1749 entry) AND as an
   off-chart person ("fl. 1749", sources media/231 + media/208) whose note still says "NOT CONNECTED TO THE
   CHART". The off-chart twin is stale and should be merged or its note corrected. The same likely holds for
   off-chart "Margaretha Brünner, wife of Joannes the shepherd" vs on-chart ahn 1321 "Maria Brünner" (see open C044, C041).
3. **Policy tension.** CONFIDENCE_POLICY.md: "PROBABLE LINKS do NOT extend the chart … the ahn slot stays
   empty until CONFIRMED." Yet 20 filled slots carry sub-PROBABLE link grades: LEAD ×4 (ahn 22, 23, 32, 72),
   UNVERIFIED ×7 (62, 64, 67, 130, 131, 147, 155), CANDIDATE ×8 (165, 254, 255, 260, 261, 292, 442, 443),
   HYPOTHESIS ×1 (164 Valentin Werb — and C036 says the Werb numbering is one generation out).
4. **VALIDATION.txt lists a missing file while still printing PASS:** `media/census_1950_ed3442_sh24.jpg`.
5. **12 of the 13 off-chart persons have no `id`** — they are invisible to `father_id`/`mother_id` linking.

---

## (d) Open conflicts (36 of 45)

Closed (9): C022, C023, C027, C032, C033, C035, C037, C040, C042.

**C-series open (18):**
| id | severity | ahn | subject | question |
|---|---|---|---|---|
| C025 | critical | 4 | William Lawson Hunter | BROUSE or BOUSE — is the Derek→William→Eldo link backed by an imaged record? |
| C036 | critical | 164 | Valentin Werb line | ahn numbering one generation out on the legacy prose |
| C019 | high | 83 | Maria Margaretha, wife of Michael Werb | surname Brünner or Schmitt? |
| C031 | high | 166 | Jacob Brünner / house 86 | is the 1749 shepherd an ancestor? |
| C034 | high | 165 | Anna Dorothea Brünner | baptised 1777 = the woman who married Valentin Werb? |
| C041 | high | 661 | Petrus Brünner's wife | Stäublein (1751) vs Schäffer (1776) — two wives? |
| C020 | medium | 82 | Michael Werb / wife | blood relatives? |
| C026 | medium | 17 | Martha Ellen Walker | born Jessamine or Madison Co., KY? |
| C030 | medium | — | Mary "Polly" Murphy | 1850 census identity |
| C038 | medium | 49 | Susanna / Sarah Knott(s) | Susanna Sherry or Sarah Sheery? |
| C039 | medium | 13 | Evaline Louise Brunton | "Caelene L." 1910 census identity |
| C043 | low | 154 | Cornelius "Neilly" Bybee | age discrepancy |
| C044 | medium | 1320 | Joannes Brünner, shepherd | two Brünner households, no link document |
| C045 | low | 24 | Grover C. Knotts | two marriages, no conflict? |
| C021 | low | 33 | Paulina Reynolds | PALINA or PAULINA? |
| C024 | low | 16 | Elsie Hunter Hinkle/Geyer | GEYER or GOYER? |
| C028 | medium | — | Clara L. Hunter birthplace | Franklin or Jessamine Co.? |
| C029 | low | — | 1900 census | Dea's birth month; Clery's year |

**L-series LEGACY — UNTRIAGED (18), all open:** L001 ahn 1 (Y-DNA R-M167 Pyrenean signature on a
British surname — "the most consequential unresolved fact in this project"), L002 ahn 4, L003 ahn 14,
L004 ahn 16, L005 ahn 26, L006 ahn 34, L007 ahn 35, L008 ahn 36, L009 ahn 38, L010 ahn 57, L011 ahn 64,
L012 ahn 65, L013 ahn 65, L014 ahn 153, L015 ahn 154, L016 ahn 220, L017 ahn 254, L018 ahn 308.

---

## (e) The five highest-leverage fills

Ranked by chart slots unlocked (2 people added + subtree made reachable; each of the top five unlocks **62 slots**):

1. **Death certificate or obituary of Harry Stephens (ahn 22, 1871–1957, Indiana)** — names his parents → fills 44/45, unlocks 44-45, 88-91, 176-183, 352-367, 704-735. A 20th-century Indiana death cert routinely names parents; this is the single cheapest 62-slot move in the record.
2. **September 1921 Indiana death certificate of Gilbert A. Brunton (ahn 26, ~1867–Sep 1921, Delaware County)** — the Muncie notices (L005) exist; the certificate's parent fields fill 52/53 → unlocks 52-53, 104-107, 208-215, 416-431, 832-863.
3. **1908 Kentucky death record/obituary of William W. Walker (ahn 34, 18 Jul 1832 TN – 23 Nov 1908 KY)** — also settles whether John Walker × Matilda Rue (L006's contradiction) are his parents → fills 68/69, unlocks 68-69, 136-139, 272-279, 544-559, 1088-1119.
4. **1899 Indiana death certificate/obituary of Elizabeth Vandevender (ahn 37, 1825 Pendleton VA – 30 May 1899, Goldsmith IN)** — Pendleton County Vandevenders are heavily documented → fills 74/75, unlocks 74-75, 148-151, 296-303, 592-607, 1184-1215.
5. **1893 death/burial record of George Mehling (ahn 40, 27 Jan 1829 Bavaria – 26 Nov 1893)** — note the Mechenried baptism search was already negative (media/189), so target his American death record, not the German parish → fills 80/81, unlocks 80-81, 160-163, 320-327, 640-655, 1280-1311.

Runners-up worth naming: resolving **C025/L002** (image William Lawson Hunter's birth cert 46323 and 2017
death cert — ahn 4 has zero documents and is the single most load-bearing link); the **DISPUTED slot 308**
(resolves L018, fills 616/617, and un-blocks the correct Bybee line); and the **German registers** for
656/657 (parents of Valentin Werb the elder) and 332/335, where the chart already runs deepest (1320/1321)
and the sources are proven programmatically fetchable.

---

## Scorecard cross-check (RESUME.md block vs recomputation)

RESUME.md (computed 2026-09-02 by publish.py): "138 people · 203 sourced events · 134 imaged documents ·
45 conflicts · 17 logged negative searches. Chart carries ahn 1321. 12 image-pending debts."

| Claim | Recomputed | Match |
|---|---|---|
| 138 people | persons_joined.json = 138 (persons.json itself holds 125; chart slots 112) | yes, but "people" includes 26 non-chart names |
| 203 sourced events | events.json = 203; all 203 have non-empty source_ids; 1 withdrawn (E0103) | yes |
| 134 imaged documents | sources.json 151, `on_server` true = 134 | yes |
| 45 conflicts | conflicts.json = 45 (36 open, 9 closed) | yes |
| 17 negatives | negatives.json = 17 | yes |
| chart carries ahn 1321 | max ahn in persons.json = 1321 | yes |

VALIDATION.txt's "people with at least one document: 108" uses the 138-person denominator; on the
chart-file denominator it is 52 of 112 (hence the 60 zero-source above). Both are true; they count
different populations.
