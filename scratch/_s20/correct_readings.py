"""Correct today's five readings where they claimed more than the readers said.

An adversarial pass over every reading registered today found the SAME fault in
all five, and it is the fault this project's rules exist to prevent: a value
that only ONE of the two required families resolved was written into text_read
as settled, and the other family's hedge was dropped from the note.

The house rule is exact: ONE READER RESOLVING WHILE THE OTHER HEDGES IS ONE
WITNESS, NEVER AGREEMENT. Applying it here changes no conclusion that matters -
the date of death still stands, England and N.Y. still stand - but it changes
several values from settled to bracketed, and it removes three claims that the
transcripts do not support at all.

WHAT tools/agree.py ACTUALLY ESTABLISHED, re-run with --json and read field by
field (scratch/_s20/agree_facts.py), because two of the notes misreported it:
  in1917-cert104-physician  DISAGREE  values: 'susan', '1917 to june 2'
  in1917-cert104-burial     PARTIAL   values: NONE. Its per-word AGREE list
                                      ['undertaker','embalmed','address'] is the
                                      printed LABEL words, not the values.
  in1917-cert104-parent-birthplaces PARTIAL values: david, sherry, dont, eliza,
                                      sherry, dont   (word level; HEDGED)
  in1922-cert35934-parents  PARTIAL   values: 'ind', 'england', 'n y'
  kn1900-line70-*           AGREE_UNRESOLVED  values: NONE
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

PATH = "record/readings.json"
data = json.loads(open(PATH, encoding="utf-8").read())
rows = data["readings"] if isinstance(data, dict) else data
by_id = {r.get("reading_id"): r for r in rows}

CORRECTION_HEAD = (" *** CORRECTED IN THE SESSION THAT WROTE IT, 18 Sep 2026, on an "
                   "adversarial re-read of both transcripts. ")


def fix(rid, **kw):
    row = by_id.get(rid)
    if row is None:
        raise SystemExit("REFUSED: %s not found" % rid)
    for k, v in kw.items():
        row[k] = v
    return row


# ---------------------------------------------------------------- physician
fix("E0332-physician",
    text_read=(
        "DATE OF DEATH: June 3, 1917 | I HEREBY CERTIFY that I attended deceased "
        "from April 1, 1917 to June 2, 1917 | that I last saw her alive on "
        "June 2, 1917 | CAUSE OF DEATH: Probabl[e/y] Carcinoma of Stomach "
        "[+ one further word, one family only] | Contributory: Involv[e?]ment of "
        "Liver | Signed [F/L?] E. K[ei/ie?]th, M.D. | June 3, 1917 | Address: "
        "Modo[c/e?] | FULL NAME (in the padded margin of this crop): "
        "Susan Kno[tt/ll/lt?]s | TIME OF DEATH: [DISPUTED - nothing claimed]"),
    machine_agreement=(
        "tools/agree.py --json: overall DISAGREE, counts {PARTIAL 5, DISAGREE 2, "
        "CONTAINED 1}. THE ONLY VALUES THE MACHINE ESTABLISHED ARE 'susan' and "
        "'1917 to june 2'. It did NOT establish the date of death, the "
        "signature, the address or the cause. The field-level DISAGREE is a "
        "SEGMENTATION artefact - the two readers order this many-field band "
        "differently, so field N of one is not field N of the other - but that "
        "judgement was made BY THE ORCHESTRATOR'S EYE over both transcripts, "
        "NOT by the machine, and an earlier version of this note wrongly "
        "described it as mechanical. The machine's verdict on this band is "
        "DISAGREE and it is recorded as DISAGREE."),
    note=(
        "THE ATTENDING PHYSICIAN'S CERTIFICATION BAND - the band NEXT_SESSION "
        "section 7 recorded as never read, and the reason no date of death was "
        "registered from this certificate. Read blind by both required families: "
        "cowork-opus (r0498_20260918_012842) and cowork-fable "
        "(r0498_20260918_012845). "
        "THE ONE VALUE BOTH FAMILIES RESOLVED WITHOUT HEDGING IS THE ONE THAT "
        "MATTERS: the DATE OF DEATH. cowork-opus gives 'Month: June / Day: 3 / "
        "Year 1917'; cowork-fable gives 'June (Month) / 3 (Day) / 19 17'. "
        "Neither attaches a bracket, a query or an alternative. The same is true "
        "of 'attended from April 1 1917 to June 2 1917', 'last saw her alive "
        "June 2 1917' and the signature date 'June 3, 1917'. "
        "EVERY OTHER VALUE ON THIS BAND IS HEDGED BY AT LEAST ONE FAMILY AND IS "
        "BRACKETED IN text_read ACCORDINGLY. Verbatim: "
        "SIGNATURE - cowork-opus 'F. E. Keith [?] ... the ei could be ie [?]'; "
        "cowork-fable '[F/L?] E Keith'. The two families hedge DIFFERENT PARTS of "
        "the same name, so neither the initial nor the surname has two resolving "
        "witnesses. "
        "ADDRESS - cowork-opus 'Modoc [?] ... the final letter is an open c/e. "
        "Could also read Modoe'; cowork-fable 'Modoc' unhedged. One witness. "
        "CAUSE - both read a qualifier before 'Carcinoma' and differ only in its "
        "last letters: cowork-opus 'Probable', cowork-fable 'Probably'. The "
        "qualifier is the physician's own and is kept IN the reading; an earlier "
        "version of this entry dropped it, which turned his hedged opinion into "
        "an asserted diagnosis, and a blind verifier (RV024) caught that. "
        "The word after 'Stomach with': cowork-fable 'Secondary', cowork-opus "
        "will not resolve it. "
        "CONTRIBUTORY - BOTH families hedged the same letter: cowork-opus 'the "
        "middle of the word is compressed [?]', cowork-fable 'Involv[e?]ment ... "
        "the e after lv is not clearly formed'. "
        "TIME OF DEATH - cowork-fable '3 [a/p?] m'; cowork-opus unresolvable "
        "because an oversized 4 and 0 are written across the line. NOTHING "
        "CLAIMED. "
        "THE NAME, AND WHY IT IS NOT CORROBORATION: the engine pads every crop by "
        "35% of the short side and the padded region reached the name line, so "
        "both families also read it. BOTH HEDGED THE SURNAME - cowork-opus "
        "'Knotts or Knolts; the double-letter stroke will not resolve [?]', "
        "cowork-fable 'Kno[tt/ll?]s ... crossing is faint'. The machine agreed on "
        "'susan' only. AND THIS IS NOT AN INDEPENDENT SECOND READ: it is the same "
        "image, the same ink and the same two families that already read that "
        "same name line as E0332-identity. A second look at identical strokes is "
        "not corroboration, and an earlier version of this note called it that. "
        "THE TWO FAMILIES CONTRADICT EACH OTHER ON THE EDGE CHECK, verbatim, and "
        "it is load-bearing: cowork-opus says the top edge 'cuts through printed "
        "text only ... the handwritten name sits below it and is not cut', and "
        "the bottom edge 'does not cut any line of writing'. cowork-fable says "
        "the top edge 'clips the tops of the tall letters in Susan Knotts' and "
        "the bottom edge 'cuts through a handwritten fragment in the left "
        "column'. If cowork-fable is right, the clipped tall letters are exactly "
        "the strokes that decide tt against ll. Recorded, not reconciled. "
        "WHY THE DISPUTED MONTH BECAME READABLE, stated only as far as the "
        "evidence goes: this band is a different target covering the whole "
        "medical-certificate column, so both readers saw the month with four "
        "further dates around it. NEITHER READER SAYS ANYTHING ABOUT PEN, INK OR "
        "HAND - an earlier version of this note claimed the dates were 'in the "
        "same pen', which appears in neither transcript and is withdrawn. "
        "AND THE HONEST WARNING THAT GOES WITH IT: the narrow crop "
        "[1640,1000,1120,200] that produced the DISPUTE lies wholly INSIDE this "
        "crop. Nothing optical changed for those pixels. What changed is the "
        "context the reader could see. That is legitimate and it is how a "
        "paleographer reads a blotted word, but it is not a new observation of "
        "the ink, and E0332-dod-disputed is neither withdrawn nor re-graded." +
        CORRECTION_HEAD +
        "WITHDRAWN: an unhedged signature, an unhedged address, a cause line with "
        "the physician's qualifier deleted, an unhedged contributory cause, the "
        "claim that the corroborating dates are in the same pen, the claim that "
        "the name read was independent corroboration, and the claim that no value "
        "either reader resolved contradicts a value the other resolved (the edge "
        "check does). STANDS UNCHANGED: the date of death, the attendance dates "
        "and the signature date, each resolved unhedged by both families."))

# ------------------------------------------------------------------- burial
fix("E0332-burial",
    text_read=(
        "DATE OF BURIAL: June 5[?], 1917 - both families read 5, both hedge it, "
        "and both name 6 as the alternative neither excludes | WAS THE BODY "
        "EMBALMED: No[?] | ADDRESS: Alexandria[?] Ind[?] | EMBALMER'S LICENSE "
        "NO.: 3[7?] | PLACE OF BURIAL: [DISPUTED] | UNDERTAKER: [DISPUTED]"),
    machine_agreement=(
        "tools/agree.py --json: overall PARTIAL, all six fields PARTIAL, and "
        "EVERY FIELD'S value IS null - THE MACHINE ESTABLISHED NO VALUE AT ALL "
        "ON THIS BAND. Its per-word AGREE list ['undertaker', 'embalmed', "
        "'address'] is the printed LABEL words, which both readers happened to "
        "type out beside their answers; it is NOT agreement on the values. An "
        "earlier version of this note read that list as value agreement and said "
        "both families resolved the date, the embalmed answer, the address and "
        "the licence number. THEY DID NOT, and the machine never said so. "
        "Field 2 is flagged HEDGED."),
    note=(
        "THE BURIAL BLOCK, read blind as its own target from its own crop by both "
        "required families: cowork-opus (r0498_20260918_012847) and cowork-fable "
        "(r0498_20260918_012849). NOT ONE VALUE HERE IS RESOLVED BY BOTH "
        "FAMILIES WITHOUT A HEDGE, and text_read now brackets every one. "
        "THE DATE, verbatim on both sides: cowork-opus 'June 5 (the numeral is a "
        "single figure with a flat top and open bowl; it is 5, though 6 cannot be "
        "fully excluded - call it 5[?])'; cowork-fable 'June 5 [?] ... The day "
        "numeral is most likely 5. A 6 is possible but less consistent with the "
        "stroke.' BOTH LEAN 5 AND BOTH NAME 6. That is a hedged agreement, which "
        "under the house rule wants an eye, not a value. "
        "THE EYE, AND ITS EXACT WEIGHT: a blind verifier (RV024, package "
        "PKG036_verifier, planted decoy caught, so the review is VALID) read the "
        "day at 7-8x and argued for 5 from the page's own two 6s - 'the two 6s on "
        "this page, in 66 years and 16 days, are single continuous strokes "
        "curving down-left into a closed bottom loop, which this glyph is not'. "
        "That argument is checkable and it is why 5 is carried. A REVIEW IS NOT A "
        "READING AND DOES NOT VOTE, so 6 June is not excluded and the bracket "
        "stays. A burial on 6 June is as ordinary as one on 5 June after a death "
        "on 3 June, so the death date does not discriminate between them and must "
        "not be offered as if it did. "
        "EMBALMED - cowork-opus 'No.' resolved, but on SENSE rather than ink: it "
        "concedes the strokes look like 'N J.'. cowork-fable 'No[?]' and declines "
        "to exclude another word. One witness. "
        "ADDRESS - cowork-fable hedges both words; only cowork-opus resolves "
        "them. The comma in 'Alexandria, Ind' is EDITORIAL: both readers describe "
        "'Ind' as a separate token on the line below, and no comma is on the "
        "document. "
        "LICENCE - cowork-opus '37'; cowork-fable '37[?]' and says the second "
        "glyph may be a dash rather than a digit, i.e. the number may be 3. "
        "PLACE OF BURIAL - cowork-fable 'Pisgah[?] Cemetry[?]' and points out "
        "there is no second e; cowork-opus 'P[?]s[?]p[?]e Cemetery', first word "
        "unresolvable. THE FAMILIES DO NOT EVEN SPELL THE SECOND WORD THE SAME "
        "WAY, so not even 'Cemetery' is established. NOTHING IS REGISTERED. "
        "UNDERTAKER - cowork-fable 'Davis Merker[?]', cowork-opus 'N[?]ovis "
        "M[?]e[?]ker' and explicitly unresolvable. NOTHING IS REGISTERED. "
        "A WARNING FOR WHOEVER RESOLVES THE CEMETERY: 'Alexandria, Ind' is in "
        "MADISON county while this certificate is filed in RANDOLPH county. It is "
        "the UNDERTAKER'S OWN ADDRESS and must never be used to place the grave." +
        CORRECTION_HEAD +
        "WITHDRAWN: an unhedged burial date, an unhedged embalmed answer, an "
        "unhedged address with an invented comma, an unhedged licence number, and "
        "a machine_agreement that reported label-word matches as value "
        "agreement. STANDS: that both families independently read the day as 5 "
        "and the month as June, and that the place of burial and the undertaker "
        "are DISPUTED and unregistered."))

# ------------------------------------------------------- parent birthplaces
fix("E0332-parent-birthplaces",
    text_read=(
        "BIRTHPLACE OF FATHER and BIRTHPLACE OF MOTHER: NEITHER BOX NAMES A "
        "PLACE. Word 1 of each box is UNSETTLED ([D/S] o [n/u] t on cowork-opus's "
        "letter reading); word 2 is a short word ending in an unhedged w and is "
        "not a place name. cowork-fable resolves both boxes as 'Dont Know'. "
        "NOTHING IS CLAIMED ABOUT EITHER PARENT'S ORIGIN."),
    machine_agreement=(
        "tools/agree.py --json: overall PARTIAL, one field, flagged HEDGED. "
        "Word-level values established: 'david', 'sherry', 'dont', 'eliza', "
        "'sherry', 'dont'. NOTE WHAT THAT DOES AND DOES NOT MEAN: the machine "
        "compares the two ANSWER LINES, on which cowork-opus wrote 'Dont know'[?] "
        "for both boxes. In its detailed body cowork-opus does NOT resolve that "
        "word's letters. The machine's 'dont' therefore records that both answer "
        "lines say Dont; it does not record that both families resolved it."),
    note=(
        "THE THIRD BLIND READ OF THE TWO PARENTAL BIRTHPLACE BOXES - the task the "
        "18 Sep correction on E0332-parents left owed, in its own words: 'read "
        "those two boxes blind a third time. If they say South Carolina that is "
        "positive evidence on David Sherry's origin and bears directly on slots "
        "196/197.' IT WAS DONE. THE ANSWER IS NO, AND HERE IS EXACTLY WHY AND "
        "EXACTLY HOW FAR IT GOES. "
        "WHAT REFUTES SOUTH CAROLINA IS WORD 2, NOT WORD 1. On the father's box "
        "cowork-opus (r0498_20260918_012851) reads word 2 as 'k[?] n[?] o[?] w' - "
        "four letters ending in an UNHEDGED w - and cowork-fable "
        "(r0498_20260918_012853) resolves it as 'Know'. 'Carolina' is eight "
        "letters and ends in a. No reader read a place name in either box. The "
        "two-word phrase cannot be 'South Carolina'. "
        "WORD 1 IS NOT SETTLED AND THE MAGNIFICATION DID NOT SETTLE IT. This "
        "corrects a claim first written here and now withdrawn: cowork-opus's "
        "earlier scale-2 answer 'Sout[?]' was described as SUPERSEDED by the same "
        "reader at scale 4. IT WAS NOT. At scale 4 cowork-opus offers the SAME "
        "two alternatives on the capital (D or S) and the SAME arch ambiguity on "
        "the third letter (n or u) - and n-versus-u is precisely the letter that "
        "separates 'Dont' from 'Sout'. Only its preferred gloss changed. "
        "cowork-opus has NOT withdrawn 'Sout' and must not be reported as having "
        "done so. What has changed is that the SECOND word is now read by both "
        "families, and it is that word that kills the place-name hypothesis. "
        "THE TWO BOXES ARE NOT ESTABLISHED TO BE THE SAME PHRASE. cowork-fable "
        "reads them as identical ('same letter sequence, same D-o-n-t and K-n-o-w "
        "forms'). cowork-opus reads the mother's box as 'apparently the same "
        "phrase as Line 2, but interior letters unresolvable', and gives it a "
        "DIFFERENT capital alternation (B or D) from the father's box (D or S). "
        "Sameness is therefore ONE FAMILY'S reading, not the record's, and an "
        "earlier version of this entry asserted it as established. "
        "PER BOX, VERBATIM, because the two are not interchangeable: "
        "FATHER'S BOX - cowork-opus 'D[?]/S[?] o n[?] t' then 'k[?] n[?] o[?] w'. "
        "MOTHER'S BOX - cowork-opus 'B[?]/D[?] o n[?] t' then 'k[?] . . w', with "
        "the interior letters explicitly not resolving and only the terminal w "
        "firm. cowork-fable resolves every letter of both as 'Dont Know'. "
        "A THIRD, INDEPENDENT BLIND READER OBSERVED THE SAME THING, AND IT IS NOT "
        "A VOTE: the RV024 verifier, working from a neutral package and catching "
        "its planted decoy, reported unprompted that both birthplace fields read "
        "'Dont know'. A review is not a reading and never becomes a vote; it is "
        "recorded because it is corroboration a later session would want to know "
        "exists, not because it counts. "
        "CONSEQUENCE FOR THE CHART: slots 196 and 197 (David Sherry's own "
        "parents) gain NOTHING from this certificate, and the lead that hoped "
        "they would is dead. The independent route recorded on E0332-parents - "
        "the 1860 Jackson Township, Rush County Sherry household, never captured "
        "- is the only live route to either parent's origin. "
        "A SECOND RESULT, UNASKED FOR: both families were asked to compare two "
        "lines on stroke evidence alone and both reported independently that the "
        "SURNAME word on the father's name line and on the mother's name line is "
        "stroke-for-stroke the same word. That corroborates the 'Sherry / Sherry' "
        "pair ahn 98 and 99 rest on, reached without either reader being told "
        "what the words were. (The prompt asked about the first and third lines "
        "of what it expected to be a three-line crop; the engine's padding "
        "enlarged the crop, so both readers answered about the two NAME lines "
        "instead. The comparison they made is the one reported here; the "
        "birthplace comparison was answered separately and is recorded above.)" +
        CORRECTION_HEAD +
        "WITHDRAWN: that cowork-opus's 'Sout[?]' was superseded at higher "
        "magnification; that the two boxes are established to carry the same "
        "phrase; and the attribution of the letter string 'k[?] n[?] o[?] w' to "
        "both boxes when it is the father's box only. STANDS: that neither box "
        "names a place, on word 2, read by both families."))

# ------------------------------------------------------------- IN384 parents
fix("IN384-parents",
    text_read=(
        "BIRTHPLACE OF DECEASED: Ind | BIRTHPLACE OF FATHER: England | "
        "BIRTHPLACE OF MOTHER: N.Y. | NAME OF FATHER: [UNRESOLVED] | "
        "MAIDEN NAME OF MOTHER: [UNRESOLVED]"),
    note=(
        "THE PARENTS BLOCK of the 1922 Madison County certificate - the only "
        "document in the record that names ahn 42 and ahn 43, re-captured on "
        "17 Sep at 7.53 MP precisely so this band could be read. Read blind by "
        "both required families: cowork-opus (r0498_20260918_012839) and "
        "cowork-fable (r0498_20260918_012841). "
        "WHAT IS ESTABLISHED, and it is established properly - these are the only "
        "three values tools/agree.py returned as agreed VALUES on this band: "
        "BIRTHPLACE OF DECEASED 'Ind', BIRTHPLACE OF FATHER 'England', BIRTHPLACE "
        "OF MOTHER 'N.Y.'. Neither family hedged any of the three. These are the "
        "first origin facts the record holds from this document for either "
        "parent, and they are the search constraint slots 84, 85, 86 and 87 have "
        "been missing. ('N.Y.' is kept as written; neither transcript contains "
        "the words 'New York'.) "
        "BOTH PARENT NAMES REMAIN UNRESOLVED at 7.53 MP, which is Ancestry's "
        "native ceiling for this image - the tile descriptor reports 2935x2567 as "
        "the image's own dimensions, so no larger capture of THIS image exists. "
        "That is a statement about this image, not about the world: a clearer "
        "print or the original register would still be worth seeking. "
        "THE FATHER'S GIVEN NAME IS ONE WITNESS, NOT AGREEMENT, and an earlier "
        "version of this entry wrote 'James' into text_read as read. cowork-opus: "
        "'the given name resolves cleanly: J-a-m-e-s'. cowork-fable: 'J-a-m-s, "
        "with the ink possibly collapsing an e so James is plausible but the e is "
        "not clearly formed', and its answer line hedges it 'Jams[James?]'. "
        "agree.py returns PARTIAL on that field with value null. So the name is "
        "NOT registered here. The surname is unresolved by both. "
        "THE MOTHER'S MAIDEN NAME IS UNRESOLVED BY BOTH FAMILIES, AND THAT IS ALL "
        "IT IS. An earlier version of this entry presented it as a DISCREPANCY "
        "with the chart's 'Harriet Barnaby' and sent the next session to "
        "re-examine what supports that name. THAT WAS UNFAIR AND IS WITHDRAWN, "
        "because it quoted each reader's as-drawn string and dropped the "
        "alternatives each stated in the same breath: cowork-fable explicitly "
        "allows an 'a' in the second position, and cowork-opus says the "
        "compressed middle of the given name is compatible with Harriet. Both "
        "families hedging the same word is evidence the INK is doubtful - which "
        "is evidence for a negative and never against a name held on other "
        "grounds. As drawn: cowork-opus 'Hent[?] Bornshy[?]', cowork-fable "
        "'Hent Bornchy[?]'. Nothing here confirms 'Barnaby' and nothing here "
        "contradicts it. "
        "BOTH FAMILIES REPORT THE CAPTURE BOX CUTS INK. The region read, "
        "[328,1288,1544,934] of a 2935x2567 image, is the engine's padded region; "
        "both say the bottom edge slices a line of handwriting below the block. "
        "Nothing registered here depends on that line. "
        "NO EVENT CITED THIS READING WHEN IT WAS FIRST REGISTERED. That is "
        "corrected separately: the three birthplaces corroborate existing "
        "single-source events on ahn 42 and ahn 43 and bear on conflict C051."),
    machine_agreement=(
        "tools/agree.py --json: overall PARTIAL, counts {CONTAINED 3, PARTIAL 4}. "
        "Values established: 'ind', 'england', 'n y' - all three are VALUES, not "
        "labels. The three CONTAINED fields are those three birthplaces, where "
        "one reader wrote the printed label as well as the value; CONTAINED can "
        "only ever downgrade a conflict and can never manufacture an AGREE. The "
        "four PARTIAL fields - both names, the informant and the address - "
        "returned value null, so nothing is registered from them."))

# ------------------------------------------------------------------- census
row = by_id["KN351-line70"]
row["note"] += (
    CORRECTION_HEAD +
    "One claim here is narrowed. The entry says no larger capture 'exists to be "
    "had' of the 1900 sheet; what is measured is that THIS held image is "
    "3702x3682 and that its ink did not survive the scan's thresholding. Whether "
    "Ancestry serves a better copy of this sheet has NOT been tested, and testing "
    "it is the open route. STANDS UNCHANGED, because both were measured rather "
    "than argued: the line-70 geometry (printed rules at y 1869/1921/1973/2025/"
    "2077 against printed numerals centred at y 1843/1895/1946/1999/2051/2103, so "
    "the cell numbered 70 is y 1923-1971 and the staged crop at y 1985-2027 is "
    "the cell numbered 71), and the AGREE_UNRESOLVED verdict from both families "
    "on the correctly-aimed band.")

write_atomic(PATH, data, indent=1)
print("corrected 5 readings")
for rid in ("E0332-physician", "E0332-burial", "E0332-parent-birthplaces",
            "IN384-parents", "KN351-line70"):
    print("  ~", rid)
