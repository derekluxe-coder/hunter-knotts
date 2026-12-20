#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\users\derek\hunter-knotts"
persons = json.load(open(ROOT + r"\record\persons_joined.json", encoding="utf-8"))
events  = json.load(open(ROOT + r"\record\events.json", encoding="utf-8"))
P = {p["id"]: p for p in persons}

print("### A. did the <given>in\\b branch EVER decide anyone? ###")
rows = json.load(open(ROOT + r"\scratch\_gedverify\sex_rows.json", encoding="utf-8"))
print("  tier-4 decisions by trigger:")
for r in rows:
    if r["tier"] == "4-register":
        print("    %-6s %-14s %s" % (r["id"], r["ged"], r["why"]))
print("  decided by the -in regex:",
      sum(1 for r in rows if r["tier"] == "4-register" and "regex" in (r["why"] or "")))

print()
print("### B. window straddle: E0077, token 'Brünner' ###")
e = next(x for x in events if x["event_id"] == "E0077")
q = e["quote"]; g = "Brünner"
seg = q[max(0, q.find(g) - 70): q.find(g) + 40]
print("  first %r at offset %d (inside the word %r)" % (g, q.find(g), q[q.find(g):q.find(g)+12]))
print("  WINDOW: %r" % seg)
print("  M-word in window:", re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", seg, re.I).group(0))
print("  F-word in window:", re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", seg, re.I).group(0))
print("  -> BOTH present; M is tested first, so M wins. The 'filius legitimus' is the GROOM")
print("     Caspar Glueckert's; the 'pudica Virgine' is the BRIDE Maria Margaretha Bruennerin's.")

print()
print("### C. regex-metachar safety of the un-escaped _given in re.search(_given + 'in\\\\b') ###")
bad = []
for p in persons:
    gtok = p["name"].split(",")[0].split()[-1] if p["name"] else ""
    if re.search(r"[.^$*+?()\[\]{}|\\]", gtok):
        bad.append((p["id"], p["name"], gtok))
for b in bad: print("   UNESCAPED METACHAR: %s %r -> _given=%r  (pattern %r)" % (b[0], b[1], b[2], b[2] + r"in\b"))
print("   count:", len(bad))

print()
print("### D. is P0130 'Anna Bruenner' the same woman as P0157 'Anna Kloeffel, nee Bruenner'? ###")
for pid in ("P0130", "P0157"):
    p = P[pid]
    print("  %s %r  events=%s father_id=%s mother_id=%s"
          % (pid, p["name"], [e["event_id"] for e in p.get("events", [])], p.get("father_id"), p.get("mother_id")))
    for n in (p.get("notes") or [])[:2]: print("       note: %s" % str(n)[:300])
print("  E0045 (P0130's own): %r" % next(x for x in events if x["event_id"] == "E0045")["quote"])
print("  E0102 (P0157's own): %r" % next(x for x in events if x["event_id"] == "E0102")["quote"])

print()
print("### E. every event quote that names 'Anna Bruenner'/'Bruennerin' ###")
for e in events:
    q = e.get("quote") or ""
    if re.search(r"Anna Br[üu]nner", q):
        print("  %s (%s, person_name=%r)\n       %r" % (e["event_id"], e.get("type"), e.get("person_name"), q[:260]))

print()
print("### F. provenance of P0164 'Nicolaus Bruenner, shepherd of Humprechtshausen' ###")
p = P["P0164"]
print("  events:", [x["event_id"] for x in p.get("events", [])], " source_ids:", p.get("source_ids"))
for e in events:
    if "Nicolaus Brünner" in str(e.get("person_name")) or "Nicolaus Brünner" in (e.get("quote") or "") \
       or "Nicolaus Brünner" in str(e.get("parents")):
        print("   referenced in %s (%s) person_name=%r parents=%s" % (e["event_id"], e.get("type"), e.get("person_name"), e.get("parents")))
