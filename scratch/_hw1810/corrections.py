"""Apply the corrections an adversarial pass found in my own wording.

The FINDING survives untouched - no Thomas Hunter is named in this will. What did
not survive is how I stated it. Five defects, three material, all mine:

 1. SCOPE. I wrote that the will "COUNTS its children ... three plus two, with
    five names given", as if it counted the testator's issue as a class. It does
    not. It performs TWO SCOPED counts - "three children by my FIRST wife" and
    "two SONS by my PRESENT wife" - which are not commensurable and never total
    anything. The exclusion still holds for every child of either named wife, and
    now says so with its residue named instead of hidden.
 2. FRIEND-NOT-A-KINSMAN. I relabelled a silence as the will's wording, and wrote
    on the reading that "that absence is the will's own wording rather than a
    silence" - which is exactly backwards. "My well beloved and trusty friend" is
    the period's stock executor formula and the same will styles Sarah "my well
    be loved wife". This one was already live on both deploy trees and flagged
    LOAD-BEARING, so it was actively steering other work.
 3. AGE FEASIBILITY. "on age alone any of them could have fathered a son in about
    1800" is a positive finding the will cannot license: capacity to act in
    October 1810 permits a birth as late as about 1789, i.e. age ELEVEN in 1800.
 4. "SIGNED IN HIS OWN HAND". Verified false at magnification: p306 body, all four
    names, the marks and the probate are ONE hand, the clerk's. Nobody signed this
    leaf - it is the register copy, which route RT0042 itself says.
 5. CENSUS AND LAYOUT. The person list omitted the testator (eleven, not twelve),
    and the flat transcription seated his mark after Hutcheson inside a list
    headed "wittnesses present". The leaf is in TWO COLUMNS and puts
    "Henry [his + mark] Hunter" in the right-hand signature column level with
    "wittnesses present". Both re-verified by eye before correcting.

Quote changes follow CONFIDENCE_POLICY: the images were re-opened (logged through
look.py as p305-lower-reread-ditto and p306-probate-reread-columns) and the
re-reading is named in the text rather than silently overwritten.
"""
import json
import os
import tempfile


def load(p):
    return json.load(open(p, encoding="utf-8"))


def write(path, rows):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".fix.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def sub(obj, field, old, new, label):
    val = obj.get(field) or ""
    if old not in val:
        print(f"   !! NOT FOUND ({label}): {old[:60]!r}")
        return False
    obj[field] = val.replace(old, new)
    print(f"   ok {label}")
    return True


# =====================================================================
# 1. record/negatives.json  -- N050
# =====================================================================
NEG = "record/negatives.json"
negs = load(NEG)
n050 = next(r for r in negs if r.get("negative_id") == "N050")
print("N050:")

SCOPED_GROUND = (
    "The will CLOSES TWO SUBSETS AND NO MORE: children by the FIRST wife (counted "
    "'three' in words, followed by '(to wit)' and exactly three names) and SONS by "
    "the PRESENT wife Sarah (counted 'two', two named). THESE TWO COUNTS ARE NOT "
    "COMMENSURABLE AND NEVER TOTAL ANYTHING: the will nowhere counts the testator's "
    "children as a class, nowhere says 'second wife' or how many times he married, "
    "carries no unqualified 'my children', and has no general residuary clause. "
    "An advanced child is still counted here - William, Charles and Peggy were "
    "advanced AND counted - so advancement opens no hole for a child of either "
    "named wife."
)

sub(n050, "result", "The will names ELEVEN people in all",
    "The will names TWELVE people in all, the testator included", "result: census count")

sub(n050, "result",
    "The will names ELEVEN people in all and enumerates its children by COUNT as "
    "well as by name - three by the first wife (William Hunter, Charles Hunter, Peggey "
    "Bartlet), two by the present wife Sarah (Nathan, Henry) - with the first count "
    "WRITTEN OUT IN WORDS, so the list is self-checking and cannot turn on a misread digit.",
    "", "result: old enumeration sentence (if present)")

sub(n050, "result",
    "THE TESTATOR IS THEREFORE EXCLUDED as the father of ahn 64.",
    "INFERENCE FROM THIS DOCUMENT, and not part of the reading-coverage grade above: "
    "THE TESTATOR IS EXCLUDED as the father of ahn 64 so far as this will can exclude "
    "anyone. " + SCOPED_GROUND + " TWO CASES THIS WILL CANNOT REACH, STATED RATHER THAN "
    "HIDDEN: (i) a child of a marriage between the first wife and Sarah, since the will "
    "never says how many times he married; (ii) a natural child, outside both counts by "
    "construction.",
    "result: scoped exclusion")

