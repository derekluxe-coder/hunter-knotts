"""Session s0930c (61a66725): drafts v2 = v1 + every blocker and fix of review round 1
(scratch/_s0930c/review_results_r1.json; 4 reviewers in isolated worktrees). Readings part.
Every bracket is a reader's; anything not said by a reader is attributed. No eye tiebreak anywhere."""
import json

OP = ("operator notes to session 61a66725 on 30 Sep 2026 (an operator's instructions, not Derek's words): "
      "'No public deploy, credits, tree expansion. One registrar; isolated worktree readers.'")

# verbatim the FB395 registered vocabulary, plus one named attribution this batch also uses
WHAT = ("Verdict vocabulary (v2, as registered 30 Sep for FB395-*): AGREE = same reading and NEITHER family hedged, in "
        "its final line or its prose; CONSISTENT = one family firm, the other hedged with that reading among its "
        "alternatives (one witness, not agreement - stays bracketed); BOTH-HEDGED = both families hedged (shared and "
        "differing alternatives listed; stays bracketed); DIVERGENT = one family firm, the other hedged WITHOUT that "
        "reading among its alternatives; SPLIT = two firm readings differ; UNRESOLVED = at least one family declines to "
        "read it. text_read brackets every alternative either family gave. Anything not said by a reader is attributed: "
        "'registrar's eye' or 'reviewer's look' - neither is a vote. A prose hedge that names no alternative (e.g. 'fairly "
        "sure', 'fair confidence') is quoted in the verdict and adds no bracket; it does not by itself change a label. "
        "This batch also attributes 'registrar's layout' (where a column, line or entry begins and ends) and "
        "'registrar's count' - neither is a vote. That one hand wrote the cells of media/396 is the registrar's eye, not "
        "a reader's statement. No eye tiebreak was applied: the registrar had seen both answers and the chart.")

R = []
def rd(rid, target, text_read, desc, verdicts):
    R.append({"reading_id": rid, "target": target, "text_read": text_read, "desc": desc, "verdicts": verdicts})

# ---------------- media/226, the marriage index p.99 (Humprechtshausen, letter B) ----------------
IXD = ("Mechenried marriage index (Registerband 03161) p.99, Humprechtshausen letter B, columns spouses | folio | "
       "year. Read in full this session by the two required families as the finding aid for route RT0046; no reading of "
       "this page was registered before - N010 (30 Aug 2026) records it as 'read in full' in a search for a Caspar "
       "Brünner marriage, with no reading id and no transcription. Lines are numbered 1-27 as in media/226's "
       "transcription (10 and 21 are interlinear). ")
rd("IX226-b1", "ix226-b1",
   "Buhl[h/k]eller Johann cum Elisabetha Heinisc[h/k] | 69 | 1799 / Baunach Valentin cum M. Catharina Gerhard | 69 | "
   "1799 / Brückner Georg cum Anna Schmitt[.] | 70 | 180[1/0] / Buhl[h/k]eller Caspar cum Catharina Klöf[f]el | 72 | "
   "180[1/0] / Buhl[h/k]eller Bernard cum M. Barbara {opus: Tri[ß/fs/ss]in | fable: [T/F]ri[f/s]e[?]r, surname "
   "unresolved (prose: 'possibly Tritscher/Fritsch-like but I will not force it')} | 72 | 1802 / Brückner Joh. Georg "
   "cum Barbara He[u/ss]ler | 73 | 1802 / Baunach Caspar[:/.] cum Catharina Brünner | 74 | 1802 / [line 8 cut by the "
   "lower edge: {opus: entry and numbers unreadable, col. 2 'might start 18[?]' | fable: B[?] ... Ca[?] ... "
   "Catharina[?] ... 180[2?]}]",
   IXD + "Band 1 of 4: lines 1-7 and the top of line 8.",
   {"lines 1-2": "AGREE except Buhl[h/k]eller and Heinisc[h/k]: CONSISTENT (opus hedges h/k; fable firm h)",
    "line 3 year / line 4 year": "BOTH-HEDGED: opus 180[1/0] 'last digit looks overwritten'; fable 180[1?] 'smudged; reads as 1' - shared 1",
    "line 4 Klöffel": "CONSISTENT (opus firm; fable Klöf[f?]el)",
    "line 5 bride's surname": "UNRESOLVED (fable: 'surname unresolved ... possibly Tritscher/Fritsch-like but I will not force it'; opus Tri[ß/fs/ss]in)",
    "line 6 Heuler": "CONSISTENT (opus firm; fable He[u/ss]ler)",
    "line 7": "AGREE (punctuation after Caspar: opus ':', fable '.')",
    "line 8": "UNRESOLVED (cut by the band edge; read in full in IX226-b2)",
    "marks": "opus reports a small 'h'/'d'-like mark above the first capital of almost every line, unresolved and not transcribed"})
