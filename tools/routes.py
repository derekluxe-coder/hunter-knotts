#!/usr/bin/env python3
"""routes.py — the determinate routes to a person's PARENTS, computed from what the
record already knows about the child (5 Sep 2026). RESUME rule 10b: never guess where
to look when a determinate route exists; rule 11: take both routes; rule 18: go to the
body that CREATED the record. An index is a finding aid, never the finding.

    python tools/routes.py 64          # routes to the parents of ahn 64
    python tools/routes.py --top 8     # routes for the top slots of the growth queue

A route line says WHAT record, WHO holds it, whether it NAMES THE PARENTS outright,
and which LANE works it:
  lane A = Derek's Chrome (FamilySearch as DerekMHunter, Ancestry, newspapers.com,
           Find a Grave) — ONE lane, worked by the orchestrator, serial;
  lane B = free archives reachable without a login (catalog.archives.gov, Chronicling
           America / Hoosier State Chronicles, Internet Archive, Matricula frames) —
           parallel research subagents;
  lane C = reading — blind controlled readers for handwriting (parallel subagents).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")
GERMAN = re.compile(r"humprechtshausen|mechenried|reichmannshausen|franconia|bavaria|bayern|w[üu]rzburg|eydhausen", re.I)

def _load(name):
    p = os.path.join(REC, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

def _person(ahn):
    for p in _load("persons_joined.json") or []:
        if ahn in (p.get("ahn") or []):
            return p
    return None

def _years(p, events):
    lp = p.get("life_parsed") or {}
    b = (p.get("birth") or {}).get("date") or lp.get("birth_year")
    d = (p.get("death") or {}).get("date") or lp.get("death_year")
    m = (p.get("marriage") or {}).get("date")
    def yr(x):
        m_ = re.search(r"\d{4}", str(x or ""))
        return int(m_.group(0)) if m_ else None
    b, m, d = yr(b), yr(m), yr(d)
    # fallback: the legacy life string ("20 Oct 1867 New Albany – 13 Dec 1922 Alexandria")
    ls = str(p.get("life_string") or "")
    if (b is None or d is None) and ls:
        parts = re.split(r"\s[–-]\s", ls, maxsplit=1)
        if b is None:
            b = yr(parts[0])
        if d is None and len(parts) > 1:
            d = yr(parts[1])
    return b, m, d

def _places(p, events):
    blob = " ".join(str(e.get("place") or "") for e in events)
    for k in ("birth", "death", "marriage"):
        blob += " " + str((p.get(k) or {}).get("place") or "")
    return blob

def routes_for(ahn):
    p = _person(ahn)
    if not p:
        return [f"ahn {ahn}: not on the chart"]
    events = [e for e in (_load("events.json") or []) if e.get("person_ahn") == ahn]
    b, m, d = _years(p, events)
    places = _places(p, events)
    if not places.strip():
        places = str(p.get("life_string") or "")
    out = [f"ahn {ahn} {p.get('name')} — born {b or '?'}, married {m or '?'}, died {d or '?'}; places on file: {places.strip()[:90] or 'none'}"]
    if not (b or m or d):
        out.append("  0. NOTHING DATED ON FILE for this person: first document the child (their own death/marriage/census record), then the parents. Start with FamilySearch search by name + the parent/spouse names the chart carries.")
    if GERMAN.search(places + " " + str(p.get("name"))):
        out += [
          "  1. [lane B/C] the child's BAPTISM entry (Mechenried 03160 / earlier 03158-03159) — names both parents; locate by the Registerband index 03161 (folio + year), then open the folio.",
          "  2. [lane B/C] the child's MARRIAGE entry — Mechenried marriages name BOTH sets of parents in full (the 1801 Werb entry did).",
          "  3. [lane B/C] the Humprechtshausen Familienbuch 03168 household sheet — names the householder's own parents; surname index at the front.",
          "  Both 1 and 2 when both exist (rule 11). Read through reading_engine.py with controls; record the crop (rule 22).",
        ]
        return out
    # American routes, ordered by how directly the record names the parents
    ky = bool(re.search(r"kentucky|jessamine", places, re.I))
    ind = bool(re.search(r"indiana|madison|floyd|howard|tipton|new albany|alexandria|elwood|anderson", places, re.I))
    if d and d >= 1900 and (ind or not ky):
        out.append(f"  1. [lane A] the child's DEATH CERTIFICATE ({d}) — Indiana certificates 1900+ name father and mother (maiden name) and their birthplaces: FamilySearch 'Indiana Death Certificates, 1899-2011' (images) / Ancestry 60716. The informant is named: weigh it.")
    if d and 1911 <= d and ky:
        out.append(f"  1. [lane A] the child's DEATH CERTIFICATE ({d}) — Kentucky certificates 1911+ name both parents: FamilySearch 'Kentucky Death Records, 1911-1965'.")
    if m and m >= 1882 and (ind or not ky):
        out.append(f"  2. [lane A] the child's MARRIAGE record ({m}) — Indiana marriage returns/applications 1882+ name parents; 1905+ applications name parents' birthplaces: FamilySearch 'Indiana Marriages, 1811-2019' (images) — open the IMAGE, not the index row.")
    if m and ky:
        out.append(f"  2. [lane A] the child's MARRIAGE BOND ({m}) — Kentucky bonds name the bondsman (often a father or brother) and a consent note for minors: FamilySearch 'Kentucky, County Marriages, 1797-1954' (images).")
    if b:
        cens = [y for y in (1850, 1860, 1870, 1880) if b <= y <= b + 20]
        if cens:
            out.append(f"  3. [lane A] the child in a CENSUS household as a child: {', '.join(map(str, cens))} — 1850-1870 give the household head and birthplaces only (relationship NOT stated); 1880 states relationship. A household is a lead to the parents' own records, not proof of parentage by itself.")
        if b < 1840:
            out.append("  3. [lane A] born before 1840, so a child is only a tick mark in the census: use the candidate father's PROBATE / WILL (FamilySearch images — 'Kentucky Probate Records, 1727-1990' / 'Indiana Wills and Probate Records, 1798-1999'; county will books) — a will naming the child as son/daughter is the determinate record. Deeds and guardianships likewise.")
    if not d:
        out.append("  1. [lane A] the child's DEATH record (year unknown — find it first: FamilySearch search by name, spouse, county; an Indiana certificate 1900+ names the parents).")
    if not m:
        out.append("  2. [lane A] the child's MARRIAGE record (year unknown — FamilySearch 'Indiana Marriages, 1811-2019' / 'Kentucky, County Marriages' by name and county; 1882+ Indiana records name parents; the bride's maiden name comes from here).")
    if d:
        out.append(f"  4. [lane B] OBITUARY / death notice ({d}): Chronicling America (loc.gov, free, OCR) and Hoosier State Chronicles (Indiana, free) for 1836-1963; newspapers.com via lane A. Obituaries name parents and siblings; they are informant statements — tier PROBABLE unless corroborated.")
        out.append(f"  5. [lane A] GRAVESTONE / cemetery record ({d}): Find a Grave via Chrome (lead only; the stone photo is the document).")
    if b and b < 1830:
        out.append("  6. [lane B] catalog.archives.gov — Revolutionary / 1812 pension and bounty-land files name wives, children and heirs; transcriptions beside every page (rule 18).")
    out.append("  Work at least TWO of these (rule 11). Every citation gets its image (screenshot the FamilySearch viewer, upload, register). Same name is not same person: the record must name the relationship FOR THIS PERSON.")
    return out

def main():
    if "--top" in sys.argv:
        n = int(sys.argv[sys.argv.index("--top") + 1]) if len(sys.argv) > sys.argv.index("--top") + 1 else 8
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import growth_queue
        q = growth_queue.build()
        seen = set()
        for r in q["empty_slots"]:
            if r["child_ahn"] in seen:
                continue
            seen.add(r["child_ahn"])
            print("\n".join(routes_for(r["child_ahn"])))
            print()
            if len(seen) >= n:
                break
    else:
        for a in sys.argv[1:]:
            if a.isdigit():
                print("\n".join(routes_for(int(a))))
                print()

if __name__ == "__main__":
    main()
