# -*- coding: utf-8 -*-
"""Independent privacy audit of the two placement outputs.

Deliberately does NOT reuse placement_new_cousins.gate(): different code, different logic,
so a hole in the gate is not repeated here. It searches the raw text of both outputs for
every kit number, email and display name that exists in any GEDmatch source file.

A hit is reported as a LEAK unless it is explained, and the only two explanations allowed
are stated here and printed with their counts:
  (a) the matched text is a WORD FRAGMENT, not a whole token - 'Ed C' inside 'published cut
      points' is not an identification;
  (b) the whole token is a word record/persons.json itself publishes (a chart person's own
      name), or a column value of the source file that is not personal ('23andMe').

Exit code 0 only if nothing survives as a leak.
"""
import json, os, re, sys

ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT, "dna", "gedmatch")
OUTS = ("NEW_COUSIN_PLACEMENT_20260920.json", "NEW_COUSIN_PLACEMENT_20260920.md")


def main():
    texts = {f: open(os.path.join(G, f), encoding="utf-8").read() for f in OUTS}

    vals = set()
    for r in json.load(open(os.path.join(G, "NEW_vs_FTDNA_20260919.json"), encoding="utf-8")):
        vals |= {r.get("kit_num"), r.get("kit_num_ext"), r.get("email"), r.get("name"),
                 str(r.get("WikiTreeNameID") or "")}
    for r in json.load(open(os.path.join(G, "onetomany_20260919.json"), encoding="utf-8"))["data"]:
        vals |= {r.get("kit_num"), r.get("kit_num_ext"), r.get("email"), r.get("name")}
    for s in json.load(open(os.path.join(G, "segments_20260919.json"), encoding="utf-8"))["segments"]:
        vals |= {s[0], s[7], s[9]}
    for c in json.load(open(os.path.join(G, "TRIANGULATION_CLUSTERS.json"), encoding="utf-8")):
        for m in c["members"]:
            vals |= {m.get("kit"), m.get("name")}
    # BLIND SPOT CLOSED 20 Sep 2026. triangulation_20260919.json was outside this universe and
    # it is the one capture in dna/gedmatch/ that stores UNMASKED plaintext email addresses -
    # 26 of them, in columns 3 and 6 of every 11-column row. It also names two kits and two
    # display names per row. Nothing had leaked, but a gate that cannot see the most sensitive
    # file on disk is not a gate, and this file is supposed to be the INDEPENDENT check.
    tri = json.load(open(os.path.join(G, "triangulation_20260919.json"), encoding="utf-8"))
    for r in tri.get("rows", []):
        if isinstance(r, list) and len(r) == 11:
            vals |= {r[1], r[2], r[3], r[4], r[5], r[6]}
    # The two 20 Sep GEDCOM captures. Measured: ZERO emails in either. They are here because
    # each carries a `ged` id that equals the id_family of exactly one row of the pool, so the
    # integer alone names that row's human, plus every person name in the uploaded tree.
    for f in ("TREE_6214816_20260920.json", "TREE_8014119_20260920.json"):
        p = os.path.join(G, f)
        if not os.path.exists(p):
            continue
        tb = json.load(open(p, encoding="utf-8"))
        vals.add(str(tb.get("ged") or ""))
        for per in tb.get("people", []):
            vals.add(str(per.get("ref_ged") or ""))
            # A living person in the capture has no name: the file stores the literal
            # placeholder 'HIDDEN' and sets living_hidden. That string names nobody, so it is
            # not a personal value; the file's own flag decides, not a hand-written word list.
            if not per.get("living_hidden"):
                vals.add(per.get("name"))
    vals = {str(v).strip() for v in vals if v and len(str(v).strip()) >= 4}

    # the record's own published words
    record_words = set()
    for p in json.load(open(os.path.join(ROOT, "record", "persons.json"), encoding="utf-8")):
        for t in re.findall(r"[A-Za-z0-9\u00C0-\u024F]+", str(p.get("name") or "")):
            record_words.add(t.lower())

    leaks, fragments, record_owned = [], [], []
    for f, text in texts.items():
        low = text.lower()
        for v in vals:
            vl = v.lower()
            if vl not in low:
                continue
            whole = re.search(r"(?<![A-Za-z0-9])" + re.escape(vl) + r"(?![A-Za-z0-9])", low)
            if not whole:
                fragments.append((f, v))
                continue
            toks = [t for t in re.findall(r"[A-Za-z0-9]+", vl)]
            if toks and all(t in record_words for t in toks):
                record_owned.append((f, v))
                continue
            leaks.append((f, v))
        for pat, what in ((r"(?<![A-Za-z0-9])[A-Za-z]{1,2}\d{6,7}(?![A-Za-z0-9])", "kit-shaped token"),
                          (r"[A-Za-z0-9._%+\-]*\*{2,}@", "masked email"),
                          (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "email")):
            for m in re.finditer(pat, text):
                leaks.append((f, what + ": " + m.group(0)))

    print("personal values searched for : %d" % len(vals))
    print("word-fragment coincidences   : %d (e.g. %s)"
          % (len(fragments), ", ".join(repr(v) for _, v in fragments[:4])))
    print("whole tokens the record owns : %d (e.g. %s)"
          % (len(record_owned), ", ".join(repr(v) for _, v in record_owned[:4])))
    print("LEAKS                        : %d" % len(leaks))
    for h in leaks[:20]:
        print("   ", h)
    return 1 if leaks else 0


if __name__ == "__main__":
    sys.exit(main())
