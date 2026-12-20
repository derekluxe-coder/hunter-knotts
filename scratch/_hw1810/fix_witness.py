"""Record the one word in this will that did NOT resolve.

Both required families read the third witness's GIVEN NAME and both hedged, and
they hedged differently: cowork-opus 'Cleaim[?]', cowork-fable 'Clea[?]n'. The
20th-century abstract compiler hedged the same word with his own question mark
('Clem?'). Three independent readers and the compiler all decline it, so the
record must decline it too. A plausible value is a lie with good manners.
"""
import json
import os
import tempfile

SRC = "record/sources.json"
KEY = ("media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
       "_p306_heirs_signature_probate.jpg")

rows = json.load(open(SRC, encoding="utf-8"))
n = 0
for r in rows:
    if r.get("id") != KEY:
        continue
    r["transcription"] = r["transcription"].replace(
        "Clem [his mark] Hutcheson",
        "Cle[?] [GIVEN NAME UNRESOLVED] [his mark] Hutcheson")
    r["caption"] = r["caption"].replace(
        "and Clem Hutcheson (also by mark).",
        "and a third witness surnamed HUTCHESON who also signed by mark and WHOSE "
        "GIVEN NAME DOES NOT RESOLVE. It is recorded as unresolved rather than "
        "supplied: cowork-opus read it 'Cleaim[?]' and cowork-fable 'Clea[?]n', both "
        "hedged, and the 20th-century abstract compiler hedged the same word himself, "
        "typing 'Clem?' with his own question mark. Three independent readers and the "
        "compiler all decline it. 'Clem' is the likeliest expansion and is NOT "
        "established; nothing in this record turns on it.")
    n += 1

if n:
    fd, tmp = tempfile.mkstemp(dir="record", prefix=".sources.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, SRC)
print("patched entries:", n)
