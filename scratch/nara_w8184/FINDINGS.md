# FINDINGS — NARA pension file W.8184 (Neilly Bybee), NAID 54133232
Retrieved 4 Sep 2026. Scratch output only; nothing under record/ touched.

## 1. Route (what worked, what failed, exact errors)

| Route | Result |
|---|---|
| WebFetch on `https://catalog.archives.gov/id/54133232?objectPage=33&objectPanel=transcription` | FAILED — small model reported: "The web page content provided above is empty — no transcription text, names, dates, or page/image title is visible in what was supplied." (catalog is a client-side JS app; static fetch gets an empty shell) |
| WebFetch on `https://catalog.archives.gov/id/54133232?objectPage=34&objectPanel=transcription` | FAILED — same: "The web page content provided is empty—no text, transcription, or metadata appears." |
| curl on `https://catalog.archives.gov/OpaAPI/v1/naids/54133232/objects` | HTTP 200 but NOT JSON — 5454-byte JS app shell (`<!doctype html><html lang="en"><head><script>var hostname=...`). Same for `/v1/naids/54133232/objects` and `/v1/naids/54133232/objects/BADOOB`. `https://api.catalog.archives.gov/v1/naids/54133232` -> HTTP 000 (connection failed). This reproduces and explains the 3 Sep "OpaAPI dead from Python" symptom: the endpoint answers 200 with the SPA shell. |
| Research browser (reading-server Chrome) on the same objectPage URLs | WORKED — full transcription panel rendered and read; screenshots saved (`scratch/browser_shots/nara_w8184_p33_transcription.png`, `..._p34_transcription.png`) |
| curl on the API the app itself calls: `https://catalog.archives.gov/proxy/contributions/targetNaId/54133232?status=active,draft` | WORKED from curl — HTTP 200, 89,874 bytes JSON: 69 contributions = 4 tags + 64 transcriptions + 1 extracted text. Saved as `contributions.json`; all 64 transcriptions written one-per-file as `page_NN.md` + `INDEX.md`. Endpoint discovered by sniffing the loaded page's resource log (`/proxy/v3/records/search?naId_is=...` and `/proxy/contributions/targetNaId/...`). |

objectPage N == objectId 54133232+N (verified live: objectPage 33 renders object 54133265).
objectPage numbering matches the record's existing "image N" citations in
record/sources.json (image 13 = page 13 widow's declaration; image 20 = page 20
"March 6, 1940."; image 25 = page 25; image 41 = page 41 certificate No. 6078).

