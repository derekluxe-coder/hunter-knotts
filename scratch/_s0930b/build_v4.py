"""POST-WRITE NOTE (30 Sep, session 294d68b4): after register.py wrote drafts_v4.json, integrity check I flagged the
source transcription's notation phrase {opus: ... | fable: ...} as an ellipsis; that one phrase was changed in
record/sources.json (and here) to {opus: [its reading] | fable: [its reading]} - nothing else. drafts_v4.json is
kept as the file that was verified and written.
Drafts v4 = v3 + the final check (wf_a4b2dacd-2c3) corrections. Drafts v3 (after the re-review wf_473cdc09-ba8, scratch/_s0930b/rereview_findings.txt) - built on v2 for session 294d68b4 (scratch/_s0930b): every review finding of wf_6e6c6678-730
applied (scratch/_s0930b/review_findings.txt). Reader quotes are pulled from runs.json so they
are character-exact (v1 lost an em dash and six backticks)."""
import json

RUNS = {r["run_id"]: r for r in json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))}
GEO = json.load(open("scratch/_s0930b/geometry.json", encoding="utf-8"))
MODEL = {"cowork-opus": "claude-opus-5-5", "cowork-fable": "claude-fable-5-1"}

VOCAB = ("Verdict vocabulary (v2, after review): AGREE = same reading and NEITHER family hedged, in its "
         "final line or its prose; CONSISTENT = one family firm, the other hedged with that reading among its "
         "alternatives (one witness, not agreement - stays bracketed); BOTH-HEDGED = both families hedged "
         "(shared and differing alternatives listed; stays bracketed); DIVERGENT = one family firm, the other "
         "hedged WITHOUT that reading among its alternatives; SPLIT = two firm readings differ; UNRESOLVED = at "
         "least one family declines to read it. text_read brackets every alternative either family gave. "
         "Anything not said by a reader is attributed: 'registrar's eye' or 'reviewer's look' - neither is a "
         "vote. A prose hedge that names no alternative (e.g. 'fairly sure', 'fair confidence') is quoted in the verdict and adds "
         "no bracket; it does not by itself change a label. No eye tiebreak was applied: the registrar had seen both answers.")


def quotes(target):
    g = GEO[target]["runs"]
    parts = []
    for reader in ("cowork-opus", "cowork-fable"):
        rid = g[reader]
        parts.append(f"{reader} {rid} ({MODEL[reader]}): '{RUNS[rid]['answer']}'")
    return ". ".join(parts) + "."


R = []


def add(rid, target, text, verdicts, pre, post=""):
    R.append({"reading_id": rid, "target": target, "text_read": text, "verdicts": verdicts,
              "note": f"{pre} {quotes(target)} Both runs' controls passed. {post}".strip()})


add("FB395-lower-hv", "fb124-lower-hv",
    "1787 | De[c/r][.] | 1[7][.] | Joh. Jacob Br[u/ü]nner",
    {"year": "AGREE 1787 (opus prose: 'fairly confident about the 8, but it is a little compressed' - a hedge naming no alternative)",
     "month": "CONSISTENT: fable 'Dec.' firm; opus De[c/r]",
     "day": "CONSISTENT: fable '17.' firm; opus 1[7?]",
     "name": "BOTH-HEDGED, identically: 'Joh. Jacob Br[u/ü]nner' - the mark over the u is a u-bow or an umlaut, neither family decides",
     "right-edge fragment": "fable only; outside the cell - measured by the verifier's review: a double column rule at x 914-922, the cell strip x 883-913 blank, and the ink at x 923-930 (the read region ends at x 930) is the leading stroke of the Copulations-Zeit year"},
    "p.124 LOWER household block, Hausvater cells (Alter: Jahr | Monat | Tag; Name).",
    "The Name cell below this line lay outside the read region; the registrar's eye (sessions ffeda0d2 and 294d68b4) and the verifier's review both see no 'Eltern' sub-entry there - an observation, not a read.")

add("FB395-lower-cop", "fb124-lower-cop",
    "181[4/6] | J[u/a][l/n][i] | 6[t?]",
    {"year": "'181' AGREE; last digit CONSISTENT on 4 - fable '1814' firm ('alternatives considered: none plausible'); opus prefers 6 and does not exclude 4",
     "month": "BOTH-HEDGED: both prefer 'Juli'; opus J[u?]l[i?] with Juni as alternative; fable J[u/a?]li",
     "day": "6 in both; a raised stroke after it - fable 't[?]' (ordinal), opus a stroke it cannot resolve",
     "right-edge fragment": "both report one (opus 'possibly J or y'; fable a tall looped downstroke, J, Z or F) - beyond the column rule, in the Hausmutter column (registrar's layout), not part of this cell"},
    "p.124 lower block, Copulations-Zeit.",
    "Preference pattern, not a settled fact: in this cell and in FB395-lower-kids-birth line 2 opus prefers 6 and fable 4 (there both are firm). An exemplar exists on this sheet (same hand by the reviewers' look, not a reader's statement): the last digit of '1784' in FB395-upper-kids-birth line 3, read 4 by both families (opus 'the looped Kurrent form of 4'; fable 'open, u-shaped old-style 4') - the natural control for any re-read of the two cells. (Reviewer's look, not a vote: the disputed glyph has that same open form.) The sheet's internal chronology (FB395-lower-kids-birth; C019 update_30sep) also bears on the call.")

