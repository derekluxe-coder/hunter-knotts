# Independent skeptic probe for claim C8 (X-DNA-05).
# Reads the raw FTDNA capture DIRECTLY. Does not import tools/dna_crosscheck.py.
# Prints COUNTS and character inventories only -- no match names, no emails, no kit ids.
import json, re, unicodedata, collections, os

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "dna", "ftdna", "matches_20260904.json")
blob = json.load(open(P, encoding="utf-8"))
matches = blob.get("matches") or []
print("rows in file            :", len(matches))
print("totalCount field        :", blob.get("totalCount"))
print("match_count field       :", blob.get("match_count"))

def name_fields(x):
    f = [x.get("lastName"), x.get("name"),
         x.get("maternalAncestorName"), x.get("paternalAncestorName")]
    f += [s.get("surname") for s in (x.get("surnames") or []) if isinstance(s, dict)]
    return [str(v) for v in f if v]

def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()

SPELLINGS = ["Brünner", "Bruenner", "Breuner", "Brunner"]

# --- 1. naive exact SUBSTRING join, case-insensitive, diacritics INTACT -------
print("\n[1] substring join over raw name fields (case-insensitive, diacritics intact):")
for sp in SPELLINGS:
    n = sum(1 for x in matches if any(sp.lower() in f.lower() for f in name_fields(x)))
    print("   %-10s -> %d rows" % (repr(sp), n))

# --- 2. naive exact WHOLE-WORD/TOKEN join (what the tool actually does) -------
tok = re.compile(r"[^A-Za-zÀ-ɏ]+")
print("\n[2] whole-word token join (tool's _raw rule: tokens len>=3, lowered, diacritics intact):")
for sp in SPELLINGS:
    n = 0
    for x in matches:
        words = {w.lower() for f in name_fields(x) for w in tok.split(f) if len(w) >= 3}
        if sp.lower() in words:
            n += 1
    print("   %-10s -> %d rows" % (repr(sp), n))

# --- 3. diacritic fold ------------------------------------------------------
print("\n[3] diacritic-folded token join (fold -> 'brunner'):")
n_fold = 0
fold_tokens = collections.Counter()
for x in matches:
    hit = False
    for f in name_fields(x):
        for w in tok.split(f):
            if len(w) >= 3 and fold(w) == "brunner":
                hit = True
                fold_tokens[w] += 1
    if hit:
        n_fold += 1
print("   fold(token)=='brunner'  -> %d rows" % n_fold)
print("   surface spellings seen  :", dict(fold_tokens))

n_fold_sub = sum(1 for x in matches
                 if any("brunner" in fold(f) for f in name_fields(x)))
print("   fold substring 'brunner'-> %d rows" % n_fold_sub)

# --- 4. CONTROL: can the umlaut test fire at all? ----------------------------
print("\n[4] CONTROL -- does the raw capture preserve diacritics anywhere?")
rows_nonascii = 0
chars = collections.Counter()
umlaut_u_rows = 0
for x in matches:
    fs = name_fields(x)
    bad = [c for f in fs for c in f if ord(c) > 127]
    if bad:
        rows_nonascii += 1
        chars.update(bad)
    if any("ü" in f or "Ü" in f for f in fs):
        umlaut_u_rows += 1
print("   rows with >=1 non-ASCII char in a name field :", rows_nonascii)
print("   rows containing u-umlaut                     :", umlaut_u_rows)
print("   top non-ASCII chars (char,count)             :",
      [(repr(c), n) for c, n in chars.most_common(15)])

# --- 5. CONTROL: a positive control for the substring machinery --------------
print("\n[5] CONTROL -- same substring machinery on spellings that DO exist:")
for sp in ["Hunter", "Jones", "Brunton", "Knotts"]:
    n = sum(1 for x in matches if any(sp.lower() in f.lower() for f in name_fields(x)))
    print("   %-10s -> %d rows" % (repr(sp), n))

# --- 6. how many of the 12 come from which field ----------------------------
print("\n[6] where the 12 live (field provenance, no names printed):")
prov = collections.Counter()
for x in matches:
    for key in ("lastName", "name", "maternalAncestorName", "paternalAncestorName"):
        v = str(x.get(key) or "")
        if any(len(w) >= 3 and fold(w) == "brunner" for w in tok.split(v)):
            prov[key] += 1
    if any(len(w) >= 3 and fold(w) == "brunner"
           for s in (x.get("surnames") or []) if isinstance(s, dict)
           for w in tok.split(str(s.get("surname") or ""))):
        prov["surnames[].surname"] += 1
print("  ", dict(prov))