rd("IX226-b2", "ix226-b2",
   "[top line cut] / Baunach Caspar[.] cum Catharina Brünner | 74 | 1802 / Brückner Johann cum Catharina [T/F]üchert | "
   "76 | 1803 / Brückner Georg cum Elisabetha {opus: Kläffel | fable: Klöffel[?] [ff/ſſ/ß]} | 78 | 1804 / (interlinear, "
   "smaller) Brückner Georg cum Elisabetha {opus: Kläffel | fable: Klöffel[?] [ff/ſſ/ß]} | 79 | 1804 / Blum Andreas cum "
   "Eva Xstina (an X-form abbreviation, as written by both; opus expands it 'Christina' in its line) {opus: [N/V]eidhard "
   "| fable: Neukar[?]d [Neukard/Neukam]} | 83 | 1805 / Brückner Andreas cum Anna {opus: Schir[a/n] | fable: Sch[?]n[?] "
   "[Schön/Schirn/Schin]} | 85 (opus: 85[?], 'a small extra stroke after the 5') | 1805 / B[ä/a/rä]unlein Michael cum "
   "Eva Margaretha Greuling | 87 | 1807 / Bauer Caspar cum Anna Maria {opus: Geh[l/lr]ing | fable: Geh[?][h/b]ling} | "
   "91 | 1808 / [line 15 cut by the lower edge: {opus: Bauer Michael c[um] | [cut] | 18[?][?] | fable: Bayer Michael "
   "c[cut] Anna Ma[?] | 9[?] | 18[?]}]",
   IXD + "Band 2 of 4: lines 7-14 (10 is the interlinear one) and the top of line 15.",
   {"line 7": "AGREE (read also in IX226-b1); opus's prose hedge on the groom's surname quoted: '\"Baunach\" is the best reading of the letter shapes, but I'm not certain of it'",
    "line 8 bride's surname": "BOTH-HEDGED: opus [T/F]üchert; fable T[?][T/F]üchert - shared -üchert",
    "lines 9 and 10, bride's surname": "DIVERGENT: opus Kläffel (firm); fable Klöffel[?] [ff/ſſ/ß]",
    "line 10 (interlinear)": "AGREE that it repeats line 9's names with folio 79 (fable: 'duplicates the Georg Brückner entry with different page number 79')",
    "line 11": "the X-form abbreviation AGREE as written (opus: 'a cross-shaped Chr sign followed by \"stina\"'; fable: 'Xstina ... transcribed as written'); bride's surname BOTH-HEDGED, no shared form: opus [N/V]eidhard; fable Neukar[?]d [Neukard/Neukam]",
    "line 12 bride's surname": "BOTH-HEDGED, shared Schirn: opus Schir[a/n]; fable Sch[?]n[?] [Schön/Schirn/Schin]",
    "line 12 folio": "CONSISTENT: fable 85 (firm); opus 85[?] ('a small extra stroke after the 5')",
    "line 13": "BOTH-HEDGED: opus B[ä/a/rä]unlein; fable Bäunlein[?][ä/a] - shared ä, a",
    "line 14 bride's surname": "BOTH-HEDGED: opus Geh[l/lr]ing; fable Geh[?][h/b]ling",
    "line 15 (cut)": "SPLIT on the groom's surname at the cut: opus Bauer, fable Bayer (read in full in IX226-b3)"})
