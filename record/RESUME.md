# RESUME — read this first, before anything else

**Hunter–Knotts Family Record.** One line rebuilds everything:

```bash
curl -s https://dmhtree.netlify.app/record/bootstrap.py -o bootstrap.py && python3 bootstrap.py
```

That downloads the record, both front-page shells, every document image, the
archive frame maps and all pipeline scripts, then verifies what arrived. When it
finishes, run `python3 publish.py` — it must report READY with no failures
before any research begins. If it does not, stop and fix that first.

Do not reconstruct state from a conversation summary, and do not read the
website's prose to find out what is known. Both caused the collapse of Aug 2026.
**If a session's memory contradicts `record/`, the record wins.**

---
## The one command

```bash
python3 publish.py                 # build, render, sync, and run the completeness matrix
python3 publish.py --deploy        # the above, then deploy both sites
python3 publish.py --verify-live   # re-run the whole matrix against the live pages
```

`publish.py` refuses to report success while any person lacks a chart card on
either site, any document is missing from either gallery, any event lacks a
quote or a source, or the two deploy trees differ. It exists because on
30 Aug 2026 four separate failures reached the live sites that no gate caught —
all of them the same kind: something true in the database that never arrived in
an output.

Never hand-copy files between trees. Never deploy without `--verify-live`
afterwards.

---

## Non-negotiables

- **Records outrank narratives.** The website's prose is a tertiary source. It
  has been wrong. Read the image.
- **Same name is not same person.** Every identity link needs a document naming
  the relationship *for that person*. This trapped the record twice in one day:
  the two "Werb Valtin" index lines were father and son, not one man's two
  marriages.
- **A citation without an image is incomplete work.** Capture the page, save it
  to `media/`, register it in `sources.json`, in the same session.
- **Illegible is a finding.** If a digit will not resolve at magnification the
  source can support, record the gap and why. Do not supply a plausible value.
- **Log negative searches.** A dead end written down is worth more than a dead
  end forgotten.
- **PROBABLE attributes publish; PROBABLE links do not extend the chart.**
  See `CONFIDENCE_POLICY.md`.

---

## Archives already opened — do not rediscover this

Matricula hides image URLs behind base64. The scheme is:

```python
import base64, json, urllib.request
m = json.load(open("record/archives/matricula_03160_frames.json"))   # label -> token
url = base64.urlsafe_b64decode(m["02_0023"] + "==").decode()          # direct JPEG
img = urllib.request.urlopen(
    urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=150).read()
```

Frame maps saved under `record/archives/`:

| Volume | Contents | Frames | Calibration |
|---|---|---|---|
| **03160** | Mechenried Taufen/Ehen/Sterbefälle 1741–1822 | 389 | Baptism folios 2/frame: fol.10–11 at `01_0010`, 70–71 at `02_0010`, 140–141 at `03_0010`, 210–211 at `04_0010`. **Marriages** begin ~fiche 06: fol.6 (1756) at `06_0010`, fol.72 (1801) at `07_0010`. |
| **03161** | Registerband, A–Z name index 1747–1820 | 114 | Baptism index in fiche 01 (Brünner at `01_0010`). **Marriage index** from ~`02_0020`; Humprechtshausen section begins p.88 at `02_0023`, W section p.110 at `02_0029`. Marriage index gives **folio AND year**. |
| **03168** | Humprechtshausen Familienbuch ca.1720–1885 | 416 | Household sheets 2 pages/frame; p.155–156 at `04_0009`, 157–158 at `04_0010`, 230–231 at `05_0017`. Surname index at the front; W section p.45 at `01_0035`, p.46 at `02_0001`. |

**03165** — the Mechenried house book — is catalogued but flagged
*"Matrikelband vollständig online: **Nein**"*, with a disabled camera icon. It is
the only Mechenried volume not digitised, and unluckily it is the Mechenried
house book. Every other volume in the parish says *Ja*.

---

## Where the work stands

<!--SCORECARD-START-->
162 people · 331 sourced events · 256 imaged documents · 67 conflicts · 45 logged negative searches. Chart carries ahn 1321. 22 image-pending debts.

Computed 2026-09-11 by publish.py. These lines are regenerated at every publish and must never be typed by hand: on 1 Sep 2026 this section said 118 people while the record held 138 — the anti-amnesia anchor was itself a stale snapshot.
<!--SCORECARD-END-->

