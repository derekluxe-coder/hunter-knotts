import re, json, os, sys
pat = re.compile(r"400\s*cM\s+([A-Za-z][A-Za-z'\-]+)\s+match")

def mask(t):
    if t is None: return None
    return t[0] + "*" * (len(t) - 1) if t.lower().startswith("barr") else t

cases = [
    ("actual note",            "400 cM Barrett match math"),
    ("no space before cM",     "400cM Barrett match"),
    ("upper CM",               "400 CM Barrett match"),
    ("lower cm",               "400 cm Barrett match"),
    ("period after cM",        "400 cM. Barrett match"),
    ("ascii apostrophe",       "400 cM O'Brien match"),
    ("curly apostrophe U+2019","400 cM O’Brien match"),
    ("hyphen surname",         "400 cM Harrison-Long match"),
    ("accent raw",             "400 cM Brünner match"),
    ("accent JSON-escaped",    "400 cM Br" + chr(92) + "u00fcnner match"),
    ("JSON escaped newline",   "400 cM" + chr(92) + "nBarrett match"),
    ("nbsp separator",         "400 cM Barrett match"),
    ("two-word surname",       "400 cM van Dyke match"),
    ("'shared cM'",            "400 shared cM Barrett match"),
    ("reordered",              "400 cM match with Barrett"),
]
for label, s in cases:
    m = pat.search(s)
    print(("HIT " if m else "MISS") + "  " + label.ljust(24) + " tok=" + repr(mask(m.group(1) if m else None)))

print()
# how does the record actually encode non-ascii / curly quotes on disk?
for fn in ("persons.json", "prose.json"):
    b = open(os.path.join("record", fn), "rb").read()
    print(fn, "raw-nonascii-bytes:", any(c > 127 for c in b),
          "| contains literal backslash-u escapes:", (chr(92) + "u00") in b.decode("utf-8", "replace"),
          "| contains curly quote U+2019:", "’" in b.decode("utf-8", "replace"),
          "| contains u-umlaut:", "ü" in b.decode("utf-8", "replace"))