rd("IX226-b3", "ix226-b3",
   "[top line cut] / Bauer Caspar cum Anna Maria {opus: Gehl[?]in[?]g (Gehling/Gehlring/Gehlrig) | fable: Gehling[?] "
   "[Gehling/Gehlin]} | 91 | 1808 / {opus: Bayer | fable: Be[?]yer [Beyer/Bayer]} Michael cum Margaretha Stephan | 101 | "
   "1812 / {opus: B[ä/e]unlein | fable: Bäunlein[?] [Bäunlein/Baunlein]} Caspar cum Eva Jacob | 105 | 1814 / {opus: "
   "B[ä/e]unlein | fable: Bäunlein[?]} Michael cum [first name under an ink blot, unresolved: opus a capital A or H then "
   "a; fable an A-like stroke] Bauer | 105 | 1814 / Br[ü/u]nner Jacob cum Margaretha Schmitt | 105 | 1814 / Br[ü/u]nner "
   "Nicolaus cum Catharina [N/V]öller | 109 | 1815 / Böhm Con[r/z]ad cum Margaretha Br[ü/u]nner | 105 | 1813 / "
   "(interlinear, struck through or overwritten) {opus: Br[?]ckner[?] Joh. Georg c. Cath[?]. [strokes] [H?]artmann[?] | "
   "fable: B[?]a[?]er [Bauer/Balser?] Joh. Georg c[?]. Cath. Ost[?] - m[?] Hartmann} | no numbers / {opus: "
   "Bu[h/l]lheller[?] | fable: Buhlheller[?] [Buhlheller/Bühlheller]} Johann cum Anna Schmitt | {opus: 111 | fable: "
   "11[?] [111/117]} | 1819 / [line 23 cut by the lower edge: {opus: B[?] Michael cum [cut] | fable: Be[?]yer Michael "
   "cum Cath[?] [cut]}]",
   IXD + "Band 3 of 4: lines 14-22 (21 is the struck interlinear one) and the top of line 23. THE LINE ROUTE RT0046 "
   "USED is line 18: 'Br[ü/u]nner Jacob cum Margaretha Schmitt | 105 | 1814' - its folio 105 and year 1814 are read "
   "identically and firmly by both families. That this line points at the entry registered as media/396 (pp.105-106, "
   "whose headings read 1813 (AGREE) and 18[1/4]4 (CONSISTENT): MR396-head-l, MR396-year) is the registrar's "
   "identification by names, folio and year, not a reading.",
   {"line 14": "bride's surname BOTH-HEDGED (opus Gehl[?]in[?]g; fable Gehling[?])",
    "line 15 groom's surname": "CONSISTENT: opus Bayer (firm); fable Be[?]yer [Beyer/Bayer]",
    "lines 16-17": "AGREE on 105 | 1814 (opus: on line 17 'the digits of 1814 are partly smudged but readable'); surname BOTH-HEDGED (opus B[ä/e]unlein; fable 'Bäunlein / Baunlein, mark above u'); line 17's bride's given name UNRESOLVED (ink blot), surname Bauer AGREE",
    "line 18 (RT0046's line)": "Jacob cum Margaretha Schmitt, 105, 1814: AGREE. Surname CONSISTENT: opus Brünner (firm); fable Brünner[?] [Brünner/Brunner]",
    "line 19": "folio 109, year 1815, Nicolaus: AGREE. Surname CONSISTENT (fable Brünner[?]). Bride's surname CONSISTENT: opus Völler (firm); fable [N/V]öller[?]",
    "line 20": "105 | 1813 and Margaretha: AGREE. Groom's given name CONSISTENT: fable Conrad (firm); opus Con[r/z]ad. Bride's surname CONSISTENT: opus Brünner; fable Brünner[?] ('umlaut versus Kurrent u-bow on \"Bäunlein\"/\"Brünner\"')",
    "line 21 (interlinear, struck)": "UNRESOLVED as a whole; both read 'Joh. Georg' and a final '-artmann'-shaped word",
    "line 22": "folio CONSISTENT: opus 111 (firm; 'written with dotted strokes'); fable 11[?] [111/117]; groom's surname BOTH-HEDGED: opus Bu[h/l]lheller[?]; fable Buhlheller[?] [Buhlheller/Bühlheller]",
    "marks": "opus transcribes small 'h°'/'d°'-like marks between the lines (above each surname) as interlinear items, unresolved; fable does not report them"})
