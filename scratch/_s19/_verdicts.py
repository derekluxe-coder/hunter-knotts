# -*- coding: utf-8 -*-
"""Hand verdicts for every cross-family round-pair. One entry per pair_id.
Judged by eye, pair by pair, from the verbatim answer strings.

Operating rule I applied (stated so it can be challenged):
  SAME   - every token BOTH readers resolved carries the same reading once you
           allow: case, punctuation, delimiters, markup, line-break markers,
           bracket placement, archaic/orthographic spelling of NON-payload
           words, prose caveats, and one reader reporting extra marginalia or
           an extra partial where the other said nothing. A bracketed
           alternative set that CONTAINS the other reader's reading counts as
           agreement.
  DIFFERENT - at least one PAYLOAD token that both readers resolved conflicts:
           a personal name, place, date, figure, relationship word, or a
           different word altogether (not a spelling variant of the same word).
  ONE_SIDED - one reader resolved the decisive field, the other declared it
           unresolvable/illegible.
  BOTH_UNRESOLVED - neither reader produced the field the question asked for.

'marginal' in a reason = this call sits on the line; flipping it would not
surprise me. They are listed in the report so the threshold can be retuned
without redoing the set.
"""

V = {
 # ---- SAME -------------------------------------------------------------
 'bc1908-father-bplace#r1': ('SAME', "'Tipton - Co Ind.' vs 'Tipton Co Ind.' - only an inserted hyphen."),
 'bc1908-mother-maiden#r1': ('SAME', "byte-identical: 'Hazel Walker'."),
 'cen1910-fredrick-relation#r1': ('SAME', "byte-identical: 'Son'."),
 'h1907-f-bp#r1': ('SAME', "byte-identical: 'Ireland'."),
 'h1907-f-name#r2': ('SAME', "byte-identical 'James Moore'; the re-crop resolved round 1's conflict."),
 'h1907-m-bp#r1': ('SAME', "byte-identical: 'New York'."),
 'in1917-cert104-header#r1': ('SAME', "same 5 fields (Randolph / Nettle Creek / Town blank / stamp 20754 / Reg 104); fable emits them in a different ORDER and opus wraps values in markdown bold."),
 'in1917-cert104-identity#r1': ('SAME', "both resolve the identity as 'Susan Knotts'; fable volunteers 11 further fields opus never states - agreement on the only field both answer, but a strict superset."),
 'kn1950-alx-l20#r1': ('SAME', "same 6 cells in the same order ('720 W. Adams', '187-', 'No.', illegible scrawl, 'Kilgore, Frederick E.', 'Head'); opus space-delimits, fable semicolon-delimits."),
 'kn1950-alx-l2124#r1': ('SAME', "all 8 census rows identical (19 Larry J. Son .. 26 Mayme E. Wife); opus uses ' - ', fable uses ': '; both note the cut partial row above line 19."),
 'kn1950-mon-l11#r1': ('SAME', "both give surname=ditto, given='Carolyn S', relationship=wife, rest empty; opus writes labelled prose with the quantifier 'all other boxes blank', fable an unlabelled 10-cell list."),
 'm1871-index-second-name#r1': ('SAME', "both 'Susannah Sherry'; fable appends a caveat that the final word may be 'Sherrey'."),
 'm1871-return-date#r1': ('SAME', "'27th September 1871' vs '27th day of September 1871' - same date value; opus elided the instrument's boilerplate 'day of'."),
 'm1871-return-second-name#r1': ('SAME', "byte-identical: 'and Susannah Sherry'."),
 'm324-hh42-lines5-7#r1': ('SAME', "all three census lines carry identical values (Sarah Ann 23 F W Ind / Nathaniel 2 M W ditto / 43 43 George Hoover 36 M W Farmer 5000 Va); only blank-cell and ditto vocabulary differ ('-' vs '[no occupation]', '\"' vs '[ditto surname]')."),
 'nh1854-h575-heading#r1': ('SAME', "same three lines; 'Ma[s]tin' vs 'Mas[t]in' both decode to Mastin, '1853' vs '185[3]'; fable additionally reports the margin folio 575."),
 'nh1854-h575-heading#r2': ('SAME', "identical text; opus reports the margin folio 575 inline, fable omits it; 'adm[r]' vs 'admr'."),
 'nh1854-h576-balance#r2': ('SAME', "every figure agrees (13.09 / 274.83 / 615.68 / 340.85) with opus using '.' and fable ',' as the decimal mark; fable adds a partial on the clipped signature tail opus called unresolvable."),
 'nh1854-h576-certificate#r1': ('SAME', "identical text including both reading the year as 185[2]; divergences are case ('C.J.C.C.' vs 'c. j. c. c.') and one bracketed uncertain '&' opus saw between 'approved' and 'confirmed'."),
 'nh1854-h576-certificate#r2': ('SAME', "identical text, both now read 1854; differences are capitalisation only ('Exceptions'/'exceptions', 'Office'/'office', 'C.J.C.C.'/'c.j.c.c.')."),
 'nh1855-i237-heading#r2': ('SAME', "marginal - identical apart from opus 'agreably' vs fable 'agreeably', a one-letter orthographic slip in a non-payload word; both now read Martin and Nathen."),
 'nh1855-i238-certificate#r1': ('SAME', "both read 'Nathan Hunte[r]', November Court 1855, M. T./[T/J]. Lowry; the only divergence is at the crop edge ('Exceptions t[-cut]' vs 'Exceptions & [cropped]')."),
 'nh1855-i238-certificate#r2': ('SAME', "identical full certificate; differences are case only ('I Certify'/'I certify', 'Confirmed'/'confirmed')."),
 'p100-r42-nameage#r1': ('SAME', "byte-identical: '35 36 Knotts Joseph W M 38'."),
 'p100-r42-nativ#r2': ('SAME', "'Del. | Del. (both cells the same word)' vs 'Del. Del. (both cells the same word)' - pipe vs space only."),
 'p469-tA#r1': ('SAME', "same two lines and same names (Nancy Giboney, Hannah Hunter); fable regularises 'undived'->'undivided' but states verbatim that the ink reads 'undived'."),
 'p469-tD#r1': ('SAME', "byte-identical: 'amount is about forty seven acres. my interest is one third of'."),
 'rt21-age#r1': ('SAME', "both read Years 54, Months 6, Days 0, both list Days alt=6, both report the 'if less than 1 day' box empty; fable writes '54 Years / 6 Months / 0 Days', opus writes 'Years: 54; Months: 6; Days: 0'."),
 'rt21-birthplace#r1': ('SAME', "byte-identical: 'Windfall, Ind.'."),
 'rt21-burial#r1': ('SAME', "both: 'alexandria' + one unresolved capitalised word + 'View Cemetery' + date May 29 1937; opus writes '1937', fable '19 37' splitting printed from written digits."),
 'rt21-mother-maiden#r1': ('SAME', "byte-identical: 'Mary Miser'."),
 'rt21-spouse#r1': ('SAME', "byte-identical: 'Laura Kilgore'."),
 'rt23-line67-head#r1': ('SAME', "same 9 cells (Leer, Charles M / Head / W / M / Oct / 1848 / 51 / M / 10); fable pipe-delimits, opus em-dash-delimits and brackets a note on the last cell."),
 'rt23-line68-wife#r1': ('SAME', "same 10 cells; fable's birth-year set '185[1/7]' contains opus's '1851' and fable states 1851 is the arithmetically consistent one."),
 'rt23-line71-joseph#r1': ('SAME', "same 8 cells; fable's 'Kil[g/c]ore' and '18[9/7]8' sets both contain opus's 'Kilg[ore]' and '1878'."),
 'rt23-line72-elmer#r1': ('SAME', "same 8 cells; both report the surname as a ditto rule, one as 'surname=ditto rule', the other as '[surname = ditto rule, not written]'."),
 'sh1850-h108-heading#r1': ('SAME', "identical two lines; only 'dec.d' vs 'decd -' differs."),
 'sh1851-h328-heading#r1': ('SAME', "marginal - identical date, name, figures and all seven lines; sole divergence is opus 'The Said accounts and Settled' vs fable 'The said accounts ard settled', both one-letter attempts at the same word 'are'."),

 # ---- DIFFERENT --------------------------------------------------------
 'bc1908-father-name#r1': ('DIFFERENT', "given name: opus 'El[n|u]er' (alternative set {Elner, Eluer}) EXCLUDES fable's 'Elmer'; surname 'Kilgore' vs 'Kilyare'."),
 'cen1910-head-name#r1': ('DIFFERENT', "surname initial conflicts: opus 'Hilg??r' (H) vs fable 'Kilgor' (K); both resolved that character."),
 'e0060-mother-name#r1': ('DIFFERENT', "mother's given name conflicts: fable 'Anna nata Heinleinin' vs opus 'Agnet[?]ae[?] natae H[?]einleinin'; father 'Grunner' vs '[***]ummer[?]'."),
 'h1907-dob#r1': ('DIFFERENT', "year conflicts: fable 'Mar 14 1852' vs opus 'Mar 14 185[1]' - opus asserts the final digit as 1."),
 'h1907-f-name#r1': ('DIFFERENT', "given name conflicts: opus '[?]a[n]ces' (6 chars, asserts 'n') vs fable 'James'; surname 'Moore' agrees."),
 'h1907-m-maid#r1': ('DIFFERENT', "surname vowel conflicts: fable 'Barrass[i]al[y]' vs opus 'Burra[?][?][?]l[y]' - Barr- vs Burr- are both resolved characters."),
 'h1907-name#r1': ('DIFFERENT', "middle initial conflicts: fable 'Henry A. Moore' vs opus 'Henry [C]. Moore'."),
 'jh1840-f290-credits#r1': ('DIFFERENT', "figure conflict on line 1 (556|25 vs [336?]|[25?]) and year (1837 vs 183[?]); names conflict: 'S[?]. William [?]elo[?]kes' vs 'William Clarkes', 'Cyrus[?] F[?]. Treadaway' vs 'Danl F Treadaway'."),
 'jh1840-f290-debits#r1': ('DIFFERENT', "every figure agrees, but the word before 'Jessamine County Court' conflicts: opus 'left' vs fable 'Clk'; fable also part-reads the clipped top line opus declared unresolvable."),
 'jh1840-f290-heading#r1': ('DIFFERENT', "sale-bill figure conflicts ('34[?] | 92' vs struck '3[1?]5 | 9[?]2') and the certifier word conflicts ('as pr Cert. of M^t[?] Jessamine' vs 'as pr certf. of Clk Jessamine')."),
 'jh1840-f291-close#r1': ('DIFFERENT', "figure conflict '$110. | 42½' vs '[3110. | 42½]' and word conflict 'Jessamine County towit.' vs 'Jessamine County Court'."),
 'jh1846-g217-entry#r1': ('DIFFERENT', "word conflict: opus 'Dan.l B. Price Clk for bill No 1' vs fable 'Danl B. Price clk fee bill No 1'; also 'De bonis nn' vs 'Debonis non'. All nine figures agree."),
 'jh1846-g218-close#r1': ('DIFFERENT', "commissioner's name conflicts: opus 'W. S. Scott' vs fable 'Wm. S. Scott'; also 'Comrs' vs 'Coms'. Every figure agrees; fable additionally transcribes the page-219 sliver."),
 'kn1950-mon-l10#r1': ('DIFFERENT', "distance cell conflicts: opus '\"3.6 mi.\" over \"on left\"' vs fable '3 1/2 mi on le[y/f]t'; first cell also read as different marks ('[hand-drawn brace]' vs '[vertical entry: Ro-illegible]')."),
 'kywb-i185-band#r1': ('DIFFERENT', "marginal - 7-line will band otherwise word-for-word identical; sole conflict is 'kept for that purpoze' vs 'kept for that purpose'."),
 'kywb-i185-band#r2': ('DIFFERENT', "middle initial conflicts: opus 'Robert HC' vs fable 'Robert H'; opus also inserts a wildcard in 'Ry[?]la[?]' where fable reads 'Rylan[?]'."),
 'm321-mother-name#r1': ('DIFFERENT', "surname conflicts: fable 'Barn[e/a]by' (7 letters, b before y) vs opus 'Barney' (6 letters, no b)."),
 'm324-hh42-line5#r1': ('DIFFERENT', "age head reading conflicts: fable '26 (second digit uncertain, 6 or 0)' vs opus 'age 2[0?]' - the alternative sets intersect at 20 but the preferred readings are 26 vs 20. Name and all other cells agree."),
 'nh1854-h575-hunter-debits#r1': ('DIFFERENT', "surname conflicts: opus '[Cr]osbys' vs fable '[H/M]osbys'; opus 'Pollard [Tamis]' vs fable 'Pollard [F/T]annins'; also 'Rich[d] Hunter' vs 'Richd Hunters'."),
 'nh1854-h575-hunter-debits#r2': ('DIFFERENT', "surname conflicts persist at the wider crop: opus '[Sibneys]' vs fable 'Gibneys'; '[C]rosbys' vs '[H]osbys'; 'Nathan Hunter & [S] [L]ands' vs '& [L] [L]ands'. All ten figures agree."),
 'nh1854-h576-balance#r1': ('DIFFERENT', "marginal - all figures agree ($274. / $615.68 / $340); sole conflict is opus 'the administrators' vs fable 'the administrator', which changes how many administrators held the balance."),
 'nh1855-i237-distribution#r1': ('DIFFERENT', "first line conflicts: opus 'Al[s]o Do' vs fable '[C]l[k]s Do'; distributee conflicts 'Ma[r]tin Fain' vs 'Mastin Fain' (twice)."),
 'nh1855-i237-distribution#r2': ('DIFFERENT', "distributee names conflict: opus 'A[l]tha Hunter' vs fable 'Atha Hunter', opus 'Martin Fain' vs fable 'Mastin Fain' (twice). All 13 figures agree."),
 'nh1855-i237-heading#r1': ('DIFFERENT', "decedent's given name conflicts: opus '[N]athan Hunters' vs fable 'Nathen Hunters'; the Ma[s/r]tin / Ma[r/s]tin sets are identical."),
 'p469-tF#r1': ('DIFFERENT', "surname conflicts: opus 'Gibney.' vs fable 'Giboney.' - the same two readers both read 'Giboney' two lines earlier in p469-tA."),
 'rt21-father-name#r1': ('DIFFERENT', "given-name initial conflicts: opus 'Gilbert Kilgore' vs fable 'Hilbert Kilgore'."),
 'rt21-informant#r1': ('DIFFERENT', "informant surname conflicts: opus 'Fleen[e]r' vs fable 'Fleenor' - both assert the disputed vowel."),
 's1q1#r4': ('DIFFERENT', "father's surname conflicts: opus 'Kaspari Brunner' vs fable 'Kaspari Grunner[?]'; mother's given name conflicts: opus 'Agnetis' vs fable 'Annae'."),
 'sh1848-will-relword#r1': ('DIFFERENT', "the whole two-word target conflicts: opus 'my Law' vs fable 'my saw'."),
 'sh1848-will-testator#r2': ('DIFFERENT', "testator surname conflicts: opus 'Samuel Hunter Senr' vs fable 'Samuel Hunten Senr'."),
 'sh1850-h108-account#r1': ('DIFFERENT', "names conflict throughout: 'A A Millen' vs 'A A Miller'; 'Saml N[?] Moseley' vs 'Saml H Ma[?]sela[?]y'; 'J & J Wallers' vs 'P[?] & J[?] Wallers'; 'Wm J Scott' vs 'Wm Scott'; '5 per Cent on' vs '5 pr Comr on'. fable also transcribes four lines above and three below opus's scope."),
 'sh1850-h108-certificates#r1': ('DIFFERENT', "surname conflicts 'Leonard Ca[long-s]sell / Abram Ca[long-s]sell' vs 'Leonard Capell / Abram Capell'; bottom-line figure conflicts '$[?]68 1[?]' vs '$258 13'."),
 'sh1851-h328-credits#r1': ('DIFFERENT', "opening line conflicts: opus 'The paid accounts and settled Stated' vs fable 'The said accounts ar[e?] settled Stated'. All 12 figures agree."),
 'sh1851-h328-debits#r1': ('DIFFERENT', "word conflicts: opus 'to be Commissioned / are interested' vs fable 'to be summoned / as interested'."),
 'sh1851-h329-certificate#r1': ('DIFFERENT', "surname conflicts 'Leonard Ca[long-s]sell / Abram Ca[long-s]sell' vs 'Leonard Capell / Abram Capell'; also 'Kentuchey' vs 'Kentuckey' and 'Court Set:' vs 'Court Sct:'."),

 # ---- ONE_SIDED --------------------------------------------------------
 'e0060-mother-given#r1': ('ONE_SIDED', "fable 'Agnes'; opus 'unresolvable'. One witness only."),
 'e0060-mother-surname#r1': ('ONE_SIDED', "fable 'Heinlein'; opus 'unresolvable'. One witness only."),
 'in1917-cert104-dod#r1': ('ONE_SIDED', "fable 'June [n/e partly blotted] 3'; opus opens with 'unresolvable' and offers only '3[?] or 7[?]' for the day. One witness only."),
 'in1917-cert104-parents#r1': ('ONE_SIDED', "the two name slots agree (David Sherry / Eliza Sherry) but the two birthplace slots have one witness: fable reads the informant's words 'Dont Know', opus reads 'Sout[?] [illegible]'."),
 'm157-death-day#r1': ('ONE_SIDED', "fable '6'; opus 'unresolvable'. One witness only."),
 'p100-r42-nativ#r1': ('ONE_SIDED', "field 1 agrees ('Indiana'); fields 2-3 are one witness only - fable 'Del., Del.' vs opus 'unresolvable, unresolvable'."),
 'p469-tB#r1': ('ONE_SIDED', "fable 'Giboney'; opus 'unresolvable' with only a letter skeleton. One witness only."),
 'sh1848-will-daughters#r1': ('ONE_SIDED', "Mary Hunter and Hannah Hunter agree, but the third woman's surname has one witness: fable 'Nancy Gibony', opus 'Nancy [surname unresolved, Gib + vowel + nasal]'."),

 # ---- BOTH_UNRESOLVED --------------------------------------------------
 'm321-father-name#r1': ('BOTH_UNRESOLVED', "both resolve the given name 'James' and both declare the surname unreadable past 'Mo' (fable's head string 'Mom' is retracted by its own parenthetical). No surname from either reader."),
 'm322-father-name-fullres#r1': ('BOTH_UNRESOLVED', "both resolve 'David' and neither produces a surname: fable ends '[unresolved]', opus says '[surname unresolvable]'."),
}

