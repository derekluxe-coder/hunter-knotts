#!/usr/bin/env python3
"""mine_parent_column.py — recover the parent column the curated build throws away.

WHY THIS EXISTS (20 Sep 2026). GEDmatch's GEDCOM search results table carries a
trailing Details cell of the form `, FATHER: <x>, MOTHER: <y>`. That cell WRAPS onto
the following line of the scraped text, so it arrives in the raw checkpoint as a bare
name sitting at the head of the NEXT row. gm_tree_pull.build() never looked at it:
every `father` and `mother` in every curated TREE_*.json is null.

The cost was measured, not guessed. In ged_8014119.json the discarded column held
"Jane Elizabeth Young" on 12 rows and "Mary Evison" on 1 — two surnames that reached
no published file at all. ged_6214816.json holds far more.

These are MOTHER-side names, which is exactly where a surname sweep is structurally
blind: the sweep can only ask for surnames on the chart, and a wife's maiden name is
usually not one of them. That is what makes this column worth mining.

READ-ONLY on its inputs. Writes one new file per GEDCOM; never touches the curated file.
"""
import collections
import json
import os
import re
import sys

# .../scratch/dna/capture_tools/mine_parent_column.py -> repo root is FOUR levels up
REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
CKPT = os.path.join(REPO, "scratch", "dna", "tree_ckpt")
OUTDIR = os.path.join(REPO, "dna", "gedmatch")

HDR = "Manage Cookies\t#\tUploaded\tEmail\tGEDCOM ID : Indiv. ID\tDetails\t"
# One results row: "<n>.\t<uploaded>\t<email>\t<ged> : <id>\t<name, b. ..., d. ...>"
ENTRY = re.compile(r"(?:^|\t)(\d+)\.\t[^\t]*\t[^\t]*\t(\d+)\s*:\s*(\w+)\t(.*)$")
# The wrapped tail: everything before a MANDATORY tab that precedes "<n>.".
# The tab must not be optional — making it optional lets the row number itself
# be captured as a "parent name", which produced surnames like "1" and "3".
TAIL = re.compile(r"^([^\t]*)\t\d+\.\t")

# Not names: both-unknown markers, privacy masks, pure punctuation/digits.
SKIP = {", FATHER: ??, MOTHER: ??", ", MOTHER: ??", ", FATHER: ??", "HIDDEN HIDDEN", ""}


def parse(rows):
    ents = []
    for raw in rows:
        s = raw.rstrip("\n")
        body = s.split(HDR)[-1] if HDR in s else s
        m = ENTRY.search(body)
        if not m:
            continue
        tm = TAIL.match(s)
        tail = tm.group(1).strip() if tm else ""
        if "Manage Cookies" in tail:
            tail = ""
        ents.append({"tail": tail, "num": int(m.group(1)), "id": m.group(3),
                     "rest": m.group(4)})
    return ents


def mine(ged):
    path = os.path.join(CKPT, f"ged_{ged}.json")
    ck = json.load(open(path, encoding="utf-8"))
    ents = parse(ck["rows"])

    # A tail belongs to the entry numbered ONE LOWER in the same result block —
    # the row it wrapped off the end of.
    link = {}
    for i, e in enumerate(ents):
        if e["tail"] and i > 0 and ents[i - 1]["num"] == e["num"] - 1:
            link.setdefault(ents[i - 1]["id"], e["tail"])

    named = {k: v for k, v in link.items()
             if v not in SKIP and not re.fullmatch(r"[\d\W]+", v)}

    name_of = {}
    for e in ents:
        name_of.setdefault(e["id"], e["rest"].split(", b.")[0].strip())

    cur_path = os.path.join(OUTDIR, f"TREE_{ged}_20260920.json")
    cur = json.load(open(cur_path, encoding="utf-8")) if os.path.exists(cur_path) else {}
    cur_sur = {(p.get("name") or "").split()[-1]
               for p in cur.get("people", []) if p.get("name")}
    terms = set(cur.get("terms_searched", []))

    sur = collections.Counter(v.split()[-1] for v in named.values() if v.split())
    new_sur = {s: c for s, c in sur.items() if s not in cur_sur}

    out = {
        "ged": ged,
        "captured": "2026-09-20",
        "source": f"scratch/dna/tree_ckpt/ged_{ged}.json",
        "method": (
            "RECOVERED from the trailing FATHER:/MOTHER: column of the raw checkpoint. "
            "The curated build discards that column entirely (every father/mother in "
            f"TREE_{ged}_20260920.json is null), so these names appear in NO published "
            "file. The column wraps onto the following raw line; a tail is attributed to "
            "the entry numbered one lower in the same result block."),
        "caveat": (
            "CAPTURED = the parent-name string, and which child id it trails. "
            "INFERRED = that the person is the MOTHER — the column is FATHER:/MOTHER: and "
            "these are overwhelmingly female given names, while the FATHER half is usually "
            "lost to the wrap. THIS IS A MEMBER TREE: it settles nothing, fills no slot, "
            "and names documents to order at most."),
        "entries_parsed": len(ents),
        "parent_links_recovered": len(link),
        "named_parent_links": len(named),
        "surnames_recovered": dict(sorted(sur.items(), key=lambda kv: (-kv[1], kv[0]))),
        "surnames_absent_from_curated_people": dict(
            sorted(new_sur.items(), key=lambda kv: (-kv[1], kv[0]))),
        "surnames_that_were_never_search_terms": sorted(s for s in sur if s not in terms),
        "links": [{"child_id": k, "child_name": name_of.get(k, "?"), "parent_named": v}
                  for k, v in sorted(named.items())],
    }
    dest = os.path.join(OUTDIR, f"MINED_PARENTS_{ged}_20260920.json")
    json.dump(out, open(dest, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"[{ged}] entries={len(ents)} links={len(link)} named={len(named)} "
          f"surnames={len(sur)} -> {dest}")
    for s, c in sorted(sur.items(), key=lambda kv: (-kv[1], kv[0])):
        flag = "" if s in cur_sur else "  <- NOT a person in the curated file"
        print(f"      {s:<20} x{c}{flag}")
    return out


if __name__ == "__main__":
    geds = sys.argv[1:] or ["6214816", "8014119"]
    for g in geds:
        mine(g)