rd("IX226-b4", "ix226-b4",
   "[line 21 cut by the upper edge, struck through or overwritten: {opus: Br[?]ckner[?] Joh. Georg c. Cath[?]. "
   "[strokes] [?]achtmann[?] (first letter W or H) | 1[?]5 (0 or 6 in the middle?) | fable: B[r?]ü[?]kner Joh. Georg "
   "cu[m] Cath. Ott[?] [m?] Hartmann | 1[?]6[?]5[?] cut}] / {opus: Buhlkeller | fable: Buhlheller} Johann cum Anna "
   "Schmi[tt/dt] | 11[1/2] | 1819 / Bauer Michael cum Catharina Brückner | 11[1/2] | 1819 / {opus: Buhlkeller | fable: "
   "Buhlheller} Caspar cum Margaretha {opus: Geßner | fable: He[ß/f]ner} | 113 | 1820 / {opus: Bäunlein / Baünlein | "
   "fable: Bäu[n/m]lein} Valentin cum M. Anna Vogel | 113 | 1820 / {opus: Buhlkeller | fable: Buhlheller} Bernard cum "
   "Elisabetha [H/K][a/e]rtl[i/u]ng | 115 | 1820 / {opus: Buhlkeller | fable: Buhlheller} Jacob cum Anna Maria Schi[?] "
   "{opus: ending unresolved ('-wrn', '-rni' or '-ern') | fable: Schi[e?]r[n?/m?]} | 63 | 1796",
   IXD + "Band 4 of 4: the struck interlinear line 21 (cut) and lines 22-27. The last line, dated 1796 with folio 63, "
   "stands out of order at the foot of the page (as media/226's caption already says).",
   {"Buhl?eller (lines 22, 24, 26, 27)": "CONSISTENT: fable Buhlheller (firm); opus Buhlkeller with 'the letter after Buhl could be k or h. I lean towards k' - h is among opus's alternatives",
    "line 22 folio": "BOTH-HEDGED: opus 111[?] 'could be 1 or 2'; fable 11[1?] [111/112]",
    "line 22 bride's surname": "CONSISTENT: opus Schmitt (firm here); fable Schmi[tt?/dt?]",
    "line 23": "folio BOTH-HEDGED: opus 111 'could be 112'; fable 11[1?] [111/112]; the bride's surname Brückner AGREE by final lines, opus's prose hedge quoted: 'In \"Brückner\", the ü and the c are not fully certain'",
    "line 24 bride's surname": "SPLIT on the initial: opus Geßner (firm); fable He[ß?/f?]ner",
    "line 25": "AGREE on Valentin, M. Anna Vogel, 113, 1820; surname BOTH-HEDGED: opus 'it could be \"Bäunlein\" or \"Baünlein\"'; fable Bäu[n?/m?]lein",
    "line 26": "BOTH-HEDGED: opus [H/K]artl[i/u]ng; fable H[a?/e?]rtl[i?/u?]ng",
    "line 27": "AGREE on Jacob, Anna Maria, 63, 1796; bride's surname ending UNRESOLVED by opus ('-wrn', '-rni' or '-ern'); fable Schi[e?]r[n?/m?]",
    "line 21 (interlinear, struck)": "UNRESOLVED (cut and struck)"})

# ---------------- media/396, the marriage register pp.105-106 ----------------
MRD = ("Mechenried marriage register (Matricula conjugatorum), vol. 03160, pp.105-106 (media/396, frame 07_0027; "
       "registered before any read, route RT0046). The spread carries eleven marriages, each running across both pages "
       "(registrar's count: two dated 1813 above the year heading, nine below it); the target is ENTRY 11, the last. ")
rd("MR396-head-l", "mr396-head-l",
   "105 {opus: 10[?5], '10.5' or '105' | fable: 105, the 5 written smaller and raised} / 1813. || Nomen ſponſi || "
   "Status / religio / domicil[.] [i/e] || ſponſi (a small mark above) / parentes[.] || utrum / ſolutus / an viduus[.] "
   "|| locus / et tempus / nativit[.] / et domic[.] || tempus benedi[-/,] / ctionis nupt. / utrum cum {opus: "
   "d[?ſſ/ſp][?] ('the word might be \"dispens…\" or \"diss…\"') | fable: di[?] ('possibly s-p-e-n-s, but I cannot confirm')} || "
   "heading across the columns: Matricula Conjuga",
   MRD + "The head of p.105: page number, year, and the column headings of the groom's page. It states what each column "
   "of the entries below means - in particular that column 4 is the groom's parents ('ſponſi parentes'). Registrar's "
   "layout: 'Conjuga' is continued on p.106 as 'torum' (MR396-head-r); opus says the word is cut by the right edge, "
   "fable that it 'ends before the right column rule'.",
   {"page number": "CONSISTENT on 105: fable firm; opus hedged ('10.5' or '105')",
    "1813.": "AGREE",
    "column headings 2-6 and 'tempus benedi- / ctionis nupt. / utrum cum'": "AGREE, except domicil: CONSISTENT (opus firm; fable domicil. / domicel. [i/e]); opus reads a small 'c' [?] above 'ſponſi', fable 'a small superscript mark above the n'",
    "last word of column 7": "UNRESOLVED by both (opus: 'the word might be \"dispens…\" or \"diss…\"'; fable: 'possibly s-p-e-n-s, but I cannot confirm')",
    "heading": "AGREE 'Matricula Conjuga'"})
