"""Clear the two gate refusals, by doing the work each gate asks for.

CHECK S (attribution): the three new documents listed P0056 in their `people`
block, but the person's own card did not render them, which the gate correctly
calls a stale attribution. The fix is to attach them to the person, exactly as
the sibling Jessamine Hunter estate documents (368-375) and the abstract images
(130, 131) already are - this will IS research context for ahn 64, because it is
the document that excludes one candidate father.

CHECK T (exhaustion): the unresolved witness given name was parked as a dispute
without a recorded search. The search was then actually run; its result is
written below and it did NOT resolve the word.
"""
import json
import os
import tempfile

NEW = [
    "media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg",
    "media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg",
    ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
     "_p306_heirs_signature_probate.jpg"),
]


def write(path, rows):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".fix.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# ---- CHECK S -------------------------------------------------------------
P = "record/persons.json"
persons = json.load(open(P, encoding="utf-8"))
hit = 0
for p in persons:
    if p.get("id") == "P0056" or (p.get("ahn") and 64 in p["ahn"]):
        sids = p.setdefault("source_ids", [])
        for m in NEW:
            if m not in sids:
                sids.append(m)
        hit += 1
        print(f"attached {len(NEW)} documents to {p.get('name')} "
              f"(ahn {p.get('ahn')}); source_ids now {len(sids)}")
if hit:
    write(P, persons)
else:
    print("WARNING: ahn 64 not found in persons.json - check S will still refuse")

# ---- CHECK T -------------------------------------------------------------
R = "record/readings.json"
reads = json.load(open(R, encoding="utf-8"))
done = 0
for r in reads:
    if r.get("reading_id") != "HH1810-p306-signature-by-mark":
        continue
    r["exhausted"] = {
        "same_hand_search": (
            "SEARCHED AND DID NOT RESOLVE IT. (a) Within the register pages captured - "
            "Will Book A pages 304, 305 and 306, all in the recording clerk's single "
            "hand - the surname HUTCHESON occurs exactly ONCE, in this attestation, so "
            "the clerk's own hand offers no second rendering of the given name to "
            "compare letterforms against. (b) The full text layer of the compiled "
            "abstract of Jessamine County Will Books A, B and C (1799-1826; Internet "
            "Archive item jessaminecountyk17991826slsn, whole volume searched, not "
            "sampled) returns exactly ONE occurrence of the string 'Hutch' in any "
            "spelling across all three will books - this same entry. So no other will "
            "abstracted from this county in twenty-seven years names a Hutcheson, and "
            "there is no same-hand exemplar to be had from the volume. "
            "NOT SEARCHED, AND SAID SO: the register volume itself was not read page by "
            "page in the clerk's hand beyond frames 160, 167 and 168; the abstract's "
            "silence is evidence about the abstract, and the abstract omits witnesses "
            "for many entries."
        ),
        "second_instance": (
            "NO SECOND INSTANCE EXISTS IN THIS DOCUMENT. The witness is named once "
            "only, in the attestation clause. The probate clause immediately below "
            "does NOT name him: both reader families read it as 'proven by two of the "
            "subscribeing witnesses thereto', naming neither which two nor their names. "
            "This reading therefore falls squarely in the class the record already "
            "flags as its honest limit - a fact stated only once, with no second "
            "instance and no arithmetic to check it against."
        ),
        "independent_route": (
            "THE LOOSE ORIGINAL WILL, which would carry the witness's own attestation "
            "rather than the clerk's copy of it. The 1940 WPA inventory of Jessamine "
            "County's archives records a separate loose series 'ESTATES, 1799-, 120 "
            "f.b.' (entry 242), showing date, estate, fiduciary and heirs, with its own "
            "'INDEX TO ESTATES, 1799-' (entry 243). Neither has been pulled. A second "
            "route is a Jessamine County order book or deed of 1810-1811 naming a "
            "Hutcheson, which would give the given name in full in a different hand. "
            "Neither route was worked this session, because the session's one job was "
            "this will and nothing in the record turns on this witness's given name."
        ),
    }
    done += 1

if done:
    write(R, reads)
    print(f"exhausted block written on {done} reading(s)")
