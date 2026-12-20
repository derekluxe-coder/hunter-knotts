"""Answer the two gates that refused the publish. Both refusals were correct.

CHECK S - attribution. Adding media/384 to E0253 and E0254 made that document
render on two person cards while its own `people` list was empty, so the gate
said a document was sitting on a person it was not attributed to. It is right:
the attribution list is what says WHO a document is about, and leaving it empty
while citing the document on two cards is the dangling-pointer shape this
project keeps finding. The certificate's printed PARENTS block names both of
them, so both belong on the list.

CHECK T - exhaustion. All five readings registered today record a dispute, and
a dispute is a CLAIM THAT THE EVIDENCE DOES NOT SETTLE THE WORD. It has to
survive a search first: the same hand elsewhere, a second instance of the word,
and an independent document. Every block below says what was actually looked
for and what was NOT looked for. Where nothing was searched, it says so rather
than dressing up an absence.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

FILM_NOTE = (
    "This Ancestry roll is ordered ALPHABETICALLY BY SURNAME across the whole "
    "state, not by township or registrar, so a neighbouring image is a different "
    "county's clerk. That was measured on 17 Sep, not assumed: sheet 214 "
    "(44494_350761-01502) was captured and is a different township in a visibly "
    "lighter hand. The same-hand fallback therefore does not exist for this "
    "sheet and no further capture should be spent looking for one.")

EXHAUSTED = {
    "E0332-physician": {
        "same_hand_search": (
            "The physician's hand appears only in the medical-certificate column "
            "of this one sheet - the personal-particulars column and the "
            "undertaker's block are other hands. " + FILM_NOTE),
        "second_instance": (
            "ONE DISPUTED VALUE DOES HAVE A SECOND INSTANCE, and it helps: the "
            "address 'Modoc' is written twice on this sheet - once as the "
            "physician's address and once as the informant's - and the blind "
            "RV024 verifier read the informant's as 'Modoc Ind' independently. "
            "That is corroboration and not a vote, so cowork-opus's 'Modo[c/e?]' "
            "hedge stands in the reading. THE OTHER DISPUTES HAVE NO SECOND "
            "INSTANCE: the signature, the time of death, the cause qualifier and "
            "the contributory cause are each written once. The DATE is the "
            "opposite case and is why it is not disputed - six dates across "
            "three separately-cropped bands all agree."),
        "independent_route": (
            "For the physician and his address: the Indiana death index entry for "
            "Randolph County 1917 registered no. 104, and a 1917 Randolph County "
            "physicians' register or Modoc directory, would settle 'Keith' and "
            "'Modoc' without reading this hand at all. NEITHER HAS BEEN TRIED. "
            "For the time of death and the cause qualifier there is no "
            "independent route: no other document states them. NOTHING IS "
            "CLAIMED FROM ANY DISPUTED VALUE in the meantime."),
    },
    "E0332-burial": {
        "same_hand_search": (
            "The undertaker's block is a third hand on this sheet, distinct from "
            "the physician's and the registrar's, and it appears nowhere else on "
            "it. " + FILM_NOTE),
        "second_instance": (
            "The cemetery name, the undertaker's name, the embalmed answer and "
            "the licence number are each written once, so no second instance "
            "exists for any of them. The BURIAL YEAR does have five same-page "
            "instances and all five read 1917 - which is why the year is not "
            "disputed and the DAY is. The day figure itself is written once."),
        "independent_route": (
            "A cemetery or memorial record for the burial would give both the "
            "place and the date from an independent source; the Indiana death "
            "index would give the date; a 1917 Indiana embalmers' licence roll "
            "would settle licence 37 and with it the undertaker's name. NONE HAS "
            "BEEN TRIED. Note that the 1860 Rush County lead recorded on "
            "E0332-parents does not bear on this band."),
    },
    "E0332-parent-birthplaces": {
        "same_hand_search": (
            "THE DISPUTED PHRASE OCCURS TWICE ON THIS SHEET IN THE SAME HAND - "
            "once under the father's name and once under the mother's - and both "
            "families read both instances. That is the same-hand search, and it "
            "was done inside the band rather than by hunting another page. Its "
            "result is evidence the words are genuinely hard rather than that one "
            "reader slipped: cowork-opus gives the two instances DIFFERENT "
            "capital alternations (D-or-S on the father's, B-or-D on the "
            "mother's). " + FILM_NOTE),
        "second_instance": (
            "Two instances, described above, both inside this band. They do not "
            "resolve each other: cowork-opus resolves the father's box further "
            "than the mother's, where it says the interior letters do not resolve "
            "individually. cowork-fable reads both as the same phrase."),
        "independent_route": (
            "A census nativity column states a birthplace under a PRINTED label "
            "and needs no reading of this hand at all. The route is already named "
            "on E0332-parents and is still open: the 1860 Jackson Township, Rush "
            "County SHERRY household (an Eliza Sherry born about 1814, with "
            "Francis M, Miller, Sarah E and Amanda), never captured, and the 1870 "
            "census of the same household. NOTHING IS CLAIMED from the disputed "
            "word in the meantime, and the refutation of South Carolina rests on "
            "word 2, which is NOT disputed between the families."),
    },
    "IN384-parents": {
        "same_hand_search": (
            "NOT DONE, and that is stated rather than implied. This registrar's "
            "hand was not hunted on any other image. The roll is the same "
            "statewide Ancestry collection whose alphabetical-by-surname ordering "
            "was measured on the 1917 roll, so a neighbouring image is unlikely to "
            "be the same hand, but that was NOT tested for this 1922 roll and "
            "assuming it would be the 22.20(4) mistake in reverse. An open route."),
        "second_instance": (
            "The father's given name, the father's surname and the mother's "
            "maiden name are each written once on this certificate. No second "
            "instance exists. The BIRTHPLACES are not disputed and are what this "
            "reading registers."),
        "independent_route": (
            "THERE IS ONE AND THE RECORD ALREADY HOLDS IT: media/378, the 1907 "
            "Indiana death certificate of Henry O. Moore (New Albany, Floyd "
            "County), a sibling of this decedent, in a DIFFERENT clerk's hand "
            "fifteen years earlier, naming the same two parents. It is already "
            "cited as evidence on conflict C051 and it has never been read for "
            "the parents' NAMES. That is the cheapest next move on slots 84-87. "
            "Also open: the 1850-1870 New Albany census of the Moore household, "
            "and this decedent's own marriage record - an Indiana marriage names "
            "both sets of parents."),
    },
    "KN351-line70": {
        "same_hand_search": (
            "THE SAME HAND FILLS THE WHOLE SHEET - one enumerator - and the "
            "engine's padding put the neighbouring lines inside the delivered "
            "crop, so both readers saw lines of the same hand above and below the "
            "target. They still could not resolve line 70. THE PROBLEM IS NOT THE "
            "HAND, IT IS INK SURVIVAL: cowork-opus measured that in the densest "
            "rows only about 10 percent of pixels fall below 235, so the pen "
            "strokes came through the scan's thresholding as disconnected specks. "
            "No amount of same-hand comparison recovers ink the scan did not "
            "record."),
        "second_instance": (
            "Line 70's relationship word, birth month, birth year and age are "
            "each written once. There is no second instance on this sheet. The "
            "adjacent lines ARE legible enough to show the column rules, which is "
            "how the row geometry was measured and how the staged crop was proved "
            "to be aimed at the cell numbered 71."),
        "independent_route": (
            "A NATIVE RE-CAPTURE OF THIS SHEET FROM ANCESTRY, exactly as "
            "media/384 was re-captured from media/321 - the held copy is a "
            "3702x3682 image whose ink did not survive, and whether Ancestry "
            "serves a better copy HAS NOT BEEN TESTED. Also open: the 1900 census "
            "index entry for this household, and the 1910 census of the same "
            "household, either of which would give the same person's birth year "
            "under a printed label."),
    },
}

# ---------------------------------------------------------------- Check T
path = "record/readings.json"
data = json.loads(open(path, encoding="utf-8").read())
rows = data["readings"] if isinstance(data, dict) else data
by_id = {r.get("reading_id"): r for r in rows}
for rid, block in EXHAUSTED.items():
    row = by_id.get(rid)
    if row is None:
        raise SystemExit("REFUSED: reading %s not found" % rid)
    if row.get("exhausted"):
        raise SystemExit("REFUSED: %s already has an exhausted block" % rid)
    row["exhausted"] = block
    print("  + exhausted block on %s" % rid)
write_atomic(path, data, indent=1)

# ---------------------------------------------------------------- Check S
path = "record/sources.json"
sources = json.loads(open(path, encoding="utf-8").read())
srows = sources["sources"] if isinstance(sources, dict) else sources
for s in srows:
    if str(s.get("id", "")).startswith("media/384"):
        people = s.setdefault("people", [])
        have = {p.get("id") for p in people if isinstance(p, dict)}
        for pid, why in (("P0042", "event"), ("P0043", "event")):
            if pid not in have:
                people.append({"id": pid, "basis": why})
                print("  + media/384 attributed to %s (%s)" % (pid, why))
        s["caption"] = (s.get("caption") or "") + (
            " *** ATTRIBUTION ADDED 18 Sep 2026. This certificate's printed "
            "PARENTS block names the decedent's father and mother, and as of "
            "18 Sep events E0253 and E0254 cite this image for their birthplaces, "
            "so it renders on both of their cards. Its `people` list was empty, "
            "which the attribution gate correctly refused: a document that shows "
            "on a person's card must say that it is about them. Added on the "
            "basis of a registered event (reading IN384-parents, both required "
            "reader families). THEIR NAMES ARE STILL UNRESOLVED on this image at "
            "its native 7.53 MP - only the birthplaces are read.")
write_atomic(path, sources, indent=1)
print("\ndone")