add("FB395-lower-hm", "fb124-lower-hm",
    "Margaretha Sch[m]i[tt/dt/ll] / Eltern / Johann Sch[m]i[tt/dt/ll] / Marg. Gl[ü/ö/u]cker[t/d][s/in?]",
    {"Margaretha, Eltern, Johann, Marg.": "AGREE",
     "Sch?i?? (twice)": "m CONSISTENT (fable firm; opus brackets it: 'minims that I read as m'); final pair BOTH-HEDGED - opus tt (alternatives dt, ll), fable [d/t]t; shared: tt, dt",
     "Gl?cker?": "BOTH-HEDGED: G-l-c-k-e-r shared; vowel ü (opus: a u with a mark above it, probably the umlaut - so plain u is its alternative) / ü or ö (fable); ending t? (opus: the flourish could be just an ending stroke or could hide a further s or in) / t or d (fable)",
     "left-edge fragment": "both report one (opus: a looped mark like b or 6 it cannot read; fable: a partial stroke belonging to the neighbouring column) - outside the cell, in the Copulations-Zeit column (registrar's layout)"},
    "p.124 lower block, Hausmutter with her 'Eltern' sub-entry.",
    "This is the read route RT0045 was logged for (slot 334, person ahn 167: 'A two-family blind read of her Eltern sub-entry fills slots 334/335 if the household is identified as ahn 166/167'). OUTCOME: the Eltern are read, hedged as above; slots 334/335 are NOT filled - the household is identified with 166 x 167 only by argument (see C031 update_30sep), the surnames are hedged, and an operator note to session 294d68b4 on 30 Sep 2026 (an operator's instruction, not Derek's words) said 'No tree expansion.' The Hausmutter as read, 'Margaretha Sch[m]i[tt/dt/ll]', matches the chart's ahn 167 'Maria Margaretha Schmitt' in the given name Margaretha and within the surname hedge; the Hausmutter cell as read has no 'Maria'. The document that could fill 334/335 directly is the couple's own marriage entry in the Mechenried register - J[u/a][l/n][i] 6 of 1814 or 1816 by this sheet (FB395-lower-cop) - which would name the bride's parents.")

add("FB395-lower-kids-names", "fb125-lower-names",
    "[A/H]. M. Margaretha / 1 Johannes / 2 E[v/o]a Margaretha",
    {"line 1": "CONSISTENT: opus 'A. M. Margaretha' firm; fable the same in its final line, with H as the alternative for the first initial in its prose",
     "line 2": "AGREE Johannes",
     "line 3": "CONSISTENT: fable 'Eva' firm; opus E[v/o]a",
     "margin numerals": "opus shows 1 and 2 beside lines 2-3 and none on line 1; fable reports 'the margin numerals \"1\" and \"2\"' beside lines 2-3 and is silent on line 1 (reviewer's look, not a vote: the numeral cell beside line 1 is blank)"},
    "p.125, 'Verhaeltnisse der Kinder' Name column for the LOWER household, with the numeral column at its left.",
    "The given-name form as read, '[A/H]. M. Margaretha', differs from the 1831 register's 'Maria Margaretha' (E0011) and the family-book index's 'M. Marg. Schmitt' (C019 update_30aug).")

add("FB395-lower-kids-birth", "fb125-lower-birth",
    "181[3/9] | Mai | 1[2/8] / 181[4/6] | Jan. | 18 / (empty) / 1815 | Jun[.] | 16",
    {"line 1": "year BOTH-HEDGED - 3 preferred by both, 9 the alternative of both; Mai AGREE; day CONSISTENT - opus 12 (prose: 'the first stroke is looped, but I'm fairly sure it's 1'), fable 2 with 8 as alternative",
     "line 2": "year SPLIT, both firm: opus 1816, fable 1814; Jan. AGREE; 18 AGREE",
     "line 3": "AGREE empty",
     "line 4": "1815 AGREE; month AGREE on 'Jun' (the period is fable's only; opus: 'I can't see a closing letter or full stop'); 16 AGREE"},
    "p.125 lower household, Geburt (Jahr | Monat | Tag). Line numbers here count ruled lines (the names reading counts written lines, so its line 3 'Eva Margaretha' is this reading's line 4); the pairing of names, births and marriages across the three p.125 crops is by shared row position - registrar's layout, which the verifier's review confirms.",
    "NEITHER family read 1810 or 10 on line 1. CHRONOLOGY, as read: under the 3 both families prefer on line 1, the dates are implausibly (8 months, with 4 on line 2) or near-impossibly (7 months and against the numeral order, Johannes 1 and Eva 2, with 6) close for one mother; under the alternative 9 with fable's 4 they are consistent (1814, 1815, 1819), but a birth in May 1819 would make the 1831 bride about twelve at E0011's date (implausible; media/186's caption and media/181 point to 1810) - so IF line 1 is ahn 83, one date on this block is probably wrong as read (or two births fell about eight months apart); under 6 on line 2 the Eva-Johannes clash stands whatever line 1 reads. Which date, is not settled here. Under either family's reading of the 4/6 glyph, Johannes (numeral 1) is born Jan. 18 before the Copulations-Zeit J[u/a][l/n][i] 6 of the same year (FB395-lower-cop). (Registrar's inference, not a read: the 1831 register's '10 May 1810' for line 1 with fable's 1814 would space the births plausibly; Johannes would still precede the Copulations-Zeit as read.)")

