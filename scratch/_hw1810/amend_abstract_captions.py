"""Mark images 130 and 131 as what they actually are: a compiled TYPESCRIPT ABSTRACT.

Their captions described them as 'THE JESSAMINE WILL' and 'the full page in
context', which reads as the register. They are one printed page of a 20th-century
abstract volume. The original wording is KEPT - the 18 Sep precedent on image 349 -
because it was used to aim work, and whoever asks why a cited 'will' held no
clerk's hand must be able to find what they were sent by.
"""
import json
import os
import tempfile

SRC = "record/sources.json"

NOTE = (
    " *** CORRECTED 20 Sep 2026, AND THE ORIGINAL WORDING ABOVE IS KEPT ON PURPOSE. "
    "THIS IMAGE IS NOT THE WILL. It is one page of a compiled 20th-century TYPESCRIPT "
    "ABSTRACT of Jessamine County wills (Internet Archive item "
    "jessaminecountyk17991826slsn, 'Jessamine County, Kentucky wills: Book A - 1799 to "
    "June 1813; Book B - 1813 to Mar. 1818; Book C - 1813 (June) to Nov. 1826', "
    "[s.l.: s.n.], printed page 14), in which an unnamed compiler summarised each will "
    "in a few typed lines and cited the register page as '(A-304)'. The entries around "
    "it on the same page are Willis, Walker, Watts, West, Woods and Zimmerman, which is "
    "what makes it an alphabetical abstract series rather than a register. "
    "THE REGISTER ITSELF IS NOW HELD AND READ: images 390, 391 and 392 are Jessamine "
    "County Will Book A pages 304, 305 and 306, captured at native resolution on "
    "20 Sep 2026 under route RT0042 and read blind by both required reader families. "
    "The abstract's substance is CONFIRMED by the register on every point it states, "
    "which is a real result and is worth recording: the register independently gives "
    "wife Sarah; sons Nathan and Henry by the present wife, under age; three children "
    "by the first wife, William Hunter, Charles Hunter and Peggy Bartlet; Samuel Hunter "
    "executor; witnesses Jacob Hunter, Phillip Roberts and Clem Hutcheson; dated "
    "15 October 1810 and proven January Court 1811. "
    "ONE THING THE ABSTRACT ALONE COULD NOT SETTLE: its count of the children by the "
    "first wife is a single degraded typed digit, which at the resolution held here "
    "(0.57 and 1.17 megapixels) is compatible with 3 and with 5 - and whether it is 3 "
    "or 5 decides whether the three names that follow are the complete set or leave two "
    "children unnamed. The register settles it beyond a digit: it writes the number out "
    "in words, 'my three children by my first wife (to wit)', and then names exactly "
    "three. A full-resolution scan of this same abstract page (7.36 megapixels, free at "
    "the Internet Archive) was also fetched and read this session and its digit resolves "
    "as 3, matching; it is held in scratch and is NOT registered, because the register "
    "supersedes it. "
    "A BETTER COPY OF THIS ABSTRACT PAGE IS AVAILABLE FREE AND IS NOT TAKEN: the "
    "Internet Archive serves this leaf at 7.36 megapixels against the 0.57 held here."
)

NOTE_131 = NOTE.replace(
    "A BETTER COPY OF THIS ABSTRACT PAGE IS AVAILABLE FREE AND IS NOT TAKEN: the "
    "Internet Archive serves this leaf at 7.36 megapixels against the 0.57 held here.",
    "A BETTER COPY OF THIS ABSTRACT PAGE IS AVAILABLE FREE AND IS NOT TAKEN: the "
    "Internet Archive serves this leaf at 7.36 megapixels against the 1.17 held here.")

TARGETS = {
    "media/130_Henry_Hunter_will_1810_JessamineA304.jpg": NOTE,
    "media/131_Jessamine_WillBookA_p33_full.jpg": NOTE_131,
}

rows = json.load(open(SRC, encoding="utf-8"))
changed = 0
for r in rows:
    if r.get("id") in TARGETS:
        note = TARGETS[r["id"]]
        if "CORRECTED 20 Sep 2026" in (r.get("caption") or ""):
            print("already corrected:", r["id"])
            continue
        r["caption"] = (r.get("caption") or "") + note
        if not r.get("repository"):
            r["repository"] = (
                "Internet Archive, item jessaminecountyk17991826slsn - 'Jessamine County, "
                "Kentucky wills: Book A - 1799 to June 1813; Book B - 1813 to Mar. 1818; "
                "Book C - 1813 (June) to Nov. 1826', [s.l.: s.n.]; free, no login. "
                "A COMPILED TYPESCRIPT ABSTRACT, not a county register.")
        if not r.get("citation"):
            r["citation"] = (
                "Jessamine County, Kentucky wills, Books A-C (typescript abstract), "
                "printed p. 14, entry 'HUNTER, HENRY (A-304)'; Internet Archive item "
                "jessaminecountyk17991826slsn. The register copy this entry abstracts is "
                "Jessamine County Will Book A pp. 304-306 (images 390, 391, 392).")
        changed += 1
        print("corrected:", r["id"])

if changed:
    fd, tmp = tempfile.mkstemp(dir="record", prefix=".sources.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, SRC)
print("changed:", changed)
