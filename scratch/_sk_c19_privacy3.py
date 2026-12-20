# -*- coding: utf-8 -*-
"""SKEPTIC C19 part 3: kit number, sibling artifacts, --all human output, gate negative controls."""
import io, json, os, re, subprocess, sys

ROOT = r"C:\users\derek\hunter-knotts"
MD = os.path.join(ROOT, "scratch", "dna", "DNA_CROSSCHECK_17SEP.md")
RAW = os.path.join(ROOT, "dna", "ftdna", "matches_20260904.json")
md = io.open(MD, encoding="utf-8").read()
d = json.load(io.open(RAW, encoding="utf-8"))
rows = d["matches"]
PUB = {"Donna Biby Goble", "Joyce Biby", "R Biby"}

kit = str(d.get("kit") or "")
print("-- kit field of the raw capture --")
print("  shape:", re.sub(r"\d", "#", re.sub(r"[A-Za-z]", "A", kit)), " len", len(kit))
print("  Derek's own kit number appears verbatim in the .md:",
      bool(kit) and (kit in md))
print("  matches the gate's kit regex r'\\bB\\d{7}\\b':", bool(re.fullmatch(r"B\d{7}", kit)))

CHECKS = [
    (r"_ekit=", "eKit token"),
    (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "email"),
    (r"\bB\d{7}\b", "kit number"),
    (r"[A-Za-z0-9+/]{14,}={1,2}", "padded base64"),
]

def scan(label, text):
    print(f"\n-- {label} ({len(text):,} chars) --")
    for pat, what in CHECKS:
        h = re.findall(pat, text)
        print(f"   {what:15s}: {len(h)}")
    found = set()
    for r_ in rows:
        nm = (r_.get("name") or "").strip()
        if len(nm) >= 5 and nm not in PUB and re.search(r"(?<![\w'])" + re.escape(nm) + r"(?![\w'])", text):
            found.add(nm)
    pubfound = {n for n in PUB if n in text}
    print(f"   unpublished full match names: {len(found)}   published Biby names present: {sorted(pubfound)}")
    for n in sorted(found)[:10]:
        print("     ***", n[0] + "." + "*" * (len(n) - 1))

for sib in ("_run.json", "_run.txt"):
    p = os.path.join(ROOT, "scratch", "dna", sib)
    if os.path.exists(p):
        scan("sibling artifact scratch/dna/" + sib, io.open(p, encoding="utf-8", errors="replace").read())

r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "dna_crosscheck.py"), "--all"],
                   capture_output=True, cwd=ROOT)
print("\n--all returncode:", r.returncode)
scan("tools/dna_crosscheck.py --all (the report tells readers to run this)",
     r.stdout.decode("utf-8", "replace"))