add("FB395-lower-kids-cop", "fb125-lower-cop",
    "180[1/i] | Sep[t/l][.] | 13 | Michael Wer[b/l/h]. / (lines below empty)",
    {"year": "'180' AGREE, unhedged by both; last digit BOTH-HEDGED - 1 preferred by both, i the alternative of both (opus prose: the digit looks a bit like an i; fable: 180[1/i])",
     "month": "CONSISTENT: opus 'Sept' firm; fable 'Sept' with t/l for the last letter, possibly 'Sept.' with a terminal stroke",
     "day": "AGREE 13",
     "name": "'Michael' AGREE; surname BOTH-HEDGED - W-e-r shared, final letter b/l (opus), b/l/h (fable)",
     "rows": "BOTH: only the first ruled line carries writing; every line below is empty"},
    "p.125 lower household, Copulation (wann: Jahr | Monat | Tag; mit wem).",
    "AS READ, THE YEAR CANNOT BE THIS MARRIAGE'S: the parish register dates the marriage of Michael Werb and Maria Margaretha 13 Sept 1831 (E0011) and the groom was born 29 Sept 1805 (E0010); the '180' is unhedged by both families. Three branches, none chosen: the clerk wrote 0 for 3; both readers misread the digit; or this line is not the E0011 marriage - the identification rests on 'Wer[b/l/h]', 'Sep[t/l] 13' and the household's parents, not on the year. (Hypothesis only: '1801' is the year written higher in the same column, for the upper household's first child - a possible copying slip.)")

add("FB395-upper-hv", "fb124-upper-hv",
    "[K/C]aspar {opus: Bru[n/ck/?]ner (superscript: u-bow or doubling bar) | fable: Brückner} / Eltern / Peter {opus: B[i/r/u][?][?]ner | fable: Brückner} / Margaretha Scha[ff/ſſ/ſf]ner / {opus: ([St/M/N?]a[b/l]lein[?])-, unresolved, probably a place name | fable: (Stä[b/d]lein)-}",
    {"Kaspar": "CONSISTENT: opus firm; fable K with C as alternative",
     "Kaspar's surname": "UNRESOLVED: opus 'Bru[?][?]ner' (prose: [n/ck/?]) - the middle letters blotted, a superscript stroke that may be a u-bow or a doubling bar over n ('Brunner'), cannot be told from 'Bruckner'; fable 'Brückner' - u with a diacritic hook (ü), 'ck' read through an ink blot it names on this line",
     "Eltern, Peter, Margaretha": "AGREE",
     "Peter's surname": "UNRESOLVED: opus 'B[i/r/u][?][?]ner'; fable 'Brückner' ('same construction as line 1 but cleaner')",
     "Scha??ner": "BOTH-HEDGED: opus Scha[ff?]ner (prose [ff/ſf/?]); fable 'Schaffner' with ſſ as alternative",
     "parenthetical": "UNRESOLVED: opus declines ('I can't resolve this one'), recording the glimpse '([St/M/N?]ablein[?])' (b or l; l-e-i-n or l-e-i-n-?) and calling the line 'probably a place name'; fable '(Stä[b/d]lein)-'"},
    "p.124 UPPER household block, Hausvater name and 'Eltern' sub-entry. The control for this target was the Hausmutter's 'Eltern:' (the usual control lies inside this region).",
    "THE BRUECKNER READING IS ONE FAMILY'S, AND IT IS THE TRAP THE RECORD ALREADY NAMES (the Brünner/Brückner/Brümmer confusion, C031's note); this same book holds a real Brückner household (media/223, Andreas Brückner). A reviewer, having seen the answers, judged the cluster to contain a tall ascender that a plain 'nn' would not make - the trap is live in the ink; that is a review, not a vote. No surname is claimed from this cell. The Hausvater's age cells lay outside the read region and are not described here.")

add("FB395-upper-cop", "fb124-upper-cop",
    "{opus: struck through, unresolvable (glimpses 1[?] 2[?] [?]) | fable: 177[6/4], no strike reported} | [F/D/S]ebr | [5/S/″]",
    {"year": "UNRESOLVED: opus reports a heavy diagonal strike-out over three or four small characters and declines; fable reads '177' clearly with the last digit 6 or 4 and reports no strike - the families disagree on whether the cell is struck, not only on the digits",
     "month": "BOTH-HEDGED: both read 'Febr'; opus F with D as alternative, fable F with S as alternative",
     "day": "CONSISTENT: fable 5 firm; opus 5[?] with S or a ditto mark as alternatives"},
    "p.124 upper block, Copulations-Zeit.",
    "")

