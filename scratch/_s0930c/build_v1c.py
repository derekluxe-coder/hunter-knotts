"""Session s0930c: the `exhausted` blocks (publish.py Check T) for the MR396 readings -> merged into drafts_v1.json.
Each field states what was ACTUALLY searched in this batch; comparisons between readings are labelled as such."""
import json

D = json.load(open("scratch/_s0930c/drafts_v1.json", encoding="utf-8"))
NOTREAD = ("frames 07_0026 and 07_0028 (the neighbouring spreads, same register) were fetched for navigation only and "
           "are neither registered nor read")
X = {
 "MR396-head-l": {
  "same_hand_search": "The facing head, p.106 (MR396-head-r), same scribe, was read in the same batch. No other head of "
                      "this register's marriage section was read: " + NOTREAD + ".",
  "second_instance": "The page number: the index p.99 gives this page's lines the folio 105 (IX226-b3, lines 16-18 and 20, "
                     "agreed) and the facing page reads [1/i]06. The unresolved last word of column 7 is not repeated on "
                     "this page.",
  "independent_route": "Nothing recorded from this page turns on either hedge: the page is fixed by the index folio and "
                       "the facing 106; the entries read in column 7 say 'ſine diſpenſ.' and 'ſine diſp.' (MR396-g-b, "
                       "MR396-e2-date), and the heading's last word would not change any finding recorded here."},
 "MR396-head-r": {
  "same_hand_search": "The facing head, p.105 (MR396-head-l), same scribe, read in the same batch; no other head read ("
                      + NOTREAD + ").",
  "second_instance": "'Sponsæ' stands twice in this row (columns 1 and 3) and each family read it the same way both times "
                     "(fable æ; opus e/æ).",
  "independent_route": "Nothing turns on these hedges: that column 3 holds the bride's parents rests on 'pater et / mater', "
                       "agreed by both families; column 6's heading is not used by any finding."},
 "MR396-year": {
  "same_hand_search": "The scribe's figure 1 elsewhere on this page, as the readers describe it in MR396-e2-date (fable: "
                      "'each 1 carries a small tick or dot above it'; opus: 'an i-shaped 1', the second 1 'also dotted'), "
                      "matches fable's description of this third digit ('a small ink mark just above it'). This compares "
                      "the readers' descriptions; it is not a new read.",
  "second_instance": "The year of these entries is written again, by a different hand, in the index p.99: '105 | 1814' on "
                     "lines 16, 17 and 18 (IX226-b3), agreed and firm by both families.",
  "independent_route": "The index p.99 (media/226, IX226-b3) answers the year without this digit: 1814 for folio 105, "
                       "agreed. The last digit, 4, is agreed on this heading itself."},
 "MR396-g-a": {
  "same_hand_search": "This scribe writes the same place in three other cells read: the bride's locus column of this entry "
                      "(MR396-b-b: 'in H[u/a]mpr[e/a]chts / hauſen.', fable firm 'Humprechts'), the first witness's line "
                      "(MR396-b-b: 'in H[u/a]mpr[e/a]chtsh'), and entry 2's status (MR396-e2-b-a: 'in Hum- / "
                      "prechtshau[ſ/ß/s/e]n', 'Hum-' read by both). This compares readings; it does not re-read this cell.",
  "second_instance": "Yes - the same place three more times in the cells read, as above; the groom's surname again in his "
                     "father's (MR396-g-par, 'Brünne[r?]').",
  "independent_route": "The index p.99 is the Humprechtshausen section of the marriage index (media/226's caption) and "
                       "lists this couple (IX226-b3 line 18). Nothing recorded turns on the letters of the place cell."},
 "MR396-g-par": {
  "same_hand_search": "MADE IN THIS BATCH: the same scribe's writing, on the same page eight months earlier, of a Caspar "
                      "Brünner couple - entry 2's bride's-parents cell (MR396-e2-b-par) - was read blind by both families: "
                      "'Caſpar / Brünner et / Anna n. Bä[nn/nu/um], / lein', with 'Anna' agreed and unhedged. That entry "
                      "2's couple is entry 8's is the registrar's identification, not a reading, so it does NOT supply this "
                      "cell's given name. NOT YET SEARCHED: the other six entries of this spread (unread) for this "
                      "scribe's capital A and other '-na' given names; " + NOTREAD + ".",
  "second_instance": "Within entry 8 the groom's mother is named once. The maiden surname's shape recurs in this document "
                     "in entry 2's cell (Bä[nn/nu/um]-lein, MR396-e2-b-par) and, in another hand, in the index p.99 "
                     "(B[ä/a/e]unlein / Bäu[n/m]lein on lines 13, 16, 17 and 25; IX226-b2, -b3, -b4).",
  "independent_route": "Jacob Brünner's own baptism - born Dec 178[7/9] by the family book (FB395-lower-hv; "
                       "FB395-upper-kids-birth) - in the Mechenried baptism register (vol. 03160) names his mother "
                       "directly; not yet logged as a route. Separately, 'pp. mm.' is answered without the abbreviation "
                       "by the Mechenried death register: a burial of a Caspar or an Anna Brünner between Nov 1813 and "
                       "July 1814 (C031 update_30sep_2)."},
 "MR396-g-b": {
  "same_hand_search": "The place on line 2 of the locus cell: this scribe writes 'Humprechtshausen' in three other cells "
                      "read (MR396-g-a, MR396-b-b, MR396-e2-b-a), which bears on opus's '[H/G]umprechts' against fable's "
                      "'[H/G]lan[z/y]wahl[s/b]' without settling it. 'Haßfu[r/t]' on line 1 has no other instance in the "
                      "cells read. The solutus word: the bride's column of this entry reads 'ſo[l/b][u/e]t.' (MR396-b-b).",
  "second_instance": "The date formula 'd[.] [day] / ſine diſp[enſ].' recurs in entry 2 (MR396-e2-date: 'd 23 Nov[./:] "
                     "1813 / ſin[e/c] diſp.'), read the same way.",
  "independent_route": "Nothing recorded turns on the solutus ending or the locus cell: the groom's status and place are "
                       "read in MR396-g-a, and this reading's date column is agreed."},
 "MR396-b-a": {
  "same_hand_search": "The bride's place is written again by this scribe in her locus column of the same entry "
                      "(MR396-b-b: 'in H[u/a]mpr[e/a]chts / hauſen.', fable firm) - bearing on opus's 'hausen' against "
                      "fable's 'Zwei[ſſ/ß]en' on line 3 without settling it. A daughter's status in this hand: entry 2's "
                      "'Bauern- / tochter' (MR396-e2-b-a) - a comparison for fable's '-stochter'. Comparisons of readings, "
                      "not new reads.",
  "second_instance": "'Schmitt' in this hand: the first witness 'Johann Schmitt' (MR396-b-b, agreed) and her father "
                     "'Joh. Schmi[tt/dt]' (MR396-b-par).",
  "independent_route": "Her surname is also given by the index p.99 line 18 ('Schmitt', IX226-b3, agreed) and the family "
                       "book's lower Hausmutter (FB395-lower-hm); her place by MR396-b-b. Nothing recorded turns on the "
                       "status cell."},
 "MR396-b-par": {
  "same_hand_search": "'n.' before a maiden surname in this hand: three other cells read have it, each read 'n.' by both "
                      "families (MR396-b-a 'n. Schmit', MR396-g-par 'n. B', MR396-e2-b-par 'Anna n. Bä'); fable's 'n.' "
                      "here matches that pattern and opus's 'v.' does not - a comparison of readings, not a re-read. "
                      "'Schmitt' in this hand: the first witness (MR396-b-b, agreed).",
  "second_instance": "The father's surname recurs as the first witness, 'Johann Schmitt incola in H[u/a]mpr[e/a]chtsh' "
                     "(MR396-b-b); whether the same man is not stated.",
  "independent_route": "The family book's lower Hausmutter's Eltern (FB395-lower-hm: 'Johann Sch[m]i[tt/dt/ll] / Marg. "
                       "Gl[ü/ö/u]cker[t/d]') name the same pair; the bride's own baptism would name them again."},
 "MR396-b-b": {
  "same_hand_search": "'Brünner' in this hand: MR396-g-a 'Br[ü/u]nner', MR396-g-par 'Brünne[r?]', MR396-e2-b-par "
                      "'Brünner' (fable firm) - every one read with n-n, none with m-m.",
  "second_instance": "'Leonard' occurs in no other cell read; 'Humprechtshausen' and 'Schmitt' recur as above.",
  "independent_route": "Nothing recorded turns on the witness's surname middle or on the adsistens cell. Who this Leonard "
                       "is, is not stated: the family book's upper child 2 'Leonard' (1780; FB395-upper-kids-names) is a "
                       "lead, not a finding."},
 "MR396-e2-date": {
  "same_hand_search": "The opening 'd' and 'ſine' recur in entry 8's date cell (MR396-g-b: 'd[.] 6ten July / ſine "
                      "diſpenſ.'), read the same way.",
  "second_instance": "As above - the same formula in entry 8.",
  "independent_route": "Nothing turns on either hedge: 23 Nov 1813 is agreed, and the index p.99 gives this couple 105 | "
                       "1813 (IX226-b3 line 20)."},
 "MR396-e2-b-a": {
  "same_hand_search": "'n.' before a maiden surname in this hand: read 'n.' by both families in MR396-b-a, MR396-g-par and "
                      "MR396-e2-b-par; opus's leaning 'v.' here stands against that pattern (a comparison of readings). "
                      "'Brünner' in this hand: MR396-e2-b-par (fable firm).",
  "second_instance": "Her surname recurs as her father's in MR396-e2-b-par ('Caſpar / Brünner').",
  "independent_route": "The index p.99 line 20 ('Böhm Con[r/z]ad cum Margaretha Brünner | 105 | 1813', IX226-b3) names "
                       "her; the family book's upper child 3 'Margaretha' (FB395-upper-kids-names) is identified with her "
                       "by content (C035 update_30sep_3)."},
 "MR396-e2-b-par": {
  "same_hand_search": "Entry 8's parents' cell, same scribe, same page (MR396-g-par): 'Caſpar Brünne[r?] / et [given name "
                      "unread] n. B[ä/ö][u/n][n/m]- / lein' - the maiden surname is hedged there too.",
  "second_instance": "The maiden surname in another hand: the index p.99 (B[ä/a/e]unlein / Bäu[n/m]lein, lines 13, 16, 17 "
                     "and 25); in the 1776 marriage, 'Anna Bäuleinin' (E0096) and 'Bäumlein' (E0098), a different scribe.",
  "independent_route": "For the chart's ahn 331 the maiden surname is given by the 1776 marriage (E0096, E0098); nothing "
                       "recorded in this batch turns on nn / nu / um."},
}
ids = {r["reading_id"] for r in D["readings"]}
assert set(X) <= ids, set(X) - ids
for r in D["readings"]:
    if r["reading_id"] in X:
        r["exhausted"] = X[r["reading_id"]]
json.dump(D, open("scratch/_s0930c/drafts_v1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("exhausted blocks added:", len(X))
