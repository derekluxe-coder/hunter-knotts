#!/usr/bin/env python3
"""sweep.py — look for the errors nobody has looked for yet.

WHY
---
On 1 Sep 2026 Derek asked what else is wrong that he cannot see. Every gate
built so far checks something that had ALREADY GONE WRONG once: a hedge word, an
invented page count, a hand-typed ledger, a shrunken image. None of them looks
for a class of error that has not bitten yet.

This does. It applies arithmetic and biology to the record and reports anything
impossible or implausible, whether or not that kind of mistake has been made
before. It is deliberately noisy: a flag here is a QUESTION, not a verdict.

WHAT IT CHECKS
--------------
  1. A person born after their own child.
  2. A parent under 13 or over 60 at a child's birth.
  3. A death before a birth, or a marriage after a death.
  4. Someone alive past 105.
  5. Two facts about one person whose dates contradict, with no conflict logged.
  6. A fact whose quote does not contain the person's surname.
  7. A CONFIRMED fact resting on a single source with no corroboration named.
  8. A source cited by many events but carrying no transcription.
  9. Coverage ledgers with unread units under a stated conclusion.
 10. Image debt: facts with no document image on the sites.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(ROOT, "record")

events = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
persons = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
sources = {s["id"]: s for s in json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))}
conflicts = json.load(open(os.path.join(REC, "conflicts.json"), encoding="utf-8"))
negatives = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))

FLAGS = []


def flag(kind, msg):
    FLAGS.append((kind, msg))


def year(d):
    if not d:
        return None
    m = re.search(r"(1[5-9]\d\d|20\d\d)", str(d))
    return int(m.group(1)) if m else None


by_ahn = {}
for e in events:
    a = e.get("person_ahn")
    if a is not None:
        by_ahn.setdefault(a, []).append(e)

name_of = {}
for p in persons:
    for a in p.get("ahn") or []:
        name_of[a] = p["name"]


def first(ahn, typ):
    for e in by_ahn.get(ahn, []):
        if e.get("type") == typ:
            y = year(e.get("date"))
            if y:
                return y, e
    return None, None


# ---------------------------------------------------------------- 1-4. biology
for ahn, evs in by_ahn.items():
    nm = name_of.get(ahn, f"ahn {ahn}")
    b, be = first(ahn, "birth")
    d, de = first(ahn, "death")
    if b and d:
        if d < b:
            flag("IMPOSSIBLE", f"{nm} (ahn {ahn}): dies {d}, born {b}")
        elif d - b > 105:
            flag("IMPLAUSIBLE", f"{nm} (ahn {ahn}): lives {d - b} years ({b}\u2013{d})")
    for e in evs:
        if e.get("type") == "marriage" and d:
            my = year(e.get("date"))
            if my and my > d:
                flag("IMPOSSIBLE", f"{nm} (ahn {ahn}): marries {my}, died {d} [{e['event_id']}]")
        if e.get("type") == "marriage" and b:
            my = year(e.get("date"))
            if my and my - b < 13:
                flag("IMPLAUSIBLE", f"{nm} (ahn {ahn}): marries at {my - b} [{e['event_id']}]")

    # parent/child arithmetic, using the ahnentafel: child of ahn N is N//2
    if ahn > 1 and b:
        cb, _ = first(ahn // 2, "birth")
        if cb:
            gap = cb - b
            cn = name_of.get(ahn // 2, f"ahn {ahn // 2}")
            if gap < 0:
                flag("IMPOSSIBLE", f"{nm} (ahn {ahn}) born {b}, but child {cn} born {cb} \u2014 BEFORE the parent")
            elif gap < 13:
                flag("IMPLAUSIBLE", f"{nm} (ahn {ahn}) is {gap} at the birth of {cn}")
            elif gap > 60:
                flag("IMPLAUSIBLE", f"{nm} (ahn {ahn}) is {gap} at the birth of {cn}")

# ------------------------------------------------- 5. contradictions unlogged
logged = {c.get("subject_ahn") for c in conflicts if "RESOLVED" not in str(c.get("status", "")).upper()}
for ahn, evs in by_ahn.items():
    for typ in ("birth", "death", "marriage"):
        ys = {year(e.get("date")) for e in evs
              if e.get("type") == typ and year(e.get("date"))
              and e.get("date_precision") != "range"}
        if len(ys) > 1 and ahn not in logged:
            flag("UNLOGGED", f"{name_of.get(ahn, ahn)} (ahn {ahn}): {typ} dated {sorted(ys)} "
                             f"in different events, and no open conflict")

# ------------------------------------------------ 6. quote does not name them
for e in events:
    if e.get("subject_is_not_a_person"):
        continue
    nm = str(e.get("person_name") or "")
    q = str(e.get("quote") or "")
    if not nm or not q:
        continue
    surname = [t for t in re.sub(r"[\u201c\u201d\"',]", "", nm).split() if len(t) > 3]
    surname = surname[-1] if surname else None
    if not surname:
        continue
    # A quote drawn from ONE FIELD of a document a person is plainly the subject
    # of — a cause-of-death line, a burial line, a census column — does not
    # repeat the surname, and demanding it is noise. What actually matters is a
    # quote that names SOMEONE ELSE and no one else: that is where a fact gets
    # attached to the wrong person.
    stem = surname[:4].lower()
    if stem in q.lower():
        continue
    others = set(re.findall(r"\b[A-Z][a-z\u00e4\u00f6\u00fc]{3,}(?:er|ers|in|inn|man|mann|son)\b", q))
    others = {o for o in others if o[:4].lower() != stem}
    single_field = re.match(r"^\s*\d+\.|^[A-Z][A-Z ]{4,}:|^(Immediate cause|Due to|PLACE OF|DATE OF|The CAUSE)", q)
    if others and not single_field:
        flag("WRONG-PERSON?", f"{e['event_id']}: quote names {sorted(others)[:3]} but not "
                              f"{surname} \u2014 is this fact on the right card?")
    elif not single_field and len(q) > 40:
        flag("WEAK", f"{e['event_id']}: quote never names {surname} \u2014 {q[:55]}\u2026")

# --------------------------------------- 7. confirmed on one source, no reason
for e in events:
    if not str(e.get("confidence", "")).startswith("CONFIRMED"):
        continue
    if len(e.get("source_ids") or []) > 1:
        continue
    if not str(e.get("single_source_reason") or "").strip():
        flag("WEAK", f"{e['event_id']}: CONFIRMED on one source with no single_source_reason")

# ------------------------------------------- 8. heavily used, no transcription
use = {}
for e in events:
    for s in e.get("source_ids") or []:
        use[s] = use.get(s, 0) + 1
for s, n in sorted(use.items(), key=lambda x: -x[1]):
    if n >= 4 and s in sources and not sources[s].get("transcription"):
        flag("DEBT", f"{s} carries {n} facts but has no transcription on file")

# ------------------------------------------ 9. conclusions over unread units
for n in negatives:
    cov = n.get("coverage")
    if not cov:
        continue
    unread = [u for u, r in (cov.get("units") or {}).items() if r.get("status") != "read"]
    if unread and re.search(r"\bnot found\b|\bno .* appears\b|\babsent\b", str(n.get("result", "")), re.I):
        if "NOT COUNT" not in str(n.get("result", "")).upper() and \
           "HAVE NOT BEEN" not in str(n.get("result", "")).upper():
            flag("OVERREACH", f"{n['negative_id']}: states a negative finding while {len(unread)} "
                              f"units are unread and does not say so")

# ----------------------------------------------------------- 10. image debt
noimg = [e for e in events
         if not any(sources.get(s, {}).get("on_server") for s in (e.get("source_ids") or []))]
if noimg:
    flag("DEBT", f"{len(noimg)} facts rest on no document image published here")

if __name__ == "__main__":
    order = ["IMPOSSIBLE", "UNLOGGED", "OVERREACH", "IMPLAUSIBLE", "WEAK", "DEBT"]
    print(f"SWEEP \u2014 {len(FLAGS)} flags over {len(events)} events, {len(persons)} people\n")
    for kind in order:
        rows = [m for k, m in FLAGS if k == kind]
        if not rows:
            continue
        print(f"  {kind}  ({len(rows)})")
        for m in rows[:12]:
            print(f"     {m}")
        if len(rows) > 12:
            print(f"     \u2026 and {len(rows) - 12} more")
        print()
    sys.exit(1 if any(k == "IMPOSSIBLE" for k, _ in FLAGS) else 0)