add("FB395-upper-hm", "fb124-upper-hm",
    "Anna Ba[u/ü][n/m?]lein / Eltern: / Sigismund Ba[u/ü][n/m?]lein / Agatha Sche[u/i]ring",
    {"Anna, Eltern:, Sigismund, Agatha": "AGREE",
     "Ba??lein (twice)": "BOTH-HEDGED: both bracket u/ü (fable leans to a plain u-bow); opus cannot count the minims after 'a' - u+n fits best, 'Baumlein' not excluded; fable reads n",
     "Sche?ring": "CONSISTENT: opus 'Scheuring' firm; fable Sche[u/i]ring"},
    "p.124 upper block, Hausmutter and her 'Eltern:' sub-entry.",
    "")

add("FB395-upper-kids-names", "fb125-upper-names",
    "1 Anna Dorothea / 2 Leonard / 3 Margaretha / [4/2/h] Joh. Jacob",
    {"names": "AGREE all four",
     "margin numerals": "1-3 reported by both (opus in its prose table); the fourth BOTH-HEDGED - opus 4 with 2 as alternative, fable '4[? 4/h-shaped stroke]'"},
    "p.125, children Name column for the UPPER household, with the numeral column at its left.",
    "")

add("FB395-upper-kids-birth", "fb125-upper-birth",
    "177[7/5] | Febr | 6 / 1780 | Jan. | 22 / 1784 | Mai | [1/2]9 / 178[7/9] | De[c/r/z] | 17",
    {"line 1": "year CONSISTENT - fable 1777 firm, opus 7 with 5 as alternative; Febr 6 AGREE",
     "line 2": "AGREE 1780 Jan. 22",
     "line 3": "1784 AGREE (opus 'the looped Kurrent form of 4'; fable 'open, u-shaped old-style 4'); Mai AGREE; day CONSISTENT - opus 19 firm, fable first digit 1 with 2 as alternative",
     "line 4": "year CONSISTENT - fable 1787 firm, opus 7 with 9 as alternative (reviewer's look, not a vote: leans 9); month BOTH-HEDGED - opus Dec (prose: Dec or Dez), fable De[c/r]; 17 AGREE"},
    "p.125 upper household, Geburt. Line numbers count written lines (blank rows between lines 2-3, both families; between 3-4, fable).",
    "")

add("FB395-upper-kids-cop", "fb125-upper-cop",
    "180[1/7] | Nov. | 24 | Valentin Wer[b/k/t]. / 1810 | Juli | 16 | Marg. Müller v[n][.] {opus: Ke[s/f][t/l]in. | fable: Ke[ß/fs/ss]tein.} / 181[3/2/0/9] | Nov | 23 | Konrad {opus: Bo[h/k][o/e]n | fable: Böhm}",
    {"line 1": "year CONSISTENT - fable 1801 firm, opus 1 with 7 not ruled out (prose); Nov. 24 AGREE; Valentin AGREE (opus notes a small circle-like mark above the V); surname BOTH-HEDGED - b preferred by both, opus alternative k, fable alternative t",
     "line 2": "1810 Juli 16 AGREE; 'Marg. Müller' AGREE; the connective BOTH-HEDGED 'v[n]' (the full stop is fable's only); the place BOTH-HEDGED with no shared reading - the families do not agree on its letter count (opus six letters ending -in, fable -tein)",
     "line 3": "year BOTH-HEDGED - 3 preferred by both; opus alternative 2, fable alternatives 0 and 9; Nov 23 AGREE; Konrad AGREE; surname DIVERGENT - fable 'Böhm' firm, opus 'Bo[h/k][o/e]n' (umlaut-or-flourish mark noted) without Böhm among its alternatives",
     "line 4": "both: nothing written below line 3 (Joh. Jacob has no marriage entry here)"},
    "p.125 upper household, Copulation (wann; mit wem).",
    "")


# ---------------- v3: conflict updates rewritten after the re-review (wf_473cdc09-ba8) ----------------
GENRE = ("on the registrar's understanding of the genre, a Familienbuch is compiled from the parish books by a later hand - "
         "the record holds no statement of when or by whom this one was compiled")