# Pairs where no string-level rule can reach the right verdict without the
# question itself declaring how many fields it asked for and which ones.
IMPOSSIBLE = {
 'in1917-cert104-identity#r1':
   "opus answers one field, fable answers twelve. Nothing in the strings says "
   "whether 'identity' required the birth date and age - so a comparator cannot "
   "tell agreement-on-the-asked-field from eleven one-sided fields.",
 'in1917-cert104-parents#r1':
   "you must know the slot is 4-valued (father name / father birthplace / mother "
   "name / mother birthplace) to align 'Dont Know' against '[illegible]'. Worse: "
   "'Dont Know' is the informant's INK, not the reader refusing - a naive "
   "unresolved-word list scores this BOTH_UNRESOLVED.",
 'kn1950-mon-l10#r1':
   "two unlabelled ordered cell lists of different length (8 vs 10 cells); without "
   "the declared column list you cannot know which cells correspond, so you cannot "
   "know the 3.6-vs-3.5 conflict is in the same cell.",
 'kn1950-mon-l11#r1':
   "opus answers in labelled prose closed by the quantifier 'all other boxes on the "
   "line blank'; fable answers as 10 unlabelled positional cells. Expanding that "
   "quantifier requires knowing the column count.",
 'm324-hh42-lines5-7#r1':
   "fable renders blank cells as bare em-dashes, which are indistinguishable from "
   "its delimiters, and ditto as '\"'; opus renders the same blanks as "
   "'[no occupation]' / '[no value]' and ditto as '[ditto surname]'. Tokenising to "
   "9 columns per line is only possible if the question declares them.",
}