All quotes below are the crowd transcriptions NARA displays at the objectPage
URL given (main contributor "taweisenburger182455", updated Jul-Aug 2026 —
i.e. AFTER the record's 31 Aug / 3 Sep reads; these are fresh reads).

## 2. THE AFFIDAVIT (queue item 5) — objectPages 33-34

Page 33 URL: https://catalog.archives.gov/id/54133232?objectPage=33&objectPanel=transcription
Page 34 URL: https://catalog.archives.gov/id/54133232?objectPage=34&objectPanel=transcription
(Catalog metadata on 33: "Fold3 File #12755367 ... Image provided by Fold3"; on 34: "Fold3 File #12755370".)

Verbatim, page 33:

> "State of Missouri / County of Monroe Sct / On this the 13 day of November one
> thousand eight hundred and fifty five personaly came before me a justice of the
> peace within and for the county and State aforesaid Henry Simes and William
> Haregrove who being duly sworn according to law deposeth and sayeth that they
> were personaly acquainted with Nealy Bybee deceased and Mildred Bybee his wife
> that we know that the aforesaid Mildred Bybee to be the lawfull wife and widow
> of the aforesaid Nealy Bybee deceased from the first that we saw the aforesaid
> Nealy Bybee and Mildred Bybee formed in Marriage at the residence of the
> aforesaid Mildred Bybee (then Mildred Wright) on the 21 day of August 1837 that
> we have been acquainted with the aforesaid parties ever since there marriage
> that they have lived together as husband and wife ever since there marriage
> aforesaid until the death of the aforesaid Nealy Bybee, that we saw the
> aforesaid Nealy Bybee die that we helped to berry the said Bybee that from a
> personal knowledged of the above facts we know"

Verbatim, page 34 (continuation of the same document — "the day and year first above writen" = 13 Nov 1855):

> "the aforesaid Mildred Bybee to be the lawfull widow of the aforesaid Nealy
> Bybee deceased and that the aforesaid Mildred Bybee is now and has remained a
> widow ever since the death of the aforesaid Nealy Bybee / Henry Sims /
> William Hargrove // The foregoing affidavit was sworn to and subscribed before
> me on the day and year first above writen and I certify that the affiants are
> credible persons / Wm J Freeland Justice of the Peace // State of Missouri /
> County of Monroe Sct / I W.N. Penn clerk of the County Court within and for
> the county aforesaid do hereby certify that WJ Freeland is and was, at the time
> of taking the same, an acting Justice of the Peace within & for said County of
> Monroe duly commissioned and qualified and that his signature above is genuine.
> In testimony whereof I have hereunto set my hand & affixed the seal of my office
> this 14th day of November AD 1855 / W.N. Penn Clerk"

Load-bearing facts in the affidavit:
- Marriage AT THE RESIDENCE OF THE BRIDE ("at the residence of the aforesaid Mildred Bybee (then Mildred Wright)"), 21 day of August 1837.
- Witnesses SAW him die and "helped to berry [bury] the said Bybee".
- Body spells the witnesses "Henry Simes and William Haregrove"; the SIGNATURES are transcribed "Henry Sims / William Hargrove". Both spellings in one document.
- Sworn 13 Nov 1855 before Wm J Freeland JP; certified 14 Nov 1855 by W.N. Penn, Clerk, Monroe County Court.

Transcription variance vs the record's existing text: sources.json quotes
"joined in Marriage"; this panel reads "formed in Marriage". A one-word
difference between two transcriptions; the page image itself (Fold3 #12755367 /
#12755370) remains the arbiter. Noted, not adjudicated.

## 3. THE AFFIDAVIT EXISTS TWICE — a second Sims/Hargrove affidavit, page 48

Page 48 URL: https://catalog.archives.gov/id/54133232?objectPage=48&objectPanel=transcription

> "On this the 11 day of December one thousand eight hundred and fifty five
> personly came before me a Justice of the peace ... William Hargrove and Henry
> Simes who being duly sworn according to law declares that Neally Bybee was
> married to Mildred Wright on the 21 day of August 1837 by one Joseph R.
> Mallory a justice of the peace within & for the county & state aforesaid.
> That we saw the aforesaid Neally Bybee and Mildred Bybee then Mildred Wright
> joined in marriage that we saw the aforesaid Neally Bybee die and saw him
> berried ... we know that the aforesaid Mildred Bybee to be the lawful wife and
> widow of Neally Bybee who was a pensioner upon the Missouri Roll ..."

Same witnesses, different day (11 Dec 1855), adds the officiant's name
(Joseph R. Mallory J.P.) and the "Missouri Roll" identity. Page 49 is its
oath/certification continuation ("Sworn to and subscribed to on the day and
year first above writen...").

## 4. BYBEE IDENTITY QUESTION (ahn 8/9 line; conflicts L018 / C043 / C046)

What the file itself says it does NOT contain — Bureau of Pensions letter
(A.D. Hiller, Executive Assistant to the Administrator), 6 March 1940, pages 20-22.

Page 21 — https://catalog.archives.gov/id/54133232?objectPage=21&objectPanel=transcription :
> "He gave his age then as sixty-nine years, but did not state the date and place
> of his birth, nor the names of his parents. In April 1834, he moved to live in
> Monroe County, Missouri. He died in November 1841 in that county."
> "This soldier married August 21, 1837, in Monroe County, Missouri, Mildred
> Wright; the names of her parents were not given. They were married by Joseph R.
> Mallory, a Justice of the Peace; the soldier's name was recorded then as Neayly Bybee."
> "This soldier referred to his sister who lived in Fluvana County, Virginia, in
> 1783, but did not state her name; she was deceased in 1832."
> "No reference was made to children of this soldier."
> "In 1855, William Hargrove and Henry Sims, of Monroe County, Missouri, stated
> that they were present at the marriage of Neilly Bybee and Mildred Wright. ...
> No relationship between these persons and the soldier's family was stated."

Page 22 — https://catalog.archives.gov/id/54133232?objectPage=22&objectPanel=transcription :
> "Berry Tally and Martha H. Tally of Andrain County, Missouri, made affidavits
> in behalf of Mildred Bybee, in 1855, but did not state any relationship to this
> soldier's family."
> "Mildred Bybee / Certificate #5636 / Issued January 16, 1856 / Rate $60 per
> annum / Commenced February 3, 1853 / Act of February 3, 1853 / Missouri Agency."

Consequence for L018 (disputed father, David vs John Jr.): W.8184 nowhere names
Neilly's parents, children, or any kin relationship of the witnesses.
THE FILE CANNOT RESOLVE THE FATHER QUESTION. The Fluvanna/Clark County deed
route named in L018 remains the test.

Page 20 — on the Cornelius/Benjamin query, and on C043's "seventy-one":
> "Reference is made to your letter in which you request the Revolutionary War
> record of Cornelius (or Benjamin) Bybee, from Culpeper County, Virginia, who
> received a pension in 1832, aged seventy-one years, Montgomery County,
> Kentucky... The records have been search and no claim for pension found based
> upon service of a Benjamin or Cornelius Bybee, variously spelled. The record
> has been found, however, of Neilly (Nealy) Bybee who was a pensioner of Clark
> County, Kentucky, in 1832, and later received his pension in Monroe County,
> Missouri. His record may be that of the soldier, Cornelius, in whom you are interested."

So the "aged seventy-one years, Montgomery County" describes the man MRS. GORDEN
ASKED ABOUT (a Gwathmey-style Cornelius/Benjamin entry) — it is NOT a statement
about Neilly. The same letter then reports Neilly's declaration age as
sixty-nine (page 21). C043's two positions are therefore not two claims about
one man: 69 is Neilly's own sworn age; 71 belongs to the queried
Cornelius/Benjamin, for whom the VA found no pension claim at all.

## 5. C046 (Tally witnesses, Martin vs Martha) — crowd transcription of the bounty-land affidavit

Page 19 — https://catalog.archives.gov/id/54133232?objectPage=19&objectPanel=transcription :
> "We Berry Tally and Martha H Tally residents of Andrews County in the State of
> Missouri upon our oaths declare that the foregoing declaration was signed and
> acknowledged by Mildred Bybee in our presence ... that we say the aforesaid
> Nealy Bybe die ... / Berry Tally / Martha H Tally x her mark"
> certified by "Geo. F. Palmer", Monroe County.

The crowd transcription reads MARTHA H. TALLY (by her mark), matching the Monroe
County Court certified copy quoted in sources.json (page 15) — against the 3 Sep
controlled engine read "Martin H. Talby" of saved image media/247 (page_00296).
The correspondence between media/247's 00296 image and objectPage 19 is plausible
but NOT verified here. Either one page was misread, or two Tally documents
exist; page 19's text is now on file for a re-read against its image.

## 6. Other pages of note (full text in scratch/nara_w8184/page_NN.md)

- pages 07-12: Neilly's own 1832 declaration, Clark Circuit Court, Kentucky (matches sources.json images 7-12).
- page 18: Mildred's JP declaration, 1 Oct 1855: "married to the said Nealy Bybee on the 21 day of August AD 1837 in the County of Monroe and State of Missouri by one Joseph Mallery ... her name before her said marriage was Mildred Wright ... her said husband died in Monroe County ... in November AD 1841".
- page 23: attorney letter, Paris Mo, 15 Jul 1855: "the case of the widdow of Neal Bybe who was a pensioner, and a Revolutionary soldier."
- page 37: Pension Office brief: "Marriage proved by certified transcript from the County Court records. It took place Augt. 21. 1837. Husband was paid at 4th Sept 1841 ... and died in November following. Identity of the claimant ... proved by William Hargrove and Henry Sims."
- page 40: "35,827" (bounty-land warrant number; page 21: "#35827 ... one hundred sixty acres" under Act of March 3, 1855).
- page 41: certificate No. 6078 admission (matches sources.json image 41).
- page 46: Mildred's 8 Jul 1865 Audrain County application for a new certificate (#5636 lost "at or near Mexico in the County of Audrain" in March 1865); identity witnesses John W. McRoberts Jr & Edward C. Wilson; "Mildred Bybee x her mark".
- page 55: the OTHER soldier in the 1940 Gorden query: "Augusta Co. Va. enlisted at Staunton Va. Feb. 1, 1766, served 11 months, as wagoner in Capt. John Hayes Co ... Pension Certificate No. 3075" (Joseph Taylor, cert #2075 per page 20's text).

## 7. Spelling variants across all 64 transcriptions

Surname: "Bybee" throughout; shortened "Bybe" on pages 19, 23, 48 ("Mildred Bybe" on 48).
Given name: Neilly (most pages), Nealy (13-15, 18-20, 27-28, 33-34), Nealey (03, 29),
Neal (23), Neally (26, 48, 51), Nealley (11), Nelly (14), and the recorded marriage
entry "Neayly Bybee" (21).
NO "Biby", "Bibee", or "Bebe" appears in any of the 64 transcriptions of this file.