C = {}
C["C019"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): THE FAMILY-BOOK HOUSEHOLD SHEET IS READ - media/395 (Familienbuch Humprechtshausen pp.124-125, "
    "registered 30 Sep under route RT0045), p.124 lower block and its children on p.125; two-family blind reads (cowork-opus + cowork-fable), every "
    "control passed; readings FB395-lower-hv, -lower-cop, -lower-hm, -lower-kids-names, -lower-kids-birth, -lower-kids-cop (every bracket below is "
    "the readings'). WHAT WAS READ: Hausvater 'Joh. Jacob Br[u/ü]nner', his Alter cells 1787 De[c/r] 1[7] (read as a birth date on the sheet "
    "format, media/223 precedent); Hausmutter 'Margaretha Sch[m]i[tt/dt/ll]', her Eltern 'Johann Sch[m]i[tt/dt/ll]' and 'Marg. "
    "Gl[ü/ö/u]cker[t/d][s/in?]'; Copulations-Zeit 181[4/6] J[u/a][l/n][i] 6[t?] (fable 4 firm; opus prefers 6, 4 not excluded). Children, paired by "
    "row position: '[A/H]. M. Margaretha', born 181[3/9] Mai 1[2/8], with no margin numeral in opus's read (fable silent on that line); numeral 1 "
    "'Johannes', born 181[4/6] Jan. 18 (here both families firm: opus 1816, fable 1814); numeral 2 'E[v/o]a Margaretha', born 1815 Jun[.] 16. "
    "Marriage columns, first line only: '180[1/i] | Sep[t/l][.] | 13 | Michael Wer[b/l/h].' WHAT IT BEARS ON - bearing, not proof, and with a "
    "caveat: " + GENRE + "; so its agreement with the parish books is not wholly independent of them, which qualifies update_30aug's word "
    "'independent' for the family-book index as well. (1) The book places the Margaretha who married a Michael Wer[b/l/h] on Sep[t/l] 13 in Joh. "
    "Jacob Br[u/ü]nner's household as a child of that sheet - the placement E0013 gives her. (2) If her year's last digit is 3, as both prefer, "
    "her birth falls before either reading of the parents' marriage (J[u/a][l/n][i] 1814 or 1816); under the register's 1810 (3a below) it falls "
    "before both on any reading; only the sheet's alternative 9 puts it after. A birth before the marriage is one mechanism for reading (b) of this "
    "conflict's note ('the bride legally carried her mother's name'), not reading (b) itself - and it does not single her out: under either "
    "family's reading of the 4/6 glyph, Johannes (numeral 1) is also born before the Copulations-Zeit (Jan. 18 against J[u/a][l/n][i] 6 of the "
    "same year). (3) CONTRADICTIONS, RECORDED AND NOT RESOLVED: (a) the 1831 marriage entry itself (media/186, the entry of E0011/E0013) gives the "
    "bride's birth as '10 May 1810 in Humprechtshausen' (its sources.json caption, from a direct read at magnification on 28 Aug 2026 - never "
    "registered as an event or a controlled reading), and the 1854 manifest (media/181) lists a Margaretha of 44 in the Werb party (identifying "
    "her with this woman is itself an inference); the family book as read gives Mai 1[2/8], 181[3/9], and neither family read 1810 or 10. Two "
    "documents disagree. (b) Under the 3 both families prefer on her line, the sheet's birth dates are implausibly (8 months, with 4 on Johannes's "
    "line) or near-impossibly (7 months and out of numeral order, with 6) close for one mother; under the alternative 9 with fable's 4 they are "
    "consistent (1814, 1815, 1819), but a birth in May 1819 would make the 1831 bride about twelve at E0011's date (implausible; media/186's "
    "caption and media/181 point to 1810) - so IF this child is ahn 83, one date on the block is probably wrong as read (or two births fell "
    "about eight months apart); and under 6 on Johannes's line the Eva-Johannes clash stands whatever her line reads. Registrar's inference, not a read: the register's 1810 for her line with fable's 1814 would space the births plausibly "
    "(Johannes would still precede the Copulations-Zeit as read). (c) The marriage year reads '180' to both families, unhedged, while the parish "
    "register dates this marriage 13 Sept 1831 (E0011) and the groom was born 1805 (E0010): either the clerk wrote 0 for 3, or both readers "
    "misread the digit, or this line is not the E0011 marriage (its identification rests on Wer[b/l/h], Sep[t/l] 13 and the parents, not the "
    "year). The given-name form '[A/H]. M. Margaretha' also differs from the register's 'Maria Margaretha'. RT0045 (slot 334, person 167): its read "
    "is done (FB395-lower-hm) and slots 334/335 are NOT filled - the household is identified with 166 x 167 only by argument (C031 update_30sep), "
    "the surnames are hedged, and an operator note to session 294d68b4 (not Derek's words) said 'No tree expansion.' NOTHING IS CLAIMED: no "
    "surname is decided, the status stands, nothing on the chart changes. OWED: (i) the Mechenried marriage entry of Jacob Br[u/ü]nner and "
    "Margaretha Sch[m]i[tt/dt/ll] - J[u/a][l/n][i] 6 of 1814 or 1816 by this sheet - which would name his parents, his bride and her parents in "
    "one entry (RT0045's 334/335 directly); (ii) a controlled two-family read of media/186's bride-birth cell and an event for it; (iii) a re-read "
    "of the 4/6 cells using as a control the '1784' on this sheet, read 4 by both families (same hand by the reviewers' look, not a reader's "
    "statement); (iv) the resolves_if route (her own baptism) searched at 1810 first, then 1813 (a hit at 1819 would instead test whether her line is NOT ahn 83) - the Brünner section of the baptism "
    "index as transcribed (E0059) offers no Margaretha at a folio that can fall in 1810-1813 (its highest, 180, precedes folio 227 = 1805, "
    "media/188), so the search runs by date in the register, or through the Schmitt section, which update_30aug_2 says is unchecked.")