# ---- the text field ------------------------------------------------
sub(n050, "text",
    "EVERY PERSON THE WILL NAMES, AND WHAT EACH RECEIVED:\n"
    "  1. SARAH HUNTER",
    "EVERY PERSON THE WILL NAMES, AND WHAT EACH RECEIVED (TWELVE in all):\n"
    "  1. HENRY HUNTER, THE TESTATOR - named in the will's first line on page 304 ('I "
    "Henry Hunter of Jessamine county and state of Kentucky') and executing at the foot "
    "of page 306 by mark, 'Henry [his +] Hunter'. He devises; he receives nothing. NOT "
    "to be confused with item 4, his son of the same name.\n"
    "  2. SARAH HUNTER",
    "text: insert testator as item 1")

for old, new in [
    ("  2. NATHAN HUNTER", "  3. NATHAN HUNTER"),
    ("  3. HENRY HUNTER, son by the present wife, UNDER AGE",
     "  4. HENRY HUNTER THE SON, son by the present wife, UNDER AGE"),
    ("  4. WILLIAM HUNTER", "  5. WILLIAM HUNTER"),
    ("  5. CHARLES HUNTER", "  6. CHARLES HUNTER"),
    ("  6. PEGGEY BARTLET", "  7. PEGGEY BARTLET"),
    ("  7. SAMUEL HUNTER", "  8. SAMUEL HUNTER"),
    ("  8. JACOB HUNTER", "  9. JACOB HUNTER"),
    ("  9. PHILLIP ROBERTS", " 10. PHILLIP ROBERTS"),
    (" 10. A third witness surnamed HUTCHESON", " 11. A third witness surnamed HUTCHESON"),
    (" 11. SAMUEL H. WOODSON", " 12. SAMUEL H. WOODSON"),
]:
    sub(n050, "text", old, new, f"text: renumber {old.strip()[:18]}")

sub(n050, "text",
    "  8. JACOB HUNTER - witness, signed in his own hand. No legacy.\n"
    "  9. PHILLIP ROBERTS - witness, signed in his own hand. No legacy.",
    "", "text: old signed-in-hand pair (if unrenumbered)")

sub(n050, "text", "witness, signed in his own hand. No legacy.",
    "witness. No legacy. THIS LEAF IS THE CLERK'S REGISTER COPY, written throughout in "
    "one hand - nobody signed this page. The clerk recorded no mark notation beside this "
    "name while recording 'his + mark' beside Hutcheson and beside the testator, from "
    "which subscribing the lost original in his own hand is INFERRED, not observed.",
    "text: witnesses did not sign this leaf")

sub(n050, "text",
    "WHY THE ABSENCE IS EVIDENCE AND NOT MERELY SILENCE. A will can omit a child. "
    "This one cannot have omitted a son without contradicting itself, because it "
    "COUNTS its children as well as naming them: 'neither of my THREE children by "
    "my first wife (to wit) William Hunter Charles Hunter and peggey Bartlet', and "
    "separately 'my TWO sons by my present wife Nathan and Henry'. Three plus two, "
    "with five names given.",
    "WHY THE ABSENCE IS EVIDENCE AND NOT MERELY SILENCE - SCOPED, AFTER AN ADVERSARIAL "
    "CHECK ON 20 Sep 2026 KNOCKED DOWN THE FIRST VERSION OF THIS PARAGRAPH. The first "
    "version said the will 'COUNTS its children ... Three plus two, with five names "
    "given'. THAT WAS WRONG and is withdrawn: the will performs two SCOPED counts and "
    "never totals them. " + SCOPED_GROUND,
    "text: scoped ground")

sub(n050, "text",
    "SO: HENRY HUNTER OF JESSAMINE COUNTY, THE TESTATOR, IS EXCLUDED AS THE FATHER "
    "OF AHN 64.",
    "SO: HENRY HUNTER OF JESSAMINE COUNTY, THE TESTATOR, IS EXCLUDED AS THE FATHER OF "
    "AHN 64 SO FAR AS THIS WILL CAN EXCLUDE ANYONE - its two counted subsets close every "
    "child of either wife it names, and its minors are provided for at length, so a third "
    "minor son of either wife had to appear in those clauses and does not. TWO CASES THIS "
    "WILL CANNOT REACH, NAMED RATHER THAN HIDDEN: (i) a child of an intervening marriage "
    "between the first wife and Sarah - the will never says how many times he married. "
    "The 1850 census (image 147) makes this close to impossible, giving Nathan 50 and "
    "Henry 48, so Sarah was bearing by about 1800; THAT IS EVIDENCE OUTSIDE THIS WILL and "
    "is cited here as context, not as part of the exclusion. (ii) a natural child, outside "
    "both counts by construction and with no claim the testator needed to bar.",
    "text: scoped verdict")