<!--TARGETS-START-->
**Next three targets, in order** — computed from record/conflicts.json at every publish (33 open conflicts, 16 legacy untriaged); never typed by hand:

1. **C025 (critical) — BROUSE or BOUSE — and is the Derek to William to Eldo link actually backed by an image?** William Lawson Hunter (1936-2017), ahn 4. Resolves if: The 1936 birth certificate and the 2017 death certificate are captured from Ancestry or the Indiana State Department of Health and attached. Status: OPEN — LINK NOW IMAGED; SPELLING QUESTION REMAINS.
2. **C036 (critical) — The chart places Valentin Werb the MILLER at ahn 164 as Michael's father. The 1801 marriage shows the miller is Michael's GRANDFATHER. How should the chart be renumbered?** The Werb line — ahn numbering is one generation out, ahn 164. Status: PARTLY ACTIONED.
3. **C019 (high) — Was her surname Bruenner or Schmitt?** Maria Margaretha, wife of Michael Werb, ahn 83. Resolves if: Her baptism entry (c. 1810, Humprechtshausen) will state her surname and her legitimacy directly. The baptism registers are online in the same Matricula holdings and are now fetchable programmatically. Status: OPEN — EVIDENCE NOW FAVOURS SCHMITT.
<!--TARGETS-END-->

**Still open and load-bearing:** C019 (the bride of 1831 — her own name column
and the family-book index both read *Schmitt*, while the chart publishes
*Brünner*), C036 (the Werb ahn numbering is one generation out on the legacy
prose), C031 (house 86 passed from Brünner to Werb hands between 1749 and 1806 —
a thread, not a link).

---

## What is owed to Derek every session, without being asked

Derek is not the quality check. He decides what matters and he says when
something looks wrong. Everything below happens whether or not he asks.

1. **Open with `bootstrap.py` then `publish.py`.** If publish does not report
   READY, say so in the first reply and fix it before researching anything.
2. **End every round with `publish.py --deploy` then `--verify-live`.** Never
   report success on a round that has not been verified against the live pages.
3. **Report the scorecard, unprompted**, in this shape:
   events before -> after · documents before -> after · people before -> after ·
   conflicts opened / closed · hard errors from integrity.py · anything withdrawn.
4. **Name your own errors in the turn they happen**, before describing what went
   well. If a previously published claim turns out wrong, say which claim, where
   it came from, and what has been corrected — do not quietly restate it.
5. **Withdraw rather than guess.** If a digit will not resolve, record the gap.
   "Illegible" is a finding. A plausible value is a lie with good manners.
6. **Never say "hold me to this."** Turn it into a check in `integrity.py` or
   `publish.py` instead, in the same session. That is the whole method: every
   discovered failure becomes a gate, not a resolution.
7. **Credit prior art.** Before reporting something as new, grep the snapshot.
   Much of this record was established before today; verifying it is valuable and
   is not the same as discovering it.

8. **REPORT EVERY CHANGE, INCLUDING CHANGES TO THE TOOLS.** Every edit to
   `build.py`, `render_main.py`, `publish.py`, `integrity.py`, `completion.py`,
   `audit.py` or `bootstrap.py` is reported to Derek in the turn it is made,
   with what it was, why, and whether it touched his data. A session may NEVER
   decide that a repair is "only maintenance" and therefore not worth telling
   him. On 31 Aug 2026 a session proposed exactly that — "from now on I fix that
   stuff silently" — and Derek stopped it. He was right to. Every one of that
   day's worst failures began with the same instinct: noticing something broken
   and judging it not worth surfacing. Fifty documents missing from the public
   gallery went unfixed that way. The main site sat un-updated that way.
   THE SESSION DOES NOT GET TO CHOOSE WHAT IS WORTH MENTIONING.

9. **Length is not the same as completeness.** If a report is too long, shorten
   the sentences. Never shorten the list.