C["C031"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): A SHEET THAT BEARS ON THIS QUESTION - media/395, p.124 (a different sheet from house 86's, which is "
    "p.399, E0045/media/208). Its 'Haus Nro.' cells were NOT read - the lower block's carries a numeral (reviewers' look, not a read) outside every "
    "read region, and that is the house number this conflict's resolves_if needs: a two-family read of it is owed. THE ARGUMENT, WITH ITS THREE "
    "IDENTITY STEPS NAMED: (i) the lower household is taken as ahn 166 x 167 on the family-book index line already in the record ('Brünner Joh. "
    "Jacob / Margar. Schmitt', E0074), this sheet's Hausmutter 'Margaretha Sch[m]i[tt/dt/ll]' and its children's marriage line 'Michael "
    "Wer[b/l/h]', Sep[t/l] 13, whose year reads '180[1/i]' (see C019 update_30sep) - an identification, not an identity block (RT0045 itself says "
    "'the household that may be ahn 166 x ahn 167'). (ii) The upper household's child 4, 'Joh. Jacob', born 178[7/9] De[c/r/z] 17 "
    "(FB395-upper-kids-names/-birth), is the lower Hausvater 'Joh. Jacob Br[u/ü]nner', whose Alter cells read 1787 De[c/r] 1[7] (FB395-lower-hv; "
    "read as a birth date on the sheet format, media/223 precedent): the same given names and, on the preferred readings, the same day and month; "
    "the year agrees on both families' preferred reading (1787) - only opus's alternative 9 for the upper block, toward which a reviewer's look "
    "leans, would not. The upper household is the one C035 update_30sep_2 matches to ahn 330/331 by content (given names, and children's dates "
    "matching E0060, E0070, E0063); its surname cell is not agreed between the families. (iii) For the chain back to house 86: Kaspar's father "
    "Petrus (E0097) is the 1751 Petrus of C040's resolution - which is C041's open question, and C041 update_20sep favours two different men; IF the "
    "parenthetical beside Scha[ff/ſſ/ſf]ner on this sheet is a surname (not read; opus suggests a place - see C041 update_30sep), it is the "
    "compiler's view of that step, not independent of the registers. IF (i) and (ii) hold, and the upper household is ahn 330 x 331 as C035 "
    "update_30sep_2 matches it by content (its surname cell not agreed between the families): Jacob (166) is a son of Kaspar (330) and Anna (331), and Michael Werb (82) and his wife (83) were first cousins, his mother Anna Dorothea "
    "(165) being that household's child 1. IF (iii) holds as well: through E0097 and C040's resolution (Joannes the shepherd, Petrus's father), the "
    "shepherd of house 86 would be Jacob's great-grandfather - which is this conflict's question. AGAINST, ALREADY IN THE RECORD: C020 (NARROWED) "
    "reads E0011's 'Ohne Disp. getraut' as the parish stating that no impediment of consanguinity existed; first cousins would, on the registrar's "
    "understanding of the canon law then in force, have needed a dispensation (see C020 update_30sep). THIS IS AN ARGUMENT, NOT A READ LINK, and it "
    "is in tension with C020. Nothing is filled: slots 332/333 stay empty (an operator note to session 294d68b4, 30 Sep 2026 - not Derek's words: "
    "'No tree expansion.'). Any future graded conclusion on 332/333 must answer C020; one on this conflict's house-86 question must also answer C041. WHAT WOULD MAKE IT A LINK: Jacob's own marriage "
    "entry - J[u/a][l/n][i] 6 of 1814 or 1816 by this sheet - in the Mechenried marriage register, which would name his parents and his bride's "
    "(steps i and ii in one document). That entry would not touch step (iii), which stays C041's question (its resolves_if and "
    "update_20sep routes); only with (iii) settled does the link reach house 86. His baptism, sought by date (Dec 1787, or 1789 on opus's alternative), would document step (ii) only - and "
    "the Brünner section of the baptism index as transcribed (E0059) lists no Jacob, so the index cannot find it; his absence there may itself bear "
    "on the surname.")
C["C020"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): A TENSION, RECORDED AND NOT RESOLVED. The family book (media/395) may make 82 and 83 first "
    "cousins: C031 update_30sep sets out an identity argument - the upper household's child 4 'Joh. Jacob' (178[7/9] De[c/r/z] 17) as the lower "
    "household's Hausvater (Alter cells 1787 De[c/r] 1[7]) - under which 83's father Jacob (166) and 82's mother Anna Dorothea (165) are siblings. "
    "That is first-cousin consanguinity - on the registrar's understanding of the canon law then in force (canonical computation: the second degree "
    "collateral, within the prohibited degrees, so a dispensation was required); the record holds no document stating the rule. E0011 records "
    "'Ohne Disp. getraut'. So either that argument fails; or this conflict's reading of 'Ohne Disp.' as a statement about consanguinity is wrong "
    "(it could refer to a dispensation from the banns); or the entry is a consanguinity statement that is itself wrong or incomplete (kinship "
    "undisclosed, or a dispensation obtained and not entered); or the rule as the registrar understands it did not apply (no document in the "
    "record states it). This record holds no read of the heading of the column carrying 'Ohne Disp.' - it is not in media/186's crop, so a "
    "capture of that register page's head is owed first. Status stands; nothing changes. WHAT WOULD SETTLE IT: a capture and read of that "
    "column heading, and Jacob Brünner's own marriage "
    "entry (J[u/a][l/n][i] 6 of 1814 or 1816 by the family book), which would name his parents.")
