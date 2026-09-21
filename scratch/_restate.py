#!/usr/bin/env python3
"""Fresh restatement of live state after the other session's 19:26/19:41 writes. READ-ONLY."""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

ps = json.load(open("record/persons.json", encoding="utf-8"))
im = json.load(open("record/idmap.json", encoding="utf-8"))
ba = im["by_ahn"]

occ = {p["ahn"][0] for p in ps if p.get("ahn")}
print("=== chart arithmetic, live ===")
print("   persons.json entries      :", len(ps))
print("   entries with an ahn (CARDS):", len([p for p in ps if p.get("ahn")]))
print("   distinct ahn              :", len(occ))
empty = {s for a in occ for s in (2 * a, 2 * a + 1) if s not in occ}
print("   empty parent slots        :", len(empty))
print("   by_ahn entries            :", len(ba))


def cards(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    i = h.find("var P = [")
    if i < 0:
        return None
    arr, _ = json.JSONDecoder().raw_decode(h[i + 8:])
    return arr


print()
print("=== deployed pages, live ===")
for rel in ("deploy/main/index.html", "deploy/share/index.html"):
    P = cards(rel)
    if P is None:
        print(f"   {rel}: no var P")
        continue
    c331 = [c for c in P if c.get("ahn") == 331]
    print(f"   {rel}: {len(P)} cards | ahn331 t={c331[0]['t'] if c331 else 'ABSENT'}")

print()
print("=== the GEDCOM's ids for the ahn 98/99 pair ===")
g = open("record/hunter-knotts.ged", encoding="utf-8", errors="replace").read().splitlines()
for i, l in enumerate(g):
    if re.match(r"^1 NAME (David /Sherry/|Eliza /\[Sherry\?\]/)", l.strip()):
        print(f"   ged:{i}: {g[i-1].strip()}  ->  {l.strip()}")
    if "Caspar /Br" in l or ("Anna /Br" in l and i > 0):
        print(f"   ged:{i}: {g[i-1].strip()}  ->  {l.strip()}")

print()
print("=== git: what the other session changed ===")
print(subprocess.run(["git", "log", "--oneline", "-8"], capture_output=True, text=True).stdout)
print(subprocess.run(["git", "status", "--porcelain", "--", "record/"], capture_output=True, text=True).stdout or "   record/ CLEAN")

print("=== line endings of record/persons.json ===")
b = open("record/persons.json", "rb").read()
print("   CRLF:", b.count(b"\r\n"), " bare LF:", b.count(b"\n") - b.count(b"\r\n"), " ends with newline:", b.endswith(b"\n"))