rd("MR396-head-r", "mr396-head-r",
   "[1/i]06 || torum (underlined) || Nomen / Sponſ[æ/e] || ſtatus / relig[.] / domic. / [æ/a]tas. || pater et / mater "
   "/ Sponſ[æ/e] || utrum / ſoluta an / vidua || locus / et tempus / nativit[./,] (opus: 'an abbreviation flourish (it "
   "may end in \"z\" or a hooked \"t\")') || {opus: Adsi, / stent[o/es] / nupti; / arum | fable: adsi, / stens / "
   "nupti, / arum} || Teſtes.",
   MRD + "The head of p.106: page number and the column headings of the bride's page. It states that column 3 is the "
   "bride's parents ('pater et mater Sponsæ') and that column 6 is 'adsi-stens nupti-arum' (fable's hyphenation), "
   "not a dispensation column.",
   {"page number": "CONSISTENT on 106: opus firm; fable 'the first digit could be read as 1 or i with a dot above it; I read it as 106'",
    "torum": "AGREE (opus: 'looks like the end of a heading that began on the facing page')",
    "pater et mater Sponsæ": "CONSISTENT: fable Sponsæ firm; opus 'sponse' with e/æ unresolved",
    "ætas": "CONSISTENT: fable ætas firm; opus [a/æ]tas",
    "nativit": "BOTH-HEDGED on the terminal mark: opus 'an abbreviation flourish (it may end in \"z\" or a hooked \"t\")'; fable 'the ending could also be nativit, with a comma-shaped stroke'",
    "column 6": "DIVERGENT: fable 'adsi, / stens / nupti, / arum' (firm); opus 'Adsi, / stent[?o / es] / nupti; / arum'",
    "other headings": "AGREE"})
rd("MR396-year", "mr396-year",
   "18[1/4]4",
   MRD + "The year heading written between rules in p.105's left column, below the second entry (whose date cell reads "
   "1813, MR396-e2-date) and above the third. Registrar's layout (not a read): no other year heading follows on p.105, "
   "so entries 3 to 11 stand under it.",
   {"digits 1, 2 and 4": "AGREE: 1, 8, 4",
    "digit 3": "CONSISTENT: fable 1 (firm); opus [1] 'I can't fully rule out a 4. Alternatives: [1 / 4]'"})
E11 = "Entry 11 (the last on the spread; registrar's count)"
rd("MR396-g-a", "mr396-g-a",
   "{opus: H[u/e/n]mprechts- / hauſen | fable: Ha[n/m]prachts- / hauſen} | Jacob Br[ü/u]nner[,/.] | Bauer[n]ſohn / in "
   "{opus: H[u/e/n]mprechts | fable: Ha[n/m]prachts-} / hauſen | [next column cut]",
   MRD + E11 + ", groom's side: the place column, 'Nomen ſponſi' and 'Status religio domicil'.",
   {"place (twice)": "BOTH-HEDGED, no shared form of letters 2-3 or of the vowel after 'pr': opus H[u/e]mprechts (2nd letter u/e/n); fable Ha[n/m]prachts. 'hauſen' AGREE (both report the long s)",
    "Jacob": "AGREE (opus: 'J/I are the same form in this hand')",
    "Brünner": "CONSISTENT: fable 'clear umlaut dots over the ü'; opus 'a mark over the u, most likely the u-hook or an umlaut [?]'",
    "Bauernſohn": "CONSISTENT: fable firm; opus Bauer[n?]sohn",
    "punctuation after the groom's name": "CONSISTENT: opus ',' (firm); fable '[,/.]'"})