C["C034"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): THE 1777 BIRTH AND THE 1801 WERB MARRIAGE STAND ON ONE CHILD LINE OF THE FAMILY BOOK - media/395 "
    "p.125, upper household (readings FB395-upper-kids-names, -birth, -cop): child 1 'Anna Dorothea', born 177[7/5] Febr 6 (fable 1777 firm; opus "
    "7, 5 not excluded), married 180[1/7] Nov. 24 'Valentin Wer[b/k/t].' (fable 1801 firm; opus 1, 7 not ruled out) - the day of E0060 (6 Feb 1777) "
    "and the marriage of E0063 (24 Nov 1801) on one numbered line, under the reading both families prefer. What update_30aug_3 called 'still not "
    "stated by any single document' is now stated by one compiled document. The 'against' sentence, about the 1831 entry, is unchanged: the sheet "
    "names no Michael, and the 1801-to-1831 step rests, as before, on E0011 and E0065/E0069. CAVEATS: " + GENRE + ", so this is the compiler's "
    "identification, not an eyewitness's; the household's surname cell is not agreed between the families (FB395-upper-hv). Bearing, not closure; "
    "the status stands.")
C["C035"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): THE ROUTE resolves_if NAMES IS ADVANCED, NOT COMPLETED. ONE Kaspar household was read - the upper "
    "block of media/395 p.124 and its children on p.125 (the lower block, a Joh. Jacob household, is banked on C019/C031); two-family blind reads, "
    "every control passed; readings FB395-upper-hv, -upper-cop, -upper-hm, -upper-kids-names, -upper-kids-birth, -upper-kids-cop (every bracket "
    "below is the readings'). The sheet is identified by CONTENT, not by its surname or an index number: the index numbers for 'Brünner Kaspar / "
    "Anna Bäumlein' have never been mapped to pages (E0075/E0104), and the sheet's surname cell is not agreed. WHAT WAS READ: Hausvater "
    "'[K/C]aspar', surname {opus: Bru[n/ck/?]ner, with a superscript that may be a u-bow or a doubling bar | fable: Brückner}; his Eltern 'Peter' "
    "{opus: B[i/r/u][?][?]ner | fable: Brückner} and 'Margaretha Scha[ff/ſſ/ſf]ner', with a parenthetical line UNRESOLVED between the families "
    "(fable '(Stä[b/d]lein)-'; opus '([St/M/N?]ablein[?])', 'probably a place name' - see C041 update_30sep); Copulations-Zeit - the families "
    "disagree on whether the year is struck through (opus: struck, unresolvable; fable: 177[6/4], no strike reported) - month [F/D/S]ebr, day "
    "[5/S/″]; Hausmutter 'Anna Ba[u/ü][n/m?]lein', her Eltern 'Sigismund Ba[u/ü][n/m?]lein' and 'Agatha Sche[u/i]ring'. Children, margin-numbered "
    "1 to [4/2/h] by both families: 1 Anna Dorothea, 177[7/5] Febr 6, married 180[1/7] Nov. 24 Valentin Wer[b/k/t].; 2 Leonard, 1780 Jan. 22, "
    "married 1810 Juli 16 Marg. Müller v[n][.] of a place the families read differently (opus Ke[s/f][t/l]in, fable Ke[ß/fs/ss]tein); 3 "
    "Margaretha, 1784 Mai [1/2]9, married 181[3/2/0/9] Nov 23 Konrad (opus Bo[h/k][o/e]n, fable Böhm); 4 Joh. Jacob, 178[7/9] De[c/r/z] 17, no "
    "marriage entered. BEARING: the given names agree with the 1776 marriage (E0096-E0098: Peter and Margaretha; Sigismund and Agatha), and the "
    "surnames are close variants of the register's, not agreements (Scha[ff/ſſ/ſf]ner / Schäfferin; Ba[u/ü][n/m?]lein / Bäulein, Bäumlein; "
    "Sche[u/i]ring / Schewing). The children's dates match the 1777 baptism's day (E0060, 6 Feb), the 1780 baptism (E0070, 22 Jan) and the 1801 "
    "marriage (E0063, 24 Nov). The Hausmutter cells as read enter one wife, Anna (the strip below her Eltern lines to the block rule lay outside "
    "the region - registrar's eye: blank), and do NOT carry the 1777 baptism's 'Agnes nata Heinlein' (E0060/E0061). (That the index lists only "
    "one Kaspar household is update_31aug_2's finding, not this sheet's.) So a further record gives the reading this conflict's resolution "
    "adopted (one man, one wife, Anna) - but " + GENRE + ", so it is not independent of the parish books. It does not explain the 1777 entry, "
    "whose two-family read (update_30sep) split on the mother's given name (and on the father's surname initial). THE SURNAME IS NOT AGREED: "
    "cowork-fable reads 'Brückner' for Kaspar and Peter (through an ink blot it names on Kaspar's line); cowork-opus leaves the middle letters "
    "unresolved, naming n or ck and a possible doubling bar over n. That is the Brünner/Brückner confusion this record already warns about, and "
    "this book holds a real Brückner household (media/223). No surname is claimed from this sheet. NOTHING ON THE CHART CHANGES.")