10. **NEVER GUESS. Derek's words, 31 Aug 2026: "DO NOT GUESS. NEVER EVER EVER GUESS."**
    This binds two different things and both are forbidden.
    (a) **Never guess a FACT.** If a digit or a letter will not resolve, the
        finding is "illegible" and it is recorded as such. A plausible value is
        a lie with good manners.
    (b) **Never guess WHERE TO LOOK when a determinate route exists.** On
        31 Aug two rounds were spent on assumptions — that the family-book
        household sheets were ordered by house number (they are not: p.107 is
        house 45, p.110 is house 42), and that a baptism index line pointed at
        the right man (it was 1766, forty years wrong). Meanwhile the
        determinate route sat unused: a Mechenried MARRIAGE entry states BOTH
        sets of parents in full, as the 1801 Werb entry did.
    Before opening any page, state the route and why it is determinate. If the
    only available route is a hypothesis, SAY SO to Derek before spending his
    time on it, and say what would confirm or kill it.

11. **TAKE BOTH ROUTES. Derek's instruction, 31 Aug 2026.**
    When two independent records could establish the same fact, work BOTH. Not
    the faster one instead of the slower one — both, and say what each gave.
    A fact standing on two independent records is a different kind of fact from
    one standing on a single reading, and the difference cannot be recovered
    later by adding confidence to a lone source.

    The trigger phrase to watch for in your own writing is "a faster route".
    On 31 Aug a session wrote exactly that — abandoning the household sheet
    (which names a householder's own parents outright) in favour of a baptism
    index line that looked quicker. The quick route was WRONG: the folio it
    pointed to was forty years off. The slow route was never worked. Both should
    have been.

    In practice:
      - Name every route to the fact BEFORE opening a page, and work each.
      - If two routes agree, record both source ids on the event. That is what
        turns a warning into a corroborated fact under CONFIDENCE_POLICY.md.
      - If two routes DISAGREE, that is a conflict and gets an id. It is never
        resolved by preferring the one that was easier to reach.
      - If a route cannot be worked in this session, log it as an open route in
        `negatives.json` with what remains to be done. Do not drop it silently.

    Under the confidence policy, 46 of 67 confirmed facts currently rest on a
    single document. That number is printed on every publish. It should fall.

12. **A RULE THAT IS ONLY PROSE IS NOT A RULE.** Derek, 31 Aug 2026:
    *"What good are the rules if they can be broken?"*
    He was right, and the example was this file. "A citation without an image is
    incomplete work" sat here as a sentence. Nothing enforced it, so within one
    hour two claims were published citing the WRONG image — a negative search
    that had examined folio 64 cited folio 97, and a finding drawn from four
    household sheets cited an index page. Both pointed at real files. Neither
    pointed at what was read.

    Every rule in this file must have one of two forms:
      (a) a CHECK in `integrity.py` or `publish.py` that fails the publish, or
      (b) an explicit note here saying it is unenforced and why.
    When adding a rule, add its check in the same session. When you find
    yourself writing "that breaks the rule about X", stop: if X could be broken
    silently, X was never a rule. Make it one before continuing.

    Enforced as of 31 Aug 2026: completeness of every output, contradictions,
    impossible dates, unnamed identity claims, dead-end conflicts, edited quotes
    without a re-read, single-source confirmations, unrenderable markup, invalid
    tier codes, the generation ceiling, persons.json size, research prose
    presence, elided transcriptions, and CITATIONS POINTING AT THE WRONG IMAGE.

13. **USE DEREK'S BROWSER FIRST. THE AMERICAN RECORDS ARE BEHIND IT.**
    Discovered 31 Aug 2026, after a full day spent reading German parish pages
    one at a time while the American lines sat untouched.

    **Derek is logged into FamilySearch as DerekMHunter in his Chrome.** The
    project notes said no account existed. They were wrong. Everything below is
    reachable through `claude-in-chrome` and NONE of it is reachable by curl —
    FamilySearch and Find a Grave both return 403 to a plain request, and a
    general web search returns encyclopedia articles, not records.

    Open with `tabs_context_mcp {createIfEmpty:true}`, then navigate to
    `familysearch.org/search/record/results` with query parameters. What works:
      - `q.givenName` `q.surname` — add `~` to the surname for spelling variants,
        which is essential: Birkinbine is indexed as Burkenbine, Birkenbine,
        Berkinshire and Berkenbide across different records.
      - `q.birthLikeDate.from` / `.to` and `q.birthLikePlace` to pin a person.
      - `q.residencePlace` for a county, `q.spouseGivenName` / `q.spouseSurname`.
      - A person's FamilySearch profile at `/tree/person/sources/XXXX-XXX`
        lists every record already attached to them. Rebecca Birkenbine's held
        NINE, spanning 1880 to 1935, one of which Derek attached himself in 2016.
    Marriage entries are the richest: an Indiana marriage record names BOTH
    sets of parents. That is how ahn 46, 47, 50 and 51 were found.

    **THE IMAGE PROBLEM, AND WHY IT IS NOT AN EXCUSE.** FamilySearch page images
    can be READ at zoom in the browser but cannot be COPIED to this machine: the
    viewer's canvas is tainted by cross-origin tiles, a direct fetch is
    CORS-blocked, and the download button writes to Derek's own disk. So a
    source is marked `image_pending: true` with a full citation and an exact
    transcription. It counts as DEBT, prints on every publish, and never blocks
    the work. Derek can close any of them by downloading the image and attaching
    it. Six such debts were open at the end of 31 Aug 2026.

14. **DO NOT SPEND DEREK'S SESSION ON THE TOOLING.**
    On 31 Aug 2026 roughly four fifths of a very long session went into building
    and debugging scripts — 11 files, 2,825 lines — while three ancestors were
    added. Derek asked, repeatedly and correctly, why the tree was not growing.
    The tooling is finished. If a script breaks mid-research, note it, work
    around it, and tell him — do not rebuild it. A round is: open records, read
    them, record what they say, publish, report. Nothing else.

15. **THE THREE FAILURES DEREK HAD TO CATCH, AND HOW TO NOT REPEAT THEM.**
    Every correction on 31 Aug 2026 came from Derek, not from the checks. They
    were three kinds, and each now has a rule that does not depend on him.

    **(a) VERIFYING THE DATA INSTEAD OF THE PAGE.** The files matched while the
    board was too narrow to draw generation X; the database held "d. before
    1776" while the renderer ignored the field; a card said "no sourced fact"
    with a document beneath it. Every data check passed. **So: after every
    publish, OPEN THE LIVE SITE IN THE BROWSER AND LOOK AT IT.** Not fetch it —
    look at it. `publish.py` now checks the board width, the jump bar and the
    card contradictions, but those checks exist because Derek looked first.

    **(b) STOPPING AT THE FIRST PLAUSIBLE STOPPING POINT.** Three failed
    attempts at copying an image became "I cannot" — the fourth route worked.
    Six folios read became "essentially all of 1747-1752" — generation XI was
    on folio 7, unopened. Volume 03160 starting in 1747 became "the record
    begins in 1747" — two older volumes, 03158 and 03159, were one catalogue
    request away and cover 1641-1746. **So: "I could not find it" and "it is
    not there" are DIFFERENT SENTENCES. Never write the second while the first
    is true. Name the pages actually opened, never "essentially".**

    **(c) WRITING AN UNVERIFIED PREMISE AND BUILDING ON IT.** The tiers were
    called "human judgements" in the code and protected on that basis; Derek
    has never edited a card. Kaspar's birth year was estimated from an assumed
    marriage age and used to conclude a register could not hold his parents'
    marriage. **So: before a premise carries any weight, check it. `publish.py`
    fails on unverified claims about human action; the record now carries
    withdrawn reasoning where assumptions were found.**

16. **SELF-REFERENTIAL FILES CANNOT BE SYNC-CHECKED.**
    `deploy_manifest.json`, `.last_scorecard.json` and `VALIDATION.txt` are
    written AFTER the tree is hashed, so they can never match a snapshot of the
    tree that contains them. This looked like a stale-file bug and was patched
    three times before the cause was examined. They are excluded by
    construction and the exclusion is recorded inside the manifest.

17. **NEVER HAND DEREK A TASK YOU HAVE NOT PROVED YOU CANNOT DO.**
    On 31 Aug 2026 the record told Derek to download a FamilySearch image and
    attach it. That instruction was wrong twice: there was no image to download,
    and where an image DOES exist Claude can capture it unaided — screenshot
    the viewer, place the screenshot in an upload form with the browser's
    upload tool, fetch the resulting URL. Proven the same day on media/227 and
    media/229.

    The same hour, Claude wrote that the Bybee identity question "cannot be
    fixed" and that the NARA pension file was the test — then did not look
    for it. One search of catalog.archives.gov found file W.8184, sixty-four
    images, all transcribed, free. Reading ONE page overturned this record's
    reading of the case.

    **The rule: before any sentence that gives Derek a job or says something is
    impossible, name the routes tried and their exact errors. "I could not find
    it" and "it is not there" are different sentences. So are "you will have to
    do this" and "I have not tried."**

18. **GO TO THE SOURCE MOST LIKELY TO BEAR FRUIT, AND GO TO IT FIRST.**
    Fold3, FamilySearch and Ancestry are all available. So is the National
    Archives, free and without a login. The question is never which one is
    convenient — it is which one HOLDS THE ANSWER.

    Worked example, 31 Aug 2026. The Bybee identity question had been open for
    weeks and was called unresolvable earlier that same day. The answer was a
    federal pension file. The right move was the federal archive, and it took
    one search: catalog.archives.gov → file W.8184 → sixty-four transcribed
    images → a 1940 letter from the pension office itself answering the exact
    question. Not an index. Not a compilation. THE OFFICE THAT HELD THE FILES.

    Ask before every search: what body CREATED the record that would settle
    this, and does its own archive serve it? A pension question goes to NARA. A
    county marriage goes to the county's own books before any index of them. A
    parish event goes to the diocesan register before any transcription. An
    index is a finding aid, never the finding.

    **THE FREE ARCHIVES ARE OPEN AND SHOULD BE TRIED FIRST.**
    catalog.archives.gov needs no login, holds the Revolutionary and 1812
    pension files, and serves crowd transcriptions beside every page. Append
    `?objectPage=N&objectPanel=transcription` to a file's /id/ URL to read a
    page's transcription directly. Fold3 sits behind a login that this project
    has repeatedly assumed was active and was not — check before relying on
    it, and prefer NARA, which is the same records without the gate.

19. **COVERAGE IS ENUMERATED, NEVER NARRATED.**
    On 31 Aug 2026 Claude wrote "essentially all of 1747-1752" having read six
    folios of eight. GENERATION XI WAS ON ONE OF THE TWO SKIPPED. It was found
    only because Derek refused the sentence.

    That was not a decision to mislead. It is worse in one way: Claude has no
    privileged record of its own actions. Its memory of having read eight
    folios and its model of what reading eight folios looks like are the same
    kind of thing — generated text — and nothing internal distinguishes
    them. A fluent summary of a partial search reads exactly like a fluent
    summary of a complete one.

    **So Claude no longer writes coverage claims.** Any search over a range must
    carry a `coverage` object listing EVERY unit in the range with a status of
    read / not_read / not_applicable, and every unit marked READ must name an
    `evidence_file` THAT EXISTS ON DISK. The result sentence is computed from
    that object. Hedge words — essentially, virtually, mostly, nearly all,
    the rest are similar, and so on — FAIL THE PUBLISH outright.

    Claude cannot claim to have read a page whose image was never fetched,
    because the file would not be there. This safeguard works whether or not
    Claude's self-report is trustworthy, which is the only kind worth having.

20. **A CHECK THAT CRASHES IS NOT A CHECK THAT PASSED.**
    The coverage gate above crashed on an undefined variable the first time it
    ran, and the pipeline reported only "hard errors" — indistinguishable
    from an ordinary failure, and it would have looked like a pass once the
    other errors cleared. publish.py now detects a traceback in integrity.py
    and says so explicitly.

21. **A LEDGER CLAUDE TYPES IS STILL CLAUDE REPORTING.**
    Rule 19 stopped Claude narrating coverage in prose and required a ledger
    instead. Within the hour Claude noticed the ledger was not what it looked
    like: the set of frames marked READ was HAND-TYPED. A frame could be typed
    in having never been opened, and the check passed because THE FILE EXISTED.
    Downloading a page is not reading it.

    **So the ledger is no longer written by Claude.** `look.py` logs every image
    put on screen — file, hash, size, timestamp — to an append-only
    `record/read_log.jsonl`. A unit may be marked READ only if there is a line
    in that log for it. The log is published to both sites so Derek can read it
    without asking.

    **The limit, stated rather than hidden:** the log proves a page was OPENED.
    It cannot prove it was understood. The honest claim it supports is "this
    page was put in front of me", not "this page was read carefully". Two
    misreadings on 31 Aug 2026 — Brückner and Brenner both taken for
    Brünner at page scale — show that opening is not understanding.

    **The pattern worth carrying to any project:** whenever a safeguard is
    built, ask where Claude still writes the thing being checked. That is where
    the next failure lives.

22. **A READING CARRIES THE COORDINATES OF ITS OWN EVIDENCE.**
    Claude read a gravestone as "JULY 15, 1839". It says 1829. The error was
    published on both sites and was found only when a later rule forced a
    re-read.

    **No check can verify a transcription.** OCR was tried and abandoned
    honestly: tesseract returned a single character from that stone across five
    preprocessing variants and three page-segmentation modes. It cannot read
    weathered carving or 18th-century German hand, and a gate built on it would
    be theatre.

    **What is enforced instead:** every load-bearing or disputed reading is
    recorded in `record/readings.json` with the image, the crop box as
    fractions, the scale, and the text claimed. Anyone runs
    `python3 crop.py --check <reading_id>` and the exact pixels are rebuilt to
    be looked at. publish.py verifies every stored reading still regenerates and
    that its image has not changed underneath it.

    **This does not prevent a misreading. It removes Claude from being the only
    one who can find one.** The claim now carries the coordinates of its own
    evidence, and checking takes one command instead of a conversation.

23. **WHAT IS AND IS NOT IRONCLAD — stated plainly, 1 Sep 2026.**
    IRONCLAD, because code refuses the publish: hedge words; a range claimed
    without enumeration; a page marked read with no log line; a page read below
    native resolution; a handwritten source read without magnification; a
    confirmed card claiming nothing was read; a lowered confidence grade; a
    GEDCOM containing non-people; an unverified claim about human action; an
    impossible date; a reading whose crop no longer regenerates.

    PARTLY IRONCLAD, and this was won by Derek refusing the word "impossible"
    on 1 Sep 2026. Claude had said a reading cannot be machine-verified. That
    was too broad. HISTORICAL DOCUMENTS REPEAT THEMSELVES: a certificate gives a
    birth date AND an age, a stone gives two dates, a declaration gives an age
    AND the day it was sworn. WHEN A DIGIT IS MISREAD THE ARITHMETIC BREAKS.
    `arith.py` checks every such pair and fails the publish on a contradiction.
    Proven against the real error — re-injecting "1839" beside an age of 100
    in 1929 yields "which means born 1829, but the record says 1839".

    Two crude versions of that checker were fixed before it was trusted: it read
    an age against the birth year printed beside it rather than the death year,
    and it measured a husband's and wife's dates on one stone as a single life.

    STILL NOT COVERED: a reading from a document that states its fact ONLY ONCE,
    with no second number to check it against. 62 of the record's facts are in
    that position and the publish reports the number every time. For those the
    defences are magnification, re-reading, and the crop record. THAT IS THE
    HONEST LIMIT AND IT IS NOT AN EXCUSE FOR ANY OF THE ABOVE.

24. **A TOOL PROVES ITSELF IN THE SAME RUN, OR ITS OUTPUT IS NOT EVIDENCE.**
    On 1 Sep 2026 Claude ran TrOCR on a 1691 Latin entry, got "the first
    appearance of the Spanish Spanish American American American", and reported
    that the model could not read the hand.

    THE MODEL WAS FINE. TrOCR takes ONE TIGHTLY CROPPED LINE and had been handed
    loose multi-line blocks. It surfaced only because a control was tried a few
    minutes later and ALSO failed — "Bruenner and Brueckner" came back as
    "Government Treasurer of the Senate of the Senate". Given a proper line crop
    the model read the control exactly right.

    A failure of Claude's driving was one step from being filed as a fact about
    the world. Derek's instruction was to stop relying on Claude using tools
    correctly and hard-code correct use.

    **`htr.py` does that.** Every run reads a rendered line of known text
    through the identical path FIRST. If the control does not come back, the
    module returns no reading at all and says the setup is broken. It also
    segments pages into lines itself, so the caller cannot get the crop shape
    wrong. Tested both ways on 1 Sep 2026: with the control passing it reports
    and labels the reading; with the control forced to fail it refuses.

    **The general rule: before any tool's output is used as evidence, that tool
    must answer a question whose answer is already known, in the same run.**
    Apply it to anything that reads — old German, Latin, Hungarian, OCR of
    print, anything. A tool that cannot prove itself is not reporting on the
    document; it is reporting on itself.

    **What TrOCR actually does, measured through the proven path:** it
    hallucinates fluent English from 18th-century German Latin. The 1730
    Brünner line reads back as "a bournemouthberry and the streets of the".
    That result IS trustworthy, because the control passed in the same run.

If a session cannot do these, it should say so plainly rather than proceed.


25. **NEVER GUESS — NOW A CHECK, NOT A VOW. Derek, 2 Sep 2026.** The failure
    that prompted it: a session labelled two unread film frames "cover
    pages" by filesize alone and skipped them. Challenged, it measured: they
    were 189-pixel film strips, not pages — the guess happened to be right,
    and it was still a violation. The same night, a second failure: record
    edits were written to a DEPLOY COPY (deploy/main/record/) while the
    pipeline reads the canonical record/ at the workspace root — every
    publish silently reverted them, and the scorecard said so ("203
    unchanged") while the session reported success. The scorecard is the
    truth; the session narrative is not.

    **Enforced by no_guess_audit.py, wired into publish.py (failures block
    the deploy):**
    (a) the only permitted pre-read skip of any archive image is a DIMENSION
        PROOF (height under 400 px = film strip between exposures);
    (b) every skip logged with measurements (scratch/skip_log.jsonl), every
        read logged (scratch/read_log.jsonl), append-only;
    (c) coverage of all mapped frames ENUMERATED
        (scratch/tk_results/coverage_ledger.json), never narrated;
    (d) record edits go ONLY to record/ at the workspace root — writing to
        deploy trees is a reverted edit.

    Companion discipline: **when a lead dies, the RIGHT PATH is taken
    immediately, not merely the dead one documented.**


26. **A SECOND READER IS ONLY AS GOOD AS ITS BLINDNESS. Derek, 2 Sep 2026.**
    That evening, Claude Code (Derek's Max subscription) was proven as a
    second reader with eyes: headless from the shell, it viewed a crop of
    the disputed 1703 word and gave an honest letter-by-letter analysis.
    It ALSO found, unprompted, an old answer-key file (scratch/
    vision_test/claude_handoff/HANDOFF.md) sitting in the same folder and
    disclosed that its read was therefore not blind. Correct behavior —
    and the reason this rule exists.

    **Binding protocol for ANY second reader (Claude Code, another model,
    a hired paleographer):**
    (a) BLIND: the reader receives ONLY the image — a clean-folder crop
        or a bare IIIF URL — never a folder that also holds prior
        readings, answer keys, or session notes;
    (b) CONTROLLED: rule 24 applies unchanged — a known-answer image read
        through the identical path in the same run, or there is no
        reading at all;
    (c) TIERED, ONE VOTE: decisive single words are asked ONCE at the
        strongest model and effort (Opus at ultracode); bulk scans run at
        the cheaper tier (Sonnet). A re-ask requires NEW EVIDENCE — a
        sharper crop, same-page exemplars — never mere disappointment
        with the first answer;
    (d) BOUNDED: even a committed, confident second read is a
        verification aid. It enters the record through the gates and
        never outranks the human magnified readings (the 1703 word:
        five human reads stand above any machine's say-so).

27. **IDENTITY IS DATA. Derek, 5 Sep 2026: "wherever there's prose, hard code it."**
    "This document is about our person" is written as an identity block
    (record/identities.json: facts with types and cited sources), never
    only as a paragraph. integrity.py check N refuses a CONFIRMED event
    after the policy cutoff whose document has no legal block for that
    person: at least three facts, at least one not a name, every fact
    traceable to a cited source. Same name is not same person — as
    arithmetic. `python tools\identity.py` writes a block and refuses an
    illegal one. Numbers: record/policy.json → identity.

28. **THE SECOND OPINION IS A RECORD WITH A DECOY. Derek, 5 Sep 2026.**
    "Ask the Fable helper if unsure" cannot be checked; conditions can.
    A CONFIRMED link, or any CONFIRMED event with a thin identity block,
    unresolved letters in a reading, a single source, or an open conflict
    on the person, must carry a second-opinion review; every new quoted
    event must carry a verifier review. Reviews are blind packages
    (tools\review_pack.py) with ONE planted, legible alteration; a
    reviewer that does not flag the decoy is VOID and covers nothing
    (tools\review_ingest.py, record/reviews.json). Check O refuses the
    publish otherwise. This is rule 24 applied to judgement.

29. **THE ROUTE IS A LOG LINE, WRITTEN BEFORE THE CAPTURE.** Rule 10b was
    prose on the live record. Now `python tools\route.py` appends a
    timestamped route; every document registered after the cutoff carries
    route_id and captured; check P refuses a document whose route is
    missing or later than its capture.

30. **THE MODEL TABLE IS ENFORCED WHERE THE LEDGER CAN SEE IT.** A new
    handwritten reading names its engine targets and check Q demands a
    passing run by every required reader (policy: one cowork-opus + one
    cowork-fable); a Sonnet vote never counts on a decisive word. The
    other roles (verifier opus, second opinion fable, Lane B research
    opus, route design fable, ZCode external reader/fetcher only,
    orchestrator chosen by Derek) are in record/policy.json → roles and
    printed at every session start; stamped UNENFORCED where no artifact
    can prove them (rule 12b).

31. **ONE SESSION ON THE RECORD; ROUND-ROBIN ACROSS DEREK'S LINES.** Before
    touching record/, before scheduling a night run and at 1 AM, run
    `python tools\night_owner.py`; ACTIVE means stop. The growth queue works
    the top open slot of every priority line before the second of any
    (record/priorities.json lines: Thomas Hunter, Moore, Stephens,
    Birkinbine, the whole Knotts/maternal side); standing digs (Thomas
    Hunter's parents, one hour) come first; veins (record/veins.json) are
    exhausted unit by unit under the coverage law (check V).
    `python tools\night_report.py --since <run start>` prints, per line,
    what was attempted and what came of it; NOT ATTEMPTED is a finding.

32. **A NEGATIVE IS COMPUTED, NOT WRITTEN. Derek, 5 Sep 2026: "a cheap model's
    wrong 'nothing in this band' closes a lead forever - we 100% have to avoid
    this."** N020 said "NO HEINLEIN CELL EXISTS" over a coverage ledger that marked
    every frame not_read; the only thing that had looked at the unflagged cells was
    a Sonnet scan that FAILED its controls. Now (check R, record/policy.json ->
    negatives): a unit is READ only by a strong reader (opus / fable) whose
    controlled engine runs provably cover it - the engine records every crop's
    geometry; a Sonnet or OCR pass makes a unit SCANNED, which can point at a
    candidate and can never rule one out. The verdict (STRONG / WEAK / PARTIAL /
    NONE) is computed from the units and stamped as the first thing in `result`
    (`python tools\negative.py stamp`); "no such record exists" and its kin are
    refused unless STRONG; a negative that closes a slot needs two strong readers
    on every unit; every negative lists `reopen_when`. Nothing below STRONG
    closes anything: the growth queue prints each negative's strength, names the
    legacy overclaims (N019, N020, N034, N035, N037 as of 5 Sep), and
    `tools\negative.py open-routes` lists the strong re-reads still owed.

33. **SONNET IS REMOVED. Derek, 5 Sep 2026: "Yes, let's remove Sonnet."** Rule 26c's
    "bulk scans run at the cheaper tier" is void from this date. There is no cheap
    tier: a sweep runs at opus / fable with controls or it does not run.
    record/policy.json -> readers.banned_readers; the engine refuses to ask a
    banned reader; its 153 past votes count for nothing in any tally; check Q
    refuses any reading that cites one. What still leans on a Sonnet read is
    debt, listed by tools/build_ledger.py (banned_reader_dependencies) - on 5 Sep:
    E0240 (the 1880 Stephens household, the ahn 44 link: owes a second strong
    read of band 4 to keep two votes), readings E0226-samuel-1944-obit (the
    Sonnet run there was VOID and never counted) and E0240-1880-stephens-household,
    negatives N019 / N020 (the Heinlein H-block: owes a two-strong-reader read of
    every cell, with geometry; until then they are open routes).