rd("MR396-g-par", "mr396-g-par",
   "Caſpar Brünne[r?] / [run UNRESOLVED by both families - opus: e-t, then a tall looped letter [l/t/h], i, [t?], [r/n], "
   "[n/m], a ('etlitrna' or 'ettitrna'), read as one word; fable: 'etlitrna' or 'et Utrina' or 'et [?]trina'] n. "
   "B[ä/ö][u/n][n/m] (opus: then 'a descender that could be a long ſ or an f[?]', cut at the right edge) / lein "
   "[pp/ppr/jp]. [mm/nn].",
   MRD + E11 + ", the cell in the column headed 'ſponſi parentes' (MR396-head-l): the groom's parents. Registrar's "
   "layout (not a read): the fragment both families report at the left edge of line 2 is the end of the status "
   "column's line, and the descender at the right edge after 'Bäu?' is the first letter of the next column (MR396-g-b "
   "reads 'ſolut' there) - so neither is part of this cell. THE MOTHER'S GIVEN NAME IS NOT READ: both families "
   "declined to name the run that follows 'Brünne[r?]', and whether 'et' stands apart from it is not agreed; nothing "
   "is to be supplied. '[pp/ppr/jp]. [mm/nn].' is transcribed as written and not expanded.",
   {"Caſpar": "AGREE",
    "Brünner": "CONSISTENT: opus Brünner ('The final r runs into the right column rule and may be slightly cut'); fable Brünne[r?] (cut)",
    "the run e-t- ... -na": "UNRESOLVED by both families: opus reads it as one unresolved word ('I cannot resolve it, and I'm not assigning a name to it'); fable 'Possible readings of the run: \"etlitrna\" or \"et Utrina\" or \"et [?]trina\". I will not force a name onto it'",
    "n.": "AGREE",
    "the maiden surname": "BOTH-HEDGED: opus Bäun (ä or ö[?], then u/n[?], then n), 'The word continues past the right edge ... it probably continues on line 3'; fable Bäu[n/m]; line 3 'lein' AGREE as written, each family calling it probably the word's continuation (opus: 'This is probably the end of the word broken off on line 2'; fable: 'probably the tail of a word carried from the line above, but I only transcribe what is written')",
    "pp.": "BOTH-HEDGED: opus pp. (or ppr.[?]); fable pp. (or jp.)",
    "mm.": "CONSISTENT: fable mm. (firm); opus mm. (or nn[?])"})
rd("MR396-g-b", "mr396-g-b",
   "{opus: ſolut[a/u] (no clear final s) | fable: ſolutus [us/io]} || {opus: L[d/z][g/y] Haßfur[t?] / [H/G]umprechts / "
   "hauſen | fable: Lud[y/z/w] Haßfu[r/t] / [H/G]lan[z/y]wahl[s/b] / hauſen} || {opus: d[.] | fable: d[n/z/.]} 6ten "
   "(fable: a small mark before July, [?/c]) July / ſine (fable: a small raised mark after it [?]) diſpenſ[.]",
   MRD + E11 + ", groom's side: 'utrum ſolutus an viduus', 'locus et tempus nativit. et domic.' and 'tempus "
   "benedictionis nupt. utrum cum d[unread]' - the DATE of the marriage. The date cell gives day and month only; the "
   "year is the heading's (MR396-year, 18[1/4]4, CONSISTENT) and - on the registrar's identification of this entry "
   "with index line 18 - the index's (IX226-b3: 105 | 1814). Fragments cut at both edges belong to the neighbouring "
   "columns (registrar's layout).",
   {"solutus": "BOTH-HEDGED: opus ſolut[a/u], 'no clear final s'; fable ſolutus with the ending [us/io] - shared ſolut",
    "locus line 1": "BOTH-HEDGED: shared 'L' and 'Haßfu' + [r/t]; the first word differs in letter count (opus L[d/z][g/y]; fable L-u-d then 'a descender letter [y/z/w]')",
    "locus line 2": "BOTH-HEDGED, no shared form beyond the capital [H/G]: opus [H/G]umprechts ('The \"mp\" and \"echt\" letters are joined into one run of strokes, so the individual letters are not certain'); fable [H/G]lan[z/y]wahl[s/b]",
    "locus line 3": "AGREE hauſen",
    "the opening d and its mark": "BOTH-HEDGED: opus '\"d\" followed by a mark (a full stop or a flourish)'; fable 'd with an abbreviation flourish [dn/dz/d.]'",
    "6ten July": "AGREE ('ten' raised and underlined in both); fable adds 'a small mark before July [?, possibly a stray stroke or c]'",
    "ſine diſpenſ.": "AGREE (fable: 'a small raised mark after' ſine [?])"})