C["C041"] = (
    "30 SEP (session 294d68b4, scratch/_s0930b): A DIFFERENT SHEET FROM THE ONE update_20sep NAMED, BEARING ON THIS QUESTION AT ONE REMOVE. "
    "update_20sep named Peter Bruenner's OWN household sheet, which would state his wife directly; that sheet is still not located (E0104). What "
    "was read is the household sheet of a [K/C]aspar identified with ahn 330 by content (C035 update_30sep_2; its surname cell is not agreed "
    "between the families - fable reads Brückner): media/395 p.124 upper block, reading FB395-upper-hv, whose Eltern sub-entry names his parents: "
    "'Peter' {opus: B[i/r/u][?][?]ner | fable: Brückner} and 'Margaretha Scha[ff/ſſ/ſf]ner' (the index's 'Marg. SCHAFFNER' that update_20sep "
    "flagged), followed on its own line by a parenthetical the families do NOT agree on: fable '(Stä[b/d]lein)-'; opus '([St/M/N?]ablein[?])', "
    "which it calls 'probably a place name' and declines to resolve. Neither family read the u of the 1751 register's 'Stäublein'; any match is in "
    "shape (fable's Stä-?-lein; opus's first letter could be St, M or N), not letter for letter. What the parenthetical is - a place name (opus's suggestion), a maiden name, a correction, an alias "
    "- is not read and not claimed. BEARING, CONDITIONAL: IF it is a surname of the Stäublein type (fable's St-ä; opus's first option St), the compiler set the Schäffer-type and the Stäublein-type names "
    "against one mother of Kaspar - consistent with position 1 (one woman). It does not answer position 3, which update_20sep favours: a compiler "
    "working from the registers could have made the same one-Petrus assumption the 20 Sep review rejected, joining the wives of two men named "
    "Petrus. Position 2 stays dead on update_20sep's ground (Kaspar born eight months after the 1751 marriage). IF it is a place, it bears on "
    "neither. The status stands.")

SOURCE_VERIFIED = (
    "READ 30 Sep 2026 by the two required reader families, blind, every control passed - twelve targets covering both household blocks of p.124 "
    "and their children on p.125: readings FB395-lower-hv, -lower-cop, -lower-hm (read in session ffeda0d2), and FB395-lower-kids-names, "
    "-lower-kids-birth, -lower-kids-cop, -upper-hv, -upper-cop, -upper-hm, -upper-kids-names, -upper-kids-birth, -upper-kids-cop (read in session "
    "294d68b4); all twelve registered in session 294d68b4. Several cells are SPLIT, DIVERGENT or UNRESOLVED between the families (each reading's "
    "note). NOT asked: the Haus-Nro. column, the upper Hausvater's and both Hausmutters' Alter cells, the children's Tod columns and the Bemerkungen "
    "column. Evidence banked on C019, C020, C031, C034, C035 and C041; nothing on the chart changed. Registered 30 Sep 2026 (session ffeda0d2) "
    "before any read.")
CAPTION_APPEND = (" UPDATE 30 Sep 2026 (session 294d68b4): read since capture - see verified_against_image and readings FB395-*; the sentences "
                  "above saying nothing is read and p.124 was never transcribed describe the state at capture.")
TRANSCRIPTION = (
    "Two-family blind reads, 30 Sep 2026; brackets carry every alternative either family gave, and {opus: [its reading] | fable: [its reading]} gives both where "
    "they do not share a form (full notes in the FB395-* readings). "
    "p.124 UPPER block - Hausvater: {upper-hv} || Copulations-Zeit: {upper-cop} || Hausmutter: {upper-hm}. "
    "p.125 its children - Name: {upper-kids-names} || Geburt: {upper-kids-birth} || Copulation: {upper-kids-cop}. "
    "p.124 LOWER block - Hausvater: {lower-hv} || Copulations-Zeit: {lower-cop} || Hausmutter: {lower-hm}. "
    "p.125 its children - Name: {lower-kids-names} || Geburt: {lower-kids-birth} || Copulation: {lower-kids-cop}.")
tx = {r["reading_id"].replace("FB395-", ""): r["text_read"] for r in R}
TRANSCRIPTION = TRANSCRIPTION.replace("{opus: [its reading] | fable: [its reading]}", "<<OF>>")
TRANSCRIPTION = TRANSCRIPTION.format(**tx).replace("<<OF>>", "{opus: [its reading] | fable: [its reading]}")
out = {"_what": VOCAB, "readings": R, "conflict_updates": C,
       "source": {"verified_against_image": SOURCE_VERIFIED, "caption_append": CAPTION_APPEND, "transcription": TRANSCRIPTION}}
json.dump(out, open("scratch/_s0930b/drafts_v4.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(R), "readings;", list(C), "conflicts")
