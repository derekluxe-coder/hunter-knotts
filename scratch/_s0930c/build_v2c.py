"""Session s0930c: v2 `exhausted` blocks (publish.py Check T) for the MR396 readings, after review round 1.
Each field states what was ACTUALLY searched; comparisons of readings are labelled; hand identity is the registrar's
eye; identifications are never written as identities; no unread value is supplied."""
import json

D = json.load(open("scratch/_s0930c/drafts_v2.json", encoding="utf-8"))
NOTREAD = ("frames 07_0025, 07_0026, 07_0028, 07_0029 and 07_0030 of the same register were fetched for navigation "
           "only and are neither registered nor read")
EYE = " (that one hand wrote both is the registrar's eye)"
X = {
 "MR396-head-l": {
  "same_hand_search": "The facing head, p.106 (MR396-head-r), was read in the same batch" + EYE + ". No other head of "
                      "this register's marriage section was read: " + NOTREAD + ".",
  "second_instance": "The page number: the index p.99 gives the lines identified with this page the folio 105 "
                     "(IX226-b3, lines 16-18 and 20, agreed) and the facing page reads [1/i]06. The unresolved last "
                     "word of column 7 is not repeated on this page.",
  "independent_route": "Nothing recorded from this page turns on either hedge: the page is fixed by the facing 106 and "
                       "the index folio; the entries read in column 7 say 'ſine diſpenſ[.]' (MR396-g-b) and 'ſin[e/c] "
                       "diſp.' (MR396-e2-date), and the heading's last word would not change any finding recorded here."},
 "MR396-head-r": {
  "same_hand_search": "The facing head, p.105 (MR396-head-l), read in the same batch" + EYE + "; no other head read ("
                      + NOTREAD + ").",
  "second_instance": "'Sponsæ' stands twice in this row (columns 1 and 3) and each family read it the same way both "
                     "times (fable æ; opus e/æ).",
  "independent_route": "Nothing turns on these hedges: that column 3 holds the bride's parents rests on 'pater et / "
                       "mater', agreed by both families; column 6's heading is used by no finding except to say it is "
                       "not a dispensation column."},
 "MR396-year": {
  "same_hand_search": "The figure 1 elsewhere on this page, as the readers describe it in MR396-e2-date (fable: 'each "
                      "1 carries a small tick or dot above it'; opus: the first '1' 'has a dot above it, in the style of "
                      "an i-shaped 1', the second 1 'also dotted'), matches fable's description of this third digit ('a "
                      "small ink mark just above it') - a comparison of the readers' descriptions, not a new read; that "
                      "one hand wrote both is the registrar's eye.",
  "second_instance": "The year is written again by the index p.99, a different volume (03161): '105 | 1814' on lines "
                     "16, 17 and 18 (IX226-b3), agreed and firm by both families - lines identified with this page by "
                     "folio and names. Not yet searched: the date cells of entries 3 to 10 below this heading, which by a "
                     "reviewer's look appear to write the year in full.",
  "independent_route": "Two routes answer the year without this digit: the index p.99 line 18 (media/226, IX226-b3: "
                       "1814, agreed; a compiled finding aid, not independent of the register for the year), and a "
                       "two-family read of one of entries 3 to 10's date cells on this page (owed). The last digit, 4, "
                       "is agreed on this heading itself."},
 "MR396-g-a": {
  "same_hand_search": "The same place in cells read elsewhere on this spread" + EYE + ": the bride's locus column of "
                      "this entry (MR396-b-b: 'in H[u/a]mpr[e/a]cht[s] / hauſen[.]', fable firm 'Humprechts') and entry "
                      "2's status (MR396-e2-b-a: 'in Hum- / {opus: prechtshau[ß/s] | fable: prechtshaus[ſ/e]n.}', 'Hum-' "
                      "read by both). A comparison of readings; it does not re-read this cell.",
  "second_instance": "Yes - the place twice within this cell group (column 1 and the status column) and in the cells "
                     "above; the groom's surname again in his father's (MR396-g-par, 'Brünne[r?]').",
  "independent_route": "The index p.99 is the Humprechtshausen section of the marriage index (media/226's caption) and "
                       "lists at line 18 a couple of these names (IX226-b3) - the registrar's identification with this "
                       "entry. Nothing recorded turns on the letters of the place cell."},
 "MR396-g-par": {
  "same_hand_search": "MADE IN A FOLLOW-UP DISPATCH THIS SESSION (runs r0662-r0663_20260930_0913xx): entry 2's "
                      "bride's-parents cell on the same page (MR396-e2-b-par), which by the registrar's eye is the same "
                      "hand writing a Caspar Brünner couple about seven and a half months earlier, was read blind by both "
                      "families: 'Caſpar / Brü[nn/nm]er et / Anna n. Bä[nn/nu/um], / lein', 'Anna' agreed and unhedged. "
                      "That entry 2's couple is entry 11's is the registrar's identification, not a reading, so it does "
                      "NOT supply this cell's run; and by the registrar's comparison of the readers' stroke descriptions "
                      "(not a read), the run here ('etlitrna' / 'ettitrna' / 'et Utrina' / 'et [?]trina') is not the "
                      "shape of 'Anna' (C031 update_30sep_2, tension 1). NOT YET SEARCHED: the other nine entries of "
                      "this spread (unread) for this hand's capital letters and other given names ending -na; "
                      + NOTREAD + ".",
  "second_instance": "Within entry 11 the groom's mother is named once. The maiden surname's shape recurs in this "
                     "document in entry 2's cell ('Bä[nn/nu/um], / lein', MR396-e2-b-par) and, in another volume's "
                     "hand, in the index p.99: 'B[ä/a/rä]unlein' (line 13, IX226-b2), 'B[ä/e/a]unlein' (lines 16 and 17, "
                     "IX226-b3), '{opus: Bäunlein / Baünlein | fable: Bäu[n/m]lein}' (line 25, IX226-b4).",
  "independent_route": "A baptism of the family book's Joh. Jacob (FB395-upper-kids-birth: '178[7/9] | De[c/r/z] | 17'; "
                       "FB395-lower-hv: '1787 | De[c/r][.] | 1[7][.]'), if found in the Mechenried baptism register "
                       "(vol. 03160), would name his mother - not yet located, not yet logged as a route. Separately, "
                       "IF 'pp. mm.' marks the dead (the registrar's interpretation, C031 update_30sep_2), a burial of a "
                       "Caspar Brünner, or of a Brünner wife née B-lein, before 6 July 1814 in the Mechenried death "
                       "register would test it without the abbreviation."},
 "MR396-g-b": {
  "same_hand_search": "The place on line 2 of the locus cell: the two cells read elsewhere on this spread that give "
                      "the place" + EYE + " are MR396-b-b ('in H[u/a]mpr[e/a]cht[s] / hauſen[.]', fable firm "
                      "'Humprechts') and MR396-e2-b-a ('in Hum- / prechtshau'); MR396-g-a's own place is read {opus: "
                      "H[u/e/n]mprechts | fable: Ha[n/m]prachts}. That bears on opus's '[H/G]umprechts' against fable's "
                      "'[H/G]lan[z/y]wahl[s/b]' without settling it. 'Haßfu[r/t]' on line 1 has no other instance in the "
                      "cells read. The solutus word: the bride's column of this entry reads {opus: [ſ/f]ol[u/e/b][?]t. | "
                      "fable: ſo[l/b]ut .} (MR396-b-b).",
  "second_instance": "The date formula recurs in entry 2 (MR396-e2-date: '[d/ð/stroke] 23 Nov[./:] 1813 / ſin[e/c] "
                     "diſp.'), where both families hedge the opening d and the last letter of ſine.",
  "independent_route": "Nothing recorded turns on the solutus ending or the locus cell: the groom's status and place "
                       "are read in MR396-g-a, and this reading's '6ten July' is agreed."},
 "MR396-b-a": {
  "same_hand_search": "The bride's place is written again in her locus column of the same entry (MR396-b-b: 'in "
                      "H[u/a]mpr[e/a]cht[s] / hauſen[.]', fable firm)" + EYE + " - bearing on opus's 'hausen' against "
                      "fable's 'Zwei[ſſ/ß/f]en' on line 3 without settling it. A daughter's status on this spread: entry "
                      "2's 'Bauern[-/s?] / tochter' (MR396-e2-b-a) - a comparison for fable's '-stochter'. Comparisons of "
                      "readings, not new reads.",
  "second_instance": "'Schmitt' on this spread: the first witness 'Johann Schmitt' (MR396-b-b, agreed) and the bride's "
                     "father 'Joh. Schmi[tt/dt]' (MR396-b-par).",
  "independent_route": "The index p.99 line 18 lists a 'Margaretha Schmitt' (IX226-b3, agreed) and the family book's "
                       "lower Hausmutter is 'Margaretha Sch[m]i[tt/dt/ll]' (FB395-lower-hm) - both identified with this "
                       "bride by content, not read identities; her place is read in MR396-b-b. Nothing recorded turns "
                       "on the status cell."},
 "MR396-b-par": {
  "same_hand_search": "'n.' before a maiden surname on this spread: four other cells read carry the abbreviation - "
                      "read 'n.' by both families in MR396-b-a, MR396-g-par and MR396-e2-b-par; in MR396-e2-b-a fable "
                      "reads n. firm and opus [v/n], leaning v. Opus's firm 'v.' here is the only firm v. (a comparison "
                      "of readings, not a re-read). 'Schmitt': the first witness (MR396-b-b, agreed). The token after "
                      "the bride's father ({opus: pa[?]. | fable: pm.}) is compared in C031 update_30sep_2 with entry "
                      "11's '[pp/ppr/jp]. [mm/nn].' after the groom's parents - a comparison, not a read.",
  "second_instance": "The father's surname recurs as the first witness, 'Johann Schmitt incola / in "
                     "H[u/a]mpr[e/a]cht[s]h[au?]' (MR396-b-b); whether the same man is not stated.",
  "independent_route": "The family book's lower Hausmutter's Eltern (FB395-lower-hm: 'Johann Sch[m]i[tt/dt/ll] / Marg. "
                       "Gl[ü/ö/u]cker[t/d][s/in?]') give the same names; whether the same pair is not stated (an "
                       "identification by content). The bride's own baptism, if found, would name her parents again."},
 "MR396-b-b": {
  "same_hand_search": "'Brünner' on this spread" + EYE + ": MR396-g-a 'Br[ü/u]nner', MR396-g-par 'Brünne[r?]', "
                      "MR396-e2-b-par 'Brü[nn/nm]er' - every primary reading n-n; opus hedges n+m in MR396-e2-b-par.",
  "second_instance": "'Leonard' occurs in no other cell read; 'Humprechtshausen' and 'Schmitt' recur as above.",
  "independent_route": "Nothing recorded turns on the witness's surname or on the adsistens cell. Who this Leonard is "
                       "is not stated: the family book's upper child 2 'Leonard' (FB395-upper-kids-names; born '1780 | "
                       "Jan. | 22', FB395-upper-kids-birth) is a lead, not a finding."},
 "MR396-e2-date": {
  "same_hand_search": "The formula recurs in entry 11's date cell (MR396-g-b: '{opus: d[.] | fable: d[n/z/.]} 6ten "
                      "July / ſine diſpenſ[.]'), where ſine is unhedged by both and the d carries fable's [dn/dz/d.].",
  "second_instance": "As above - the same formula in entry 11.",
  "independent_route": "Nothing turns on either hedge: 23 Nov 1813 is agreed; the index p.99 line 20 lists a "
                       "'Margaretha Br[ü/u]nner' (groom 'Böhm Con[r/z]ad') at 105 | 1813 (IX226-b3) - the registrar's "
                       "identification with this entry, whose groom cell was not read."},
 "MR396-e2-b-a": {
  "same_hand_search": "'n.' before a maiden surname on this spread: read 'n.' by both families in MR396-b-a, "
                      "MR396-g-par and MR396-e2-b-par; in MR396-b-par the families SPLIT (opus v. firm, fable n.). "
                      "Opus's leaning 'v.' here stands against the three agreed cells (a comparison of readings). "
                      "'Brünner': MR396-e2-b-par 'Brü[nn/nm]er' (fable firm).",
  "second_instance": "Her surname recurs as her father's in MR396-e2-b-par ('Caſpar / Brü[nn/nm]er').",
  "independent_route": "The index p.99 line 20 lists a 'Margaretha Br[ü/u]nner' at 105 | 1813 (IX226-b3), and the family "
                       "book's upper child 3 'Margaretha' (FB395-upper-kids-names) married '181[3/2/0/9] | Nov | 23' "
                       "(FB395-upper-kids-cop) - both identified with this bride by content (C035 update_30sep_3), not "
                       "read identities."},
 "MR396-e2-b-par": {
  "same_hand_search": "Entry 11's parents' cell on the same page (MR396-g-par" + EYE + "): 'Caſpar Brünne[r?] / [run "
                      "UNRESOLVED by both families] n. B[ä/ö][u/n][n/m] / lein' - the maiden surname is hedged there "
                      "too.",
  "second_instance": "The maiden surname in other hands: the index p.99 ('B[ä/a/rä]unlein' line 13; 'B[ä/e/a]unlein' "
                     "lines 16, 17; '{opus: Bäunlein / Baünlein | fable: Bäu[n/m]lein}' line 25); and earlier register "
                     "entries naming a Caspar Brünner's wife: 'Anna Bäuleinin' (E0096, 1776), 'Anna nata Beumleinin' "
                     "(E0070, 1780), 'Annae natae B[eu]lleinin' (E0065/E0069, 1801).",
  "independent_route": "IF this Anna is the chart's ahn 331 (an identification, not a read identity), her maiden "
                       "surname is given by the 1776 marriage (E0096, E0098); nothing recorded in this batch turns on nn "
                       "/ nu / um."},
}
ids = {r["reading_id"] for r in D["readings"]}
assert set(X) == {i for i in ids if i.startswith("MR396")}, set(X) ^ {i for i in ids if i.startswith("MR396")}
for r in D["readings"]:
    if r["reading_id"] in X:
        r["exhausted"] = X[r["reading_id"]]
json.dump(D, open("scratch/_s0930c/drafts_v2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("v2 exhausted blocks:", len(X))
