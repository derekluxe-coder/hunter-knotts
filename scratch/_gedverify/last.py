#!/usr/bin/env python3
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
ps = json.load(open(ROOT + r"\record\persons.json", encoding="utf-8"))
pj = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
ev = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))

keys = collections.Counter(k for p in ps for k in p)
print("persons.json keys:", sorted(keys))
print("any sex/gender key in persons.json:", [k for k in keys if re.search(r"sex|gend", k, re.I)] or "NONE")
print("any sex/gender key in events.json :",
      sorted({k for e in ev for k in e if re.search(r"sex|gend", k, re.I)}) or "NONE")
print("-> the DATABASE STORES NO SEX. Every '1 SEX' in the .ged is manufactured by build.py.")

print()
print("### does the un-escaped _given regex actually raise? ###")
for nm in ("Josephine Waits (née Walker)", "Anna Eades (née Walker)", "Joseph Knott(s)",
           "Elizabeth [James]", "Eliza [Sherry?]", "George Dewey Mehling Sr."):
    g = nm.split(",")[0].split()[-1]
    try:
        re.search(g + r"in\b", "harmless text")
        print("   %-32r pattern %-16r -> compiles" % (nm, g + r"in\b"))
    except re.error as x:
        print("   %-32r pattern %-16r -> re.error: %s   *** BUILD WOULD CRASH ***" % (nm, g + r"in\b", x))

print()
print("### would 'Knott(s)in\\b' / '[James]in\\b' silently MIS-match? ###")
print("   '[James]in' as a regex is a CHARACTER CLASS: matches one of J,a,m,e,s then 'in'.")
print("   demo: re.search('[James]in\\\\b', 'the cabin') ->", re.search(r"[James]in\b", "the cabin"))
print("   demo: re.search('[Sherry?]in\\\\b', 'a resin') ->", re.search(r"[Sherry?]in\b", "a resin"))
print("   -> either would have declared the person FEMALE off an unrelated English word.")