sub(n050, "text",
    "The will names FOUR OTHER ADULT HUNTER MEN, and on age alone any of them could "
    "have fathered a son in about 1800: WILLIAM HUNTER and CHARLES HUNTER (children "
    "of the first marriage, of age by 1810 since each had already been advanced), "
    "SAMUEL HUNTER (the executor, a friend), and JACOB HUNTER (a witness). THE WILL "
    "SAYS NOTHING ABOUT THE CHILDREN OF ANY OF THEM, so it is evidence neither for "
    "nor against any of the four. They are candidates, not findings, and no chart "
    "link may be drawn from this document.",
    "The will names FOUR OTHER HUNTER MEN: WILLIAM, CHARLES, SAMUEL (executor) and "
    "JACOB (witness). THE WILL LICENSES NO AGE FINDING FOR ANY OF THEM - a correction "
    "made 20 Sep after an adversarial check: the only age fact it yields is capacity to "
    "act in October 1810, which permits a birth as late as about 1789 and therefore an "
    "age of ELEVEN in 1800. It fixes no upper bound on any of their birth years and "
    "states no age, birth order or birth year; an advancement may be made to a minor and "
    "a witness need not be of full age. THE WILL SAYS NOTHING ABOUT THE CHILDREN OF ANY "
    "OF THEM, so it is evidence neither for nor against all four. They are UNEXCLUDED "
    "NAMES whose ages must be established from other records before any is carried as a "
    "candidate father, and no chart link may be drawn from this document.",
    "text: age-feasibility overclaim")

sub(n050, "text",
    "TWO COLLATERAL FACTS THE REGISTER GIVES THAT THE ABSTRACT DID NOT. (a) HENRY "
    "HUNTER SIGNED BY MARK - he could not write. (b) The executor Samuel Hunter is "
    "called a FRIEND, not a kinsman, which bears on the four images of a Samuel "
    "Hunter estate the project already holds (364 to 367) and which had been worked "
    "as a possible Hunter kin line for ahn 64.",
    "TWO COLLATERAL POINTS THE REGISTER GIVES THAT THE ABSTRACT DID NOT, BOTH RESTATED "
    "20 Sep AFTER AN ADVERSARIAL CHECK. (a) The register records the testator's execution "
    "BY MARK ('Henry [his + mark] Hunter'), copied by the clerk from the lost original. "
    "That is good evidence he could not write, though the mark on this leaf is the "
    "clerk's notation and not the man's own hand. (b) THE EXECUTOR GLOSS IS WITHDRAWN. "
    "It previously read that Samuel Hunter is 'called a FRIEND, not a kinsman', and that "
    "this bore on images 364 to 367. That relabelled a SILENCE as the will's wording. "
    "'My well beloved and trusty friend' is the period's stock executor formula - the "
    "same will styles Sarah 'my well be loved wife' - and the will gives a relationship "
    "term to NO non-legatee whatever, not Jacob Hunter, not Phillip Roberts, not "
    "Hutcheson, not Woodson. The absence is therefore a property of the whole non-legatee "
    "class and says nothing about Samuel. It establishes NEITHER kinship NOR its absence, "
    "and must not be used to weight images 364 to 367 in either direction. This negative "
    "had applied 'silence is not evidence unless the document enumerates' to the children "
    "and then abandoned it for the executor.",
    "text: friend/kinsman gloss withdrawn")

n050.setdefault("reopen_when", []).extend([
    "any evidence that this testator married more than twice - a Jessamine, Mercer, "
    "Madison or Fayette marriage bond, a dower or widow's record for Sarah, or a tax-list "
    "sequence showing an intervening wife - since the will's counts are scoped to two "
    "NAMED marriages and a child of an intervening marriage falls outside both",
    "THE GUARDIANSHIP ARISING FROM THIS ESTATE: the Jessamine County Court order book "
    "for the January 1811 term and after, and the Guardians' Reports / Guardians' "
    "Settlements columns of the General Index already captured as image 346. A will can "
    "never exclude a child, because a testator chooses whom to mention; a guardian "
    "appointment enumerates a decedent's infant children as a CLASS. That is the record "
    "class that could settle what this will can only scope.",
])
print("   ok reopen_when: +2 routes")