rd("MR396-b-a", "mr396-b-a",
   "Margar[e/a]tha / n. Schmit[t?] || {opus: Ziegl[e/er]st[r/e/ei/ri][tt/ck]er / in [G/K/J]lumpr[e/a][tt/cht]s. / "
   "hausen | fable: Ziegle[r?]stochter / in Ha[n/u]po[ll/lt/tl]s. / Zwei[ſſ/ß/f]en} || [next column cut]",
   MRD + E11 + ", bride's side: 'Nomen Sponsæ' and 'ſtatus relig. domic. ætas' (MR396-head-r).",
   {"Margaretha": "CONSISTENT: fable firm; opus Margar[e?]tha ([e]/[a])",
    "n.": "AGREE",
    "Schmit[t?]": "BOTH-HEDGED: both read Schmit with a possible second t (opus 'might also hide a second t'; fable 'a second t is not visible [Schmit / Schmitt?]')",
    "status line 1": "BOTH-HEDGED, no shared form after 'Ziegl': opus Ziegl[e/er]st[r/e/ei/ri][tt/ck]er; fable Ziegle[r?]stochter",
    "status line 2": "BOTH-HEDGED, no shared form after 'in': opus [G/K/J]lumpr[e/a]tts. (or -chts); fable Ha[n/u]po[ll/lt/tl]s., 'I will not force a place name onto it'",
    "status line 3": "DIVERGENT: opus hausen (firm: 'I read as Kurrent h, then a-u-s-e-n'); fable Zwei[ſſ/ß/f]en 'with the middle uncertain' - hausen is not among fable's alternatives"})
rd("MR396-b-par", "mr396-b-par",
   "Joh. Schmi[tt/dt] / d[e/ex?] Wettringen {opus: pa[?]. (middle letter perhaps r: 'par.') | fable: pm.} / et "
   "Margaretha / {opus: v. Glück[?]rt[?] (ending [ert/est/?]) | fable: n. Glücker[t?].}",
   MRD + E11 + ", the cell in the column headed 'pater et mater Sponsæ' (MR396-head-r): the bride's parents. The "
   "stroke both families report at the right edge of line 2 is the next column's (registrar's layout). The "
   "abbreviations are transcribed as written and not expanded.",
   {"Joh.": "AGREE",
    "Schmi[tt/dt]": "BOTH-HEDGED: opus tt ('Another spelling such as \"-dt\" can't be ruled out'); fable [dt/tt] - shared tt, dt",
    "line 2 first word": "BOTH-HEDGED: opus d[?] [de/ex/?]; fable d[e?] ('blotted or overwritten') - shared de",
    "Wettringen": "AGREE (opus: 'fairly legible'; fable: 'The double tall letters after `We` carry a crossbar, so `tt` rather than `ll`')",
    "after Wettringen": "DIVERGENT: fable pm. (firm); opus pa[?]. (or par.)",
    "et Margaretha": "AGREE",
    "abbreviation before the surname": "SPLIT: opus v. ('\"v.\" is fairly clear'); fable n.",
    "surname": "BOTH-HEDGED: shared Glück-e-r-t; opus ending [ert/est/?], 'cramped and faint'; fable Glücker[t?]."})
rd("MR396-b-b", "mr396-b-b",
   "{opus: [ſ/f]ol[u/e/b][?]t. | fable: ſo[l/b]ut .} || in H[u/a]mpr[e/a]cht[s] / hauſen[.] || {opus: [R/L/&] D. "
   "[J/f]ac[o/e][b/k]. / R[e?]u[ß/ſſ] | fable: R D. Jacob. / Ru[ſ/f][t/f]} || Johann Schmitt incola / in "
   "H[u/a]mpr[e/a]cht[s]h[au?] (cut) / [et/&] Leonard Br[ü/u][n/m]ner incola / in Kl[e]in[ſ]t[e]in[a]ch",
   MRD + E11 + ", bride's side: 'utrum ſoluta an vidua', 'locus et tempus nativit.', the column headed 'adsi-stens "
   "nupti-arum' and 'Teſtes' (MR396-head-r). Fragments cut at the top edge (opus 'in Kl[e?]in[?] (cut)'; fable "
   "'[?]n ſchul[?]') belong to the entry above (registrar's layout). A reader's layout remark, kept: fable says the "
   "second witness's line 'begins slightly left of the column rule, as an addition'.",
   {"soluta column": "BOTH-HEDGED: opus ſol[u/e/b][?]t. ('It starts with a long ſ (or f)'); fable ſo[l/b]ut . - shared ſo-l-u-t",
    "place": "CONSISTENT: fable 'in Humprechts / hauſen .' (firm); opus in H[a/u]mpr[a/e]cht[s?] / hauſen.",
    "adsistens line 1": "CONSISTENT: fable 'R D. Jacob.' (firm); opus [R/L/&] D. [J/f]ac[o/e][b/k].",
    "adsistens line 2": "BOTH-HEDGED: opus R[e?]u[ß/ſſ]; fable Ru[ſ/f][t/f] - shared R, u",
    "Johann Schmitt incola": "AGREE",
    "second witness": "Leonard and incola AGREE; opus hedges [et/&]; the surname's middle CONSISTENT (opus nn firm; fable 'the middle minims could be nn or mm'); its umlaut CONSISTENT (fable ü firm; opus 'the mark over the u may be a u-hook rather than true umlaut dots')",
    "in Kleinsteinach": "CONSISTENT: fable Kleinſteinach (firm); opus Kl[e?]in[s?]t[e?]in[a?]ch"})
