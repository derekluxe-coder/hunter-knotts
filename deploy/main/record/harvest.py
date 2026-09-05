#!/usr/bin/env python3
"""
harvest.py — move everything that lives ONLY on the page into the database.

Run ONCE. After this, the database is the sole source and the page can be
generated from scratch instead of patched.

WHY
Two stores had to agree — a database and a hand-built page — and nothing forced
them to. Every failure of 30-31 Aug 2026 sat on that seam: images that never
rendered, cards that never appeared, a tier code that meant something else, a
count typed by hand, twelve relatives with nowhere to stand. The seam was my
choice: on 30 Aug I built the database BESIDE the site rather than replacing it,
to avoid destroying Derek's prose. That was the right caution and the wrong
structure, and I kept patching the seam instead of removing it.

A clean rebuild would destroy what the page alone holds, so it is harvested
first: the confidence tier on every card, the life-span label including
deliberate words like "candidate", the starred mark, the "in short" summary,
the children lists, the collateral lists, the source line, and 498,614
characters of research prose.

Nothing is interpreted here. Everything is copied verbatim into persons.json
under a `page` key, so the generator can reproduce it exactly.
"""
import json, os, re

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(ROOT, "record")
SHELL = os.path.join(ROOT, "snap", "main", "index.html")


def extract_P(html):
    s = html.index("[", html.find("var P = ["))
    depth = 0; instr = False; esc = False
    for k in range(s, len(html)):
        c = html[k]
        if esc: esc = False; continue
        if c == "\\": esc = True; continue
        if c == '"': instr = not instr; continue
        if instr: continue
        if c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return json.loads(html[s:k + 1])


def strip_db(det):
    d = re.sub(r"<!--DB-->.*?<!--/DB-->", "", det or "", flags=re.S)
    d = re.sub(r"SOURCED RECORD:.*?\u2014 END SOURCED RECORD \u2014", "", d, flags=re.S)
    return d.lstrip()


def main():
    P = extract_P(open(SHELL, encoding="utf-8", errors="replace").read())
    persons = json.load(open(f"{REC}/persons.json"))
    by_ahn = {a: p for p in persons for a in p["ahn"]}

    CARRY = ("id", "t", "yr", "src", "kin", "col", "sum", "mark", "nt")
    harvested, unmatched, chars = 0, [], 0
    prose_store = {}
    for card in P:
        p = by_ahn.get(card.get("ahn"))
        if not p:
            unmatched.append((card.get("ahn"), card.get("nm")))
            continue
        page = {k: card[k] for k in CARRY if card.get(k)}
        prose = strip_db(card.get("det") or "")
        if prose:
            prose_store[p["id"]] = prose
            chars += len(prose)
        # the documents already filed to this card, as [path, caption]
        if card.get("docs"):
            page["docs"] = card["docs"]
        p["page"] = page
        harvested += 1

    json.dump(prose_store, open(f"{REC}/prose.json", "w"), indent=1, ensure_ascii=False)
    json.dump(persons, open(f"{REC}/persons.json", "w"), indent=1, ensure_ascii=False)
    print(f"harvested {harvested} of {len(P)} cards into record/persons.json")
    print(f"  research prose carried  : {chars:,} chars")
    print(f"  tiers carried           : {sum(1 for p in persons if p.get('page', {}).get('t'))}")
    print(f"  life-span labels carried: {sum(1 for p in persons if p.get('page', {}).get('yr'))}")
    print(f"  kin lists carried       : {sum(len(p.get('page', {}).get('kin') or []) for p in persons)}")
    print(f"  summaries carried       : {sum(1 for p in persons if p.get('page', {}).get('sum'))}")
    if unmatched:
        print(f"  UNMATCHED CARDS (would be lost): {unmatched}")
        raise SystemExit(1)
    print("  every card matched a person. Nothing would be lost by a rebuild.")


if __name__ == "__main__":
    main()
