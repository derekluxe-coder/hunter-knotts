# C8 probe 2: adversarial checks on X-DNA-05.
# (a) decomposed (NFD) umlaut forms, (b) mojibake forms, (c) NEGATIVE CONTROL -- prove a
# diacritic-bearing exact join CAN return non-zero in this same pipeline, (d) re-run the
# tool's own expression through its own loader to confirm the report's numbers.
import json, re, sys, os, unicodedata, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

P = os.path.join(ROOT, "dna", "ftdna", "matches_20260904.json")
matches = (json.load(open(P, encoding="utf-8")).get("matches") or [])

def name_fields(x):
    f = [x.get("lastName"), x.get("name"),
         x.get("maternalAncestorName"), x.get("paternalAncestorName")]
    f += [s.get("surname") for s in (x.get("surnames") or []) if isinstance(s, dict)]
    return [str(v) for v in f if v]

print("(a) decomposed / mojibake forms of the umlaut spelling:")
forms = {
    "NFC  Brünner": "Brünner",
    "NFD  Brünner": "Brünner",
    "moji BrA~-nner":    "BrÃ¼nner",
    "moji Br?nner(U+FFFD)": "Br�nner",
    "Bruenner":          "Bruenner",
    "Breuner":           "Breuner",
    "Bruner":            "Bruner",
    "Brenner":           "Brenner",
}
for label, s in forms.items():
    n = sum(1 for x in matches if any(s.lower() in f.lower() for f in name_fields(x)))
    print("   %-22s -> %d rows" % (label, n))

print("\n(b) NEGATIVE CONTROL -- diacritic-bearing exact joins that MUST be non-zero")
tok = re.compile(r"[^A-Za-zÀ-ɏ]+")
# harvest the most common diacritic-bearing tokens actually present in the capture
cnt = collections.Counter()
for x in matches:
    for f in name_fields(x):
        for w in tok.split(f):
            if len(w) >= 3 and any(ord(c) > 127 for c in w):
                cnt[w.lower()] += 1
top = [w for w, _ in cnt.most_common(6)]
print("   most common diacritic tokens present:", top)
for w in top:
    # same two join rules used for 'Brunner' above
    sub = sum(1 for x in matches if any(w in f.lower() for f in name_fields(x)))
    tokn = 0
    for x in matches:
        words = {q.lower() for f in name_fields(x) for q in tok.split(f) if len(q) >= 3}
        if w in words:
            tokn += 1
    print("   %-14s substring=%-4d token=%-4d" % (repr(w), sub, tokn))

print("\n(c) the tool's OWN loader, its OWN expression (no report text read):")
import dna_crosscheck as D
rows, meta = D.load_matches()
print("   load_matches rows:", len(rows), " meta.match_count:", meta.get("match_count"))
raw_counts = {sp: sum(1 for r in rows if sp.lower() in r["_raw"])
              for sp in ("Brünner", "Bruenner", "Breuner", "Brunner")}
print("   raw_counts       :", raw_counts)
print("   fold+expand class:", sum(1 for r in rows if D.keys_of("Brünner") & r["_keys"]), "rows")
print("   keys_of('Brunner') =", sorted(D.keys_of("Brünner")))
# does _raw really keep diacritics?
nonascii_raw = sum(1 for r in rows if any(ord(c) > 127 for w in r["_raw"] for c in w))
print("   rows whose _raw holds a non-ASCII token:", nonascii_raw)
probe = top[0] if top else None
if probe:
    print("   sanity: _raw exact join on %r -> %d rows (must be > 0)"
          % (probe, sum(1 for r in rows if probe in r["_raw"])))