rd("MR396-e2-date", "mr396-e2-date",
   "[d/ð/stroke] 23 Nov[./:] 1813 / ſin[e/c] diſp.",
   MRD + "Entry 2 of the spread, the column 'tempus benedictionis nupt. utrum cum d[unread]' (MR396-head-l): its date.",
   {"23 Nov 1813": "AGREE (both note a blot over the 3 that hides no digit; opus: 'the first \"1\" has a dot above it')",
    "the opening d": "BOTH-HEDGED: opus 'could also be a flourished ð or d'; fable [d / stroke]",
    "ſine": "BOTH-HEDGED on its last letter: both [e/c] - shared e",
    "diſp.": "AGREE"})
rd("MR396-e2-b-a", "mr396-e2-b-a",
   "Margare[-/.] / tha [n/v]. / Br[ü/u]nne[r/n][.] || Bauern[-/s?] / tochter / in Hum- / {opus: prechtshau[ß/s] (or a "
   "looped abbreviation mark; 'a stroke rises after it') | fable: prechtshaus[ſ/e]n.} || [next column cut]",
   MRD + "Entry 2, bride's side: 'Nomen Sponsæ' and 'ſtatus relig. domic. ætas'. The groom's side of entry 2 was not "
   "asked; the groom's surname served as the engine's CONTROL word ('Böhm', the registrar's expected reading), which is "
   "a calibration, not a reading.",
   {"Margaretha": "AGREE on the letters, broken across the line; opus hedges the break mark ('hyphen or full stop')",
    "n.": "CONSISTENT: fable n. (firm); opus [v/n], 'I lean toward v'",
    "Brünner": "BOTH-HEDGED: opus Br[ü/u]nner ('possibly an umlaut or u-bow'); fable Brünne[r?/n] - shared Brünner",
    "Bauerntochter": "CONSISTENT: fable Bauern- / tochter; opus Bauern[s?] / tochter",
    "Humprechtshausen": "BOTH-HEDGED, shared 'in Hum- / prechtshau': opus then [ß/s] or a looped abbreviation mark, no final n; fable then 'a tall letter between \"haus\" and \"n\"' [ſ/e], n."})
rd("MR396-e2-b-par", "mr396-e2-b-par",
   "Caſpar / Brü[nn/nm]er et / Anna n. Bä[nn/nu/um], / lein",
   MRD + "Entry 2, the cell in the column headed 'pater et mater Sponsæ' (MR396-head-r): the bride's parents. By the "
   "registrar's eye this is the same hand, on the same registered page, writing a Caspar Brünner and his wife about "
   "seven and a half months before entry 11's date; it does NOT read entry 11's unresolved given name - a reading of "
   "one cell is never carried into another.",
   {"Caſpar": "AGREE",
    "Brünner": "CONSISTENT: fable firm; opus 'I read the double consonant as nn, but it could be n + m [?]'",
    "et": "AGREE",
    "Anna": "AGREE (neither family hedged it)",
    "n.": "AGREE",
    "maiden surname": "BOTH-HEDGED: opus Bänn (second n could be u; 'The umlaut in \"Bänn\" is faint'); fable Bä[nn/um] - shared Bänn; both read line 4 'lein' as its continuation (opus: 'this continues the surname from line 3'; fable: 'continuation of the surname from line 3')"})

drafts = {"_what": WHAT, "operator_note": OP, "readings": R}
json.dump(drafts, open("scratch/_s0930c/drafts_v2_readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(R), "readings drafted (v2)")