write(NEG, negs)

# =====================================================================
# 2. record/readings.json
# =====================================================================
RD = "record/readings.json"
reads = load(RD)
print("readings:")

for r in reads:
    rid = r.get("reading_id")
    if rid == "HH1810-p306-executor-is-a-friend":
        r["reading_id"] = "HH1810-p306-executor-appointment"
        r["note"] = (
            "The clause appointing the sole executor. THE EARLIER NOTE ON THIS READING IS "
            "WITHDRAWN (20 Sep 2026, after an adversarial check). It said the will calls "
            "Samuel Hunter 'a FRIEND, not a son, brother or kinsman' and that 'that "
            "absence is the will's own wording rather than a silence'. That is backwards: "
            "it is precisely a silence. 'My well beloved and trusty friend' is the "
            "period's stock executor formula, the same will styles Sarah 'my well be "
            "loved wife', and the will gives a relationship term to no non-legatee at "
            "all. This reading establishes NEITHER kinship NOR its absence between the "
            "testator and Samuel Hunter, and bears on images 364 to 367 only in that it "
            "neither confirms nor refutes kinship. The reading id was renamed for the "
            "same reason: the old one asserted the withdrawn conclusion in a string that "
            "downstream tools quote. Both families passed a control cut from a DIFFERENT "
            "page (304) so the control could not sit inside the target band; both hedge "
            "the word before 'constitute'."
        )
        print("   ok executor reading renamed and note withdrawn")

    if rid == "HH1810-p306-signature-by-mark":
        r["text_read"] = (
            "[left-hand column] wittnesses present / Jacob Hunter / Phillip Roberts / "
            "Cle[?] [GIVEN NAME UNRESOLVED] his + mark Hutcheson  ||  [right-hand "
            "signature column, LEVEL WITH 'wittnesses present', not below the witnesses] "
            "Henry his + mark Hunter  ||  [below both] Jessamine county sct January court "
            "1811 / The within last will and testament of Henry Hunter deceased was this "
            "day produced in court proven by two of the subscribeing witnesses thereto "
            "and ordered to be recorded. / Test Samuel H. Woodson"
        )
        r["note"] = (
            "THE TESTATOR EXECUTED BY MARK - both families read 'Henry [his X mark] "
            "Hunter'. LAYOUT CORRECTED 20 Sep 2026 after an adversarial check, by "
            "RE-OPENING THE IMAGE at magnification (logged through look.py as "
            "p306-probate-reread-columns, not amended from memory): the leaf is written "
            "in TWO COLUMNS and the testator's execution stands in the right-hand "
            "signature column LEVEL WITH the heading 'wittnesses present', not beneath "
            "the three witnesses. The first version of this reading printed it flat, "
            "after Hutcheson and inside a list headed 'wittnesses present', which reads "
            "as a fourth subscribing witness. Nothing optical changed; the ordering did. "
            "ALSO CORRECTED: this leaf is the CLERK'S REGISTER COPY and is written "
            "throughout in ONE hand - body, all four names, both mark notations and the "
            "probate. NOBODY SIGNED THIS PAGE. The earlier claim that two of the three "
            "witnesses 'signed in their own hand' was an inference reported as an "
            "observation and is withdrawn; what the page shows is that the clerk wrote a "
            "mark notation beside Hutcheson and beside the testator and none beside "
            "Jacob Hunter or Phillip Roberts. THE THIRD WITNESS'S GIVEN NAME DOES NOT "
            "RESOLVE and is not supplied: cowork-opus 'Cleaim[?]', cowork-fable "
            "'Clea[?]n', and the 20th-century abstract compiler typed 'Clem?' with his "
            "own question mark. The probate clause names NO witnesses and mentions NO "
            "codicil."
        )
        print("   ok signature reading: columns + register-copy correction")

write(RD, reads)

# =====================================================================
# 3. record/sources.json
# =====================================================================
SRC = "record/sources.json"
srcs = load(SRC)
print("sources:")
P306 = ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")
P305 = "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"

for s in srcs:
    if s.get("id") == P306:
        sub(s, "caption",
            "FIVE CHILDREN IN ALL ARE NAMED BY THIS WILL AND NO OTHERS: "
            "William, Charles and Peggy (Bartlet) by the first wife; Nathan and Henry by "
            "the present wife Sarah.",
            "FIVE CHILDREN ARE NAMED: William, Charles and Peggy (Bartlet) by the first "
            "wife, counted 'three', and Nathan and Henry by the present wife Sarah, "
            "counted 'two' as SONS. CORRECTED 20 Sep after an adversarial check - the "
            "will nowhere counts the testator's children as a class and nowhere states "
            "how many times he married, so 'five in all and no others' claimed an "
            "arithmetic the page does not perform. The self-check applies WITHIN the "
            "first-wife clause, where the count is in words and is followed by '(to wit)' "
            "and exactly three names.",
            "p306 caption: five-in-all")
        sub(s, "caption",
            "The executor is 'my well beloved and trusty FRIEND "
            "Samuel Hunter' - named a friend, not a son, brother or kinsman, which bears "
            "directly on the separate Samuel Hunter estate papers (images 364 to 367).",
            "The executor is 'my well beloved and trusty friend Samuel Hunter'. THIS IS "
            "THE PERIOD'S STOCK EXECUTOR FORMULA and establishes NEITHER kinship NOR its "
            "absence: the same will styles Sarah 'my well be loved wife', and the will "
            "gives a relationship term to no non-legatee whatever. An earlier version of "
            "this caption read it as 'a friend, not a son, brother or kinsman' bearing on "
            "the Samuel Hunter estate papers (images 364 to 367); that was a silence "
            "relabelled as wording and is WITHDRAWN 20 Sep. It must not be used to weight "
            "those images in either direction.",
            "p306 caption: friend/kinsman")
        sub(s, "caption",
            "Witnesses present: Jacob Hunter, Phillip "
            "Roberts, and a third witness surnamed HUTCHESON",
            "Witnesses named: Jacob Hunter, Phillip Roberts, and a third witness surnamed "
            "HUTCHESON",
            "p306 caption: witnesses wording")
        sub(s, "transcription",
            "wittnesses present // Jacob Hunter // "
            "Phillip Roberts // Cle[?] [GIVEN NAME UNRESOLVED] [his mark] Hutcheson // "
            "Henry [his mark] Hunter //",
            "[the attestation is written in TWO COLUMNS] [left column] wittnesses present "
            "/ Jacob Hunter / Phillip Roberts / Cle[?] [GIVEN NAME UNRESOLVED] [his + "
            "mark] Hutcheson // [right-hand signature column, LEVEL WITH 'wittnesses "
            "present' and NOT below the witnesses] Henry [his + mark] Hunter //",
            "p306 transcription: two columns")
        s["caption"] += (
            " LAYOUT AND ATTESTATION CORRECTED 20 Sep 2026 after an adversarial check, by "
            "re-opening the image at magnification (logged as p306-probate-reread-columns). "
            "Two points. (1) The attestation is in TWO COLUMNS: the testator's execution "
            "'Henry [his + mark] Hunter' stands in the right-hand signature column level "
            "with the heading 'wittnesses present', NOT beneath the three witnesses; the "
            "first transcription printed it flat and last, which reads as a fourth "
            "subscribing witness. (2) THIS LEAF IS THE CLERK'S REGISTER COPY, written "
            "throughout in ONE hand - nobody signed this page. Any statement that a "
            "witness 'signed in his own hand' is an inference from the clerk recording a "
            "mark notation for some names and not others, and is not an observation."
        )
        print("   ok p306 caption: correction appended")

    if s.get("id") == P305:
        sub(s, "transcription",
            "my two sons. by my present [word struck through] wife Sarah",
            "my two sons. by my present present wife Sarah [DITTOGRAPH - 'present' is "
            "written TWICE, the first copy carrying a rule beneath it. Read at "
            "magnification 20 Sep 2026 on a re-opening of the image logged as "
            "p305-lower-reread-ditto; the first transcription recorded only '[word struck "
            "through]'. The recovered word matters because this clause is the one place "
            "an ordinal could have hidden and there is none: 'first' and 'present' are "
            "the will's only wife-terms]",
            "p305 transcription: dittograph recovered")

    if s.get("id", "").startswith("media/346_"):
        sub(s, "caption",
            "the 1810 will already read and excluded as Thomas's father in an earlier session",
            "the 1810 will, READ IN FULL FROM THE REGISTER 20 Sep 2026 (images 390 to "
            "392); on that reading the testator is excluded as father of ahn 64 within the "
            "scope stated in negative N050. The earlier assertion here was written from "
            "the typescript abstract, before the register copy had been read",
            "image 346 caption: prior-art correction")

write(SRC, srcs)
print("\nall corrections applied")
