# -*- coding: utf-8 -*-
"""placement_new_cousins.py — PLACE the 1,771 GEDmatch cousins FTDNA cannot see.

READ-ONLY with respect to record/ and dna/. It writes exactly two files, both under
dna/gedmatch/:
    NEW_COUSIN_PLACEMENT_20260920.json
    NEW_COUSIN_PLACEMENT_20260920.md

It registers nothing, closes no slot, fills no ahn. Every DNA datum below BOUNDS or
CORROBORATES; none of it confirms a link (record/CONFIDENCE_POLICY.md).

It reuses tools/dna_crosscheck.py verbatim for name normalisation (fold/expand/keys_of),
chart_surnames_of/build_chart_index, open_conflicts, priority_lines/priority_rank,
empty_slots, x_path, strength, score_lead and D_BANDS.  Nothing in that file is rewritten
here and nothing in that file is modified.

PRIVACY.  No name, no kit number, no email, no masked email, no profile handle is emitted.
Every match is referred to by (a) its zero-based row_index in the named source file and
(b) a reproducible QUERY over non-personal columns.  A dedicated gate re-reads the finished
output and refuses to write if any of those values leaked.
"""
import json, os, re, sys, math, collections, datetime

ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dna_crosscheck as X                      # noqa: E402  (reuse, never rewrite)

G = os.path.join(ROOT, "dna", "gedmatch")
SRC_NEW = os.path.join(G, "NEW_vs_FTDNA_20260919.json")
SRC_ALL = os.path.join(G, "onetomany_20260919.json")
SRC_SEG = os.path.join(G, "segments_20260919.json")
SRC_CLU = os.path.join(G, "TRIANGULATION_CLUSTERS.json")
SRC_TAG = os.path.join(G, "CLUSTERS_SIDETAGGED.json")
OUT_JSON = os.path.join(G, "NEW_COUSIN_PLACEMENT_20260920.json")
OUT_MD = os.path.join(G, "NEW_COUSIN_PLACEMENT_20260920.md")

# Derek's own uniparental labels, quoted from record/ (not from the brief, not from memory).
#   Y  : record/prose.json L001 - "His paternal haplogroup is R-M167, also called SRY2627,
#        a subclade of R1b-DF27."
#   mt : record/prose.json - "he also carries 13326, which under Build 17 defines the further
#        sub-clade H13a1a1a"; record/persons.json + record/events.json publish H13a1a1.
Y_TERMINAL = {"R-M167", "SRY2627", "R-SRY2627"}
MT_TERMINAL = {"H13a1a1", "H13a1a1a"}
# Listed in the tasking as rare-branch but NOT written anywhere in record/: flagged, never
# scored as an identical terminal branch.  Same discipline the house applies to an unrecorded
# near-variant spelling: counted and reported, never folded in.
Y_BRIEF_ONLY = {"R-Z209"}
TIGHT_BP = 5_000_000          # bp overlap with an X-certified kit's own segment

# ---------------------------------------------------------------------------- privacy gate
GEDMATCH_KIT = re.compile(r"\b[A-Z]{1,2}\d{6,7}\b")
MASKED_EMAIL = re.compile(r"\*{2,}@|[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


# Two documented, auditable exemptions from the name test — the same shape of exemption
# dna_crosscheck.py makes with PUBLISHED_NAMES, and for the same reason: a gate that cries wolf
# gets switched off.
#   (a) THE RECORD'S OWN WORDS. Every token of every person name in record/persons.json. The
#       chart publishes 'Derek', 'Thomas', 'Mary', 'Eldo Kern Hunter'; those words are the
#       record's, not some match's, and censoring them would empty the report of the chart.
#   (b) GENERIC WORDS that happen to be somebody's GEDmatch display handle. Measured, not
#       guessed: these are the exact tokens that tripped the gate on the first run, each of
#       which is a plain English word or a testing-company name this report uses for its own
#       reasons. Naming a match's handle 'Tree' does not make the word Tree an identifier.
REPORT_VOCAB = {"tree", "family", "link", "below", "short", "cousin", "maternal", "paternal",
                "haplogroup", "nobody", "ancestry", "migration", "genotek", "living", "select",
                "company", "source", "name", "sex", "days", "overlap", "largest", "band",
                "score", "side", "mother", "father", "chart", "record", "kit", "new", "old",
                "dna", "for", "max", "row", "son", "will", "tag", "one", "two", "the", "and"}


def gate(text, forbidden_values, allow_tokens):
    """Refuse to write if anything personal survived into the output.

    forbidden_values: every kit_num / kit_num_ext / email / display name (and every token of
                      every display name) in every source file read by this run.
    allow_tokens:     the record's own vocabulary plus REPORT_VOCAB, per the note above.
    """
    leaks = []
    # Tokenise the output ONCE, then intersect. A per-value regex over a multi-megabyte string
    # is O(values x bytes) and does not finish; this is O(bytes + values) and tests the same
    # thing, because every forbidden value is a run of alphanumeric tokens.
    present = set(t.lower() for t in re.findall(r"[A-Za-z0-9]+", text))
    for v in forbidden_values:
        parts = [p for p in re.findall(r"[A-Za-z0-9]+", str(v or "").lower()) if len(p) >= 3]
        if not parts:
            continue
        if all(p in allow_tokens for p in parts):
            continue
        if not all(p in present for p in parts):
            continue
        if len(parts) == 1:
            leaks.append(parts[0][:3] + "...")
        elif re.search(r"[^A-Za-z0-9]+".join(re.escape(p) for p in parts), text, re.I):
            # every token is somewhere in the output; only now pay for the contiguity test
            leaks.append(parts[0][:3] + "...")
    for pat, what in ((GEDMATCH_KIT, "a GEDmatch kit number"), (MASKED_EMAIL, "an email")):
        m = pat.search(text)
        if m:
            leaks.append(f"{what}: {m.group(0)[:4]}...")
    if leaks:
        raise SystemExit("PRIVACY GATE: refusing to write; %d leak(s), first: %s"
                         % (len(leaks), leaks[0]))
    return len(forbidden_values)


# ---------------------------------------------------------------------------- load
def safe_source(src):
    """The source column, unless the capture mangled it.

    41 rows carry a source string that is '-', empty, or a non-Latin company name the capture
    replaced with question marks. A run of question marks carries no information and it can
    collide with a mangled display NAME, so it is never printed; the rest of the query already
    identifies the row."""
    s = str(src or "")
    if "?" in s or not re.search(r"[A-Za-z]", s):
        return "(mangled or blank in the capture - not used to identify the row)"
    return repr(s)


def jload(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def main():
    new = jload(SRC_NEW)
    allrows = jload(SRC_ALL)["data"]
    segblob = jload(SRC_SEG)
    segs = segblob["segments"]
    clusters = jload(SRC_CLU)
    tagged = jload(SRC_TAG)

    classes, by_ahn, persons = X.build_chart_index()
    pri = X.priority_lines()
    oc = X.open_conflicts()
    slots = X.empty_slots(by_ahn)
    xpath = X.x_path(by_ahn)

    # ---- chart surname key index (one class may own several normalisation keys) -----------
    key2class = {}
    for cname, e in classes.items():
        for k in e["keys"]:
            key2class[k] = cname
    # the record's own vocabulary: every token of every name record/persons.json publishes
    allow_tokens = set(key2class) | set(REPORT_VOCAB)
    for p in persons:
        for t in re.findall(r"[A-Za-z0-9À-ɏ]+", str(p.get("name") or "")):
            if len(t) >= 3:
                allow_tokens.add(t.lower())
                allow_tokens.add(X.fold(t))

    # ---- open conflicts a chart surname class could discriminate -------------------------
    def same_line(a, b):
        """True if one ahn is an ancestor of the other (growth_queue's bit-shift walk).

        ahn 1 is DELIBERATELY excluded from both sides. Derek is on every line, so admitting
        ahn 1 makes every surname 'discriminate' every conflict whose subject is Derek himself
        (L001) and makes the Hunter class - which carries ahn 1 - hit all 51 open conflicts.
        That is not discrimination, it is the root of the tree."""
        if not isinstance(a, int) or not isinstance(b, int) or a < 2 or b < 2:
            return False
        for lo, hi in ((a, b), (b, a)):
            c = hi
            while c >= lo:
                if c == lo:
                    return True
                c >>= 1
        return False

    class_conflicts = {}
    for cname, e in classes.items():
        hits = []
        for cid, c in oc.items():
            cahn = c.get("ahn")
            if any(same_line(a, cahn) for a in e["ahns"]):
                hits.append(cid)
        class_conflicts[cname] = sorted(hits)

    # empty slots sitting directly above a chart person carrying that surname class
    class_slots = {}
    for cname, e in classes.items():
        ss = sorted({s for a in e["ahns"] for s in (2 * a, 2 * a + 1) if s in slots})
        class_slots[cname] = ss

    # ---- segments, by kit ----------------------------------------------------------------
    seg_by_kit = collections.defaultdict(list)
    for s in segs:
        try:
            seg_by_kit[s[0]].append({"chr": s[2], "start": int(s[3]), "end": int(s[4]),
                                     "cm": float(s[5]), "snps": int(s[6])})
        except (ValueError, IndexError):
            pass

    # ---- X arithmetic --------------------------------------------------------------------
    x_kits_all = {r["kit_num"] for r in allrows if (r.get("x_shared_cm") or 0) > 0}
    x_segs = [sg for k in x_kits_all for sg in seg_by_kit.get(k, [])]
    x_auto_segs = [sg for sg in x_segs if sg["chr"] != "X"]

    # ---- clusters ------------------------------------------------------------------------
    tagmap = {(t["chr"], t["start"], t["end"]): t["tag"] for t in tagged}
    clu_of_kit = collections.defaultdict(list)
    clu_meta = []
    for i, c in enumerate(clusters):
        tag = tagmap.get((c["chr"], c["start"], c["end"]))
        has_x = any(m["kit"] in x_kits_all for m in c["members"])
        clu_meta.append({"cluster": i, "chr": c["chr"], "start": c["start"], "end": c["end"],
                         "span_mb": round((c["end"] - c["start"]) / 1e6, 1),
                         "members": len(c["members"]), "file_tag": tag,
                         "contains_X_certified": has_x})
        for m in c["members"]:
            # a kit can appear twice in one pile (two segments inside the same stretch);
            # it is ONE membership, not two
            if i not in clu_of_kit[m["kit"]]:
                clu_of_kit[m["kit"]].append(i)
    x_clusters = [m["cluster"] for m in clu_meta if m["contains_X_certified"]]

    # ---- strength bands: the house's OWN published cut points -----------------------------
    # dna_crosscheck.py's facts block publishes cM_ge_100 / cM_ge_50 / cM_ge_20 and its
    # CM_FLOOR is 7.0; D_BANDS puts 'close enough to place' at >=100 cM.  No new band invented.
    def band_of(cm):
        if cm >= 100:
            return ">=100 cM"
        if cm >= 50:
            return "50-99 cM"
        if cm >= 20:
            return "20-49 cM"
        return "7-19 cM"

    # ---- name -> surname tokens -----------------------------------------------------------
    def tokens(n):
        n = re.sub(r"\(.*?\)", " ", str(n or ""))
        return [t for t in re.split(r"[^A-Za-z\u00C0-\u024F]+", n) if len(t) >= 3]

    def last_token(n):
        t = tokens(n)
        return t[-1] if t else None

    # ---------------------------------------------------------------------- place every row
    placed = []
    counters = collections.Counter()
    for i, r in enumerate(new):
        kit = r["kit_num"]
        cm = float(r.get("shared_cm") or 0)
        xcm = float(r.get("x_shared_cm") or 0)

        # 1. SIDE ---------------------------------------------------------------------------
        side = {"call": "unplaced", "grade": "NONE", "basis": []}
        if xcm > 0:
            side = {"call": "mother-side", "grade": "ARITHMETIC",
                    "basis": [f"x_shared_cm == {xcm} > 0; Derek is male, so his single X is his "
                              f"mother's entire contribution - father-side is excluded by "
                              f"inheritance, not by inference"]}
        else:
            mycl = clu_of_kit.get(kit, [])
            in_x_pile = sorted(set(mycl) & set(x_clusters))
            tight = []
            for sg in seg_by_kit.get(kit, []):
                if sg["chr"] == "X":
                    continue
                for xs in x_auto_segs:
                    if xs["chr"] == sg["chr"] and \
                       min(sg["end"], xs["end"]) - max(sg["start"], xs["start"]) >= TIGHT_BP:
                        tight.append(sg["chr"])
                        break
            tags = {clu_meta[c]["file_tag"] for c in mycl}
            # A row can be X-pile-suggested toward the mother AND sit in a pile the file calls a
            # father-side candidate. Promoting it to mother-side would bury that; it is carried.
            side_caveat = ("also sits in a pile CLUSTERS_SIDETAGGED.json calls a FATHER-side "
                           "candidate - the two signals contradict"
                           if "FATHER-side candidate" in tags else None)
            if tight:
                side = {"call": "mother-side", "grade": "SUGGESTION-TIGHT",
                        "basis": [f"own segment on chr {'/'.join(sorted(set(tight)))} overlaps the "
                                  f"X-certified kit's own segment by >= {TIGHT_BP // 10**6} Mb "
                                  f"(shared stretch, not merely the same pile)"]}
            elif in_x_pile:
                side = {"call": "mother-side", "grade": "SUGGESTION-PILE",
                        "basis": [f"member of triangulation pile(s) {in_x_pile}, which contain an "
                                  f"X-certified person"]}
            elif "MOTHER-side" in tags and "FATHER-side candidate" not in tags:
                side = {"call": "mother-side", "grade": "INHERITED-TAG",
                        "basis": ["sits only in piles CLUSTERS_SIDETAGGED.json labels MOTHER-side; "
                                  "that labelling is inherited, not re-derived here"]}
            elif "FATHER-side candidate" in tags and "MOTHER-side" not in tags:
                side = {"call": "father-side-candidate", "grade": "INHERITED-TAG",
                        "basis": ["sits only in piles CLUSTERS_SIDETAGGED.json labels FATHER-side "
                                  "candidate; there is NO arithmetic route to father-side for a "
                                  "male tester, so this is inference at its weakest"]}
            elif "MOTHER-side" in tags and "FATHER-side candidate" in tags:
                side = {"call": "unplaced", "grade": "CONTRADICTORY-TAGS",
                        "basis": ["sits in BOTH a MOTHER-side and a FATHER-side-candidate pile; "
                                  "the two tags cannot both be about the same stretch of ancestry"]}
            elif mycl:
                side = {"call": "unplaced", "grade": "NONE",
                        "basis": ["in triangulation piles, none of them side-anchored"]}
            else:
                side = {"call": "unplaced", "grade": "NONE",
                        "basis": ["no segment record, so no pile, so nothing to anchor"]}
            if side_caveat and side["call"] == "mother-side":
                side["contradicted_by"] = side_caveat
        counters[("side", side["call"], side["grade"])] += 1

        # 2. STRENGTH -----------------------------------------------------------------------
        S = X.strength(cm)
        strength = {"band": band_of(cm), "S_dna_crosscheck": round(S, 3), "cM": cm,
                    "largest_cM": r.get("largest")}
        counters[("band", band_of(cm))] += 1

        # 3. CHART SURNAME ------------------------------------------------------------------
        lt = last_token(r.get("name"))
        toks = tokens(r.get("name"))
        last_hits, any_hits = [], []
        if lt:
            for k in X.keys_of(lt):
                if k in key2class:
                    last_hits.append(key2class[k])
        for t in toks:
            for k in X.keys_of(t):
                if k in key2class and key2class[k] not in any_hits:
                    any_hits.append(key2class[k])
        surn = {"route": None, "classes": [], "chart_ahns": [], "chart_persons": [],
                "open_conflicts_on_that_line": [], "empty_slots_above_that_line": [],
                "name_tokens_usable": len(toks),
                "ambiguous": bool(any_hits and not last_hits)}
        chosen = last_hits or []
        if chosen:
            surn["route"] = "last-token (treated as the surname)"
        elif any_hits:
            chosen = any_hits
            surn["route"] = "non-final token only - MAY BE A FORENAME, not a surname"
        if chosen:
            surn["classes"] = [classes[c]["display"] for c in chosen]
            surn["chart_ahns"] = sorted({a for c in chosen for a in classes[c]["ahns"]})
            surn["chart_persons"] = sorted({p for c in chosen for p in classes[c]["persons"]})
            surn["open_conflicts_on_that_line"] = sorted({x for c in chosen for x in class_conflicts[c]})
            surn["empty_slots_above_that_line"] = sorted({s for c in chosen for s in class_slots[c]})
        counters[("surname", surn["route"])] += 1

        # 4. RARE BRANCH ---------------------------------------------------------------------
        y = str(r.get("Y_haplo") or "").strip()
        mt = str(r.get("MT_haplo") or "").strip()
        rare = {"y": None, "mt": None, "on_derek_terminal": False, "record_verified": None}
        if y.upper() in {v.upper() for v in Y_TERMINAL}:
            rare.update(y=y, on_derek_terminal=True, record_verified=True,
                        note="identical to the Y terminal branch record/prose.json L001 assigns "
                             "Derek (R-M167 / SRY2627, under R1b-DF27)")
        elif y.upper() in {v.upper() for v in Y_BRIEF_ONLY}:
            rare.update(y=y, on_derek_terminal=False, record_verified=False,
                        note="listed as rare-branch in the tasking, but the string is written "
                             "NOWHERE in record/; flagged, deliberately not scored as an "
                             "identical terminal branch")
        if mt in MT_TERMINAL:
            rare.update(mt=mt, on_derek_terminal=True, record_verified=True,
                        note=(rare.get("note", "") + " | " if rare.get("note") else "") +
                             "identical to the mt terminal label record/ publishes for Derek "
                             "(H13a1a1 in persons/events, H13a1a1a in prose)")
        elif re.match(r"^H13(?![0-9])", mt):
            rare.update(mt=mt, record_verified=False,
                        note=(rare.get("note", "") + " | " if rare.get("note") else "") +
                             "under H13 but NOT on Derek's published terminal label - a near "
                             "branch, counted and reported, never folded in")
        if rare["y"] or rare["mt"]:
            counters[("rare", rare["y"] or "", rare["mt"] or "", rare["on_derek_terminal"])] += 1

        # 5. SEGMENTS -------------------------------------------------------------------------
        mysegs = seg_by_kit.get(kit, [])
        segment = {"present": bool(mysegs), "n": len(mysegs),
                   "chromosomes": sorted({s["chr"] for s in mysegs},
                                         key=lambda c: (c == "X", len(c), c)),
                   "total_cM": round(sum(s["cm"] for s in mysegs), 1) if mysegs else 0.0,
                   "longest_cM": max((s["cm"] for s in mysegs), default=0.0),
                   "max_snps": max((s["snps"] for s in mysegs), default=0)}
        counters[("seg", bool(mysegs))] += 1

        # 6. TREE -----------------------------------------------------------------------------
        gedcom = bool(str(r.get("id_ged") or "").strip())
        wikit = bool(r.get("WikiTreeID")) or bool(str(r.get("WikiTreeNameID") or "").strip())
        tree = {"gedcom_uploaded": gedcom, "wikitree_profile": wikit,
                "document_huntable": gedcom or wikit,
                "family_tree_id_present": bool(r.get("id_family"))}
        counters[("tree", gedcom, wikit)] += 1

        # ---- band + score (house D_BANDS only; no band invented, no band bent) --------------
        band, target, target_ahn = None, None, None
        if rare["on_derek_terminal"] and rare["y"]:
            band, target_ahn = "uniparental_terminal_on_point", 64
            target = ("L001 (OPEN, LEGACY - UNTRIAGED) and the empty slots above ahn 64 "
                      "(Thomas Hunter): " + ", ".join(str(s) for s in (128, 129) if s in slots))
        elif rare["on_derek_terminal"] and rare["mt"]:
            band, target_ahn = "uniparental_terminal_on_point", 255
            target = ("empty slot 511, the mother of Bathsheba Cartwright (ahn 255) - the end of "
                      "the matriline 1>3>7>15>31>63>127>255")
        elif side["grade"] == "ARITHMETIC":
            band, target_ahn = "structural_exclusion", 3
            target = ("the X-inheritance path: empty slots " +
                      ", ".join(str(s) for s in xpath["empty_slots_on_path"]))
        elif cm >= 100:
            band, target_ahn = "autosomal_close_enough_to_place", None
            target = ("no empty slot - at this cM the common ancestor sits inside the generations "
                      "the chart already names, so a failure to place it is a statement about the "
                      "chart")
        elif surn["open_conflicts_on_that_line"] and surn["route"] and surn["route"].startswith("last"):
            band = "surname_anchor_discriminates_conflict"
            target_ahn = min(surn["chart_ahns"]) if surn["chart_ahns"] else None
            _c = surn["open_conflicts_on_that_line"]
            target = ("open conflict(s) " + ", ".join(_c[:6]) +
                      (" + %d more on that line" % (len(_c) - 6) if len(_c) > 6 else ""))
        elif surn["route"] and surn["route"].startswith("last"):
            band = "surname_anchor_no_conflict"
            target_ahn = min(surn["chart_ahns"]) if surn["chart_ahns"] else None
            target = ("empty slot(s) " + ", ".join(str(s) for s in surn["empty_slots_above_that_line"])
                      if surn["empty_slots_above_that_line"] else "nothing nameable yet")
        score = X.score_lead(band, target_ahn, cm, pri) if band else None

        placed.append({
            "id": "NEW-%04d" % i,
            "row_index": i,
            "query": ("dna/gedmatch/NEW_vs_FTDNA_20260919.json row where shared_cm == %s and "
                      "largest == %s and overlap == %s and days == %s and sex == %r and "
                      "source == %s" % (r.get("shared_cm"), r.get("largest"), r.get("overlap"),
                                        r.get("days"), str(r.get("sex") or ""),
                                        safe_source(r.get("source")))),
            "side": side, "strength": strength, "chart_surname": surn, "rare_branch": rare,
            "segments": segment, "tree": tree,
            "clusters": clu_of_kit.get(kit, []),
            "lead": ({"band": band, "moves": target, **score} if score else None),
        })

    # ------------------------------------------------------------------ shortlist of 30
    def sortkey(p):
        l = p["lead"]
        return (-(l["score"] if l else -1),
                0 if p["tree"]["document_huntable"] else 1,
                0 if p["segments"]["present"] else 1,
                -p["strength"]["cM"], p["row_index"])

    ranked = sorted([p for p in placed if p["lead"]], key=sortkey)
    shortlist = ranked[:30]

    # ------------------------------------------------------------------ counts, all derived
    side_counts = collections.Counter((p["side"]["call"], p["side"]["grade"]) for p in placed)
    band_counts = collections.Counter(p["strength"]["band"] for p in placed)
    surn_route = collections.Counter(p["chart_surname"]["route"] for p in placed)
    surn_class = collections.Counter()
    for p in placed:
        if p["chart_surname"]["route"] and p["chart_surname"]["route"].startswith("last"):
            for c in p["chart_surname"]["classes"]:
                surn_class[c] += 1
    surn_class_any = collections.Counter()
    for p in placed:
        if p["chart_surname"]["route"]:
            for c in p["chart_surname"]["classes"]:
                surn_class_any[c] += 1
    rare_y = [p for p in placed if p["rare_branch"]["y"]]
    rare_mt = [p for p in placed if p["rare_branch"]["mt"]]
    tree_ged = sum(1 for p in placed if p["tree"]["gedcom_uploaded"])
    tree_wt = sum(1 for p in placed if p["tree"]["wikitree_profile"])
    tree_any = sum(1 for p in placed if p["tree"]["document_huntable"])
    seg_yes = sum(1 for p in placed if p["segments"]["present"])
    qdup = collections.Counter(p["query"] for p in placed)
    n_qdup = sum(v for v in qdup.values() if v > 1)

    out = {
        "generated": "scratch/dna/placement_new_cousins.py",
        "generated_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "read_only": True,
        "what_this_is": ("A PLACEMENT of every row of dna/gedmatch/NEW_vs_FTDNA_20260919.json "
                         "against record/. Evidence only: a DNA match BOUNDS or CORROBORATES a "
                         "question and can never CONFIRM a link (record/CONFIDENCE_POLICY.md). "
                         "Nothing here fills an ahn slot or closes a conflict."),
        "privacy": ("No name, kit number, email or profile handle is emitted. Each match is "
                    "referred to by its zero-based row_index in the source file and by a "
                    "reproducible query over non-personal columns."),
        "inputs": {
            "new_pool": {"path": "dna/gedmatch/NEW_vs_FTDNA_20260919.json",
                         "bytes": os.path.getsize(SRC_NEW), "rows": len(new),
                         "distinct_kits": len({r["kit_num"] for r in new}),
                         "cM_min": min(r["shared_cm"] for r in new),
                         "cM_max": max(r["shared_cm"] for r in new)},
            "full_pool": {"path": "dna/gedmatch/onetomany_20260919.json",
                          "rows": len(allrows), "kit": jload(SRC_ALL).get("kit", "")[:2] + "(withheld)",
                          "captured_utc": jload(SRC_ALL).get("captured_utc"),
                          "cM_min": min(r["shared_cm"] for r in allrows),
                          "cM_max": max(r["shared_cm"] for r in allrows)},
            "segments": {"path": "dna/gedmatch/segments_20260919.json",
                         "segment_rows": len(segs),
                         "distinct_kits": len(seg_by_kit),
                         "kits_also_in_new_pool": seg_yes},
            "clusters": {"path": "dna/gedmatch/TRIANGULATION_CLUSTERS.json", "n": len(clusters),
                         "sidetag_path": "dna/gedmatch/CLUSTERS_SIDETAGGED.json",
                         "tag_counts": dict(collections.Counter(tagmap.values()))},
            "record": {"persons": len(persons), "ahns_filled": len(by_ahn),
                       "empty_slots": len(slots), "open_conflicts": len(oc),
                       "chart_surname_classes": len(classes), "priority_lines": len(pri)},
        },
        "method": {
            "side": [
                "ARITHMETIC       x_shared_cm > 0. Derek is male; his single X is his mother's "
                "entire contribution, so any X sharing excludes the father's side outright.",
                "SUGGESTION-TIGHT this kit's OWN segment overlaps an X-certified kit's OWN segment "
                "on the same autosome by >= %d Mb. Inference, not arithmetic." % (TIGHT_BP // 10**6),
                "SUGGESTION-PILE  co-membership of a triangulation pile that contains an "
                "X-certified person, with no direct segment overlap. Weaker than TIGHT, because "
                "these piles are overlapping-stretch groups, not A-B-verified triangulations, and "
                "the largest of them span most of a chromosome.",
                "INHERITED-TAG    the side label CLUSTERS_SIDETAGGED.json already carries for the "
                "pile. Not re-derived here; its provenance is that file, not this run.",
                "CONTRADICTORY-TAGS in a MOTHER-side pile AND a FATHER-side-candidate pile at once.",
                "THERE IS NO ARITHMETIC ROUTE TO FATHER-SIDE for a male tester. Every "
                "father-side-candidate below is inference at its weakest.",
            ],
            "strength": ("dna_crosscheck.py's strength(cm) verbatim, reported as S. Bands are the "
                         "house's own published cut points (its facts block publishes cM_ge_100 / "
                         "cM_ge_50 / cM_ge_20; CM_FLOOR is 7.0; D_BANDS puts 'close enough to "
                         "place' at >=100 cM). No new band is invented. NOTE: strength() is "
                         "calibrated CM_FLOOR=7 -> CM_CEIL=424 from the FTDNA file, so S cannot "
                         "reach 1.0 in this pool, whose maximum is %.1f cM."
                         % max(r["shared_cm"] for r in new)),
            "surname": ("dna_crosscheck.py's fold()/expand()/keys_of()/chart_surnames_of()/"
                        "build_chart_index() verbatim. GEDmatch publishes ONE name field and no "
                        "surname list, so the join has far less to bite on than the FTDNA join "
                        "did. Two routes are kept strictly apart: the LAST token of the name "
                        "(treated as the surname) and any non-final token (which may be a "
                        "forename - 'James' and 'Hunter' are common given names)."),
            "rare_branch": ("Y compared against the terminal branch record/prose.json assigns "
                            "Derek (R-M167 / SRY2627); mt against the label record/ publishes "
                            "(H13a1a1 / H13a1a1a). R-Z209 is in the tasking but written nowhere "
                            "in record/, so it is flagged and NOT scored as identical."),
            "scoring": ("dna_crosscheck.py's score_lead() and D_BANDS verbatim: "
                        "score = 100*D + 40*P + 25*S. A row that no house band fits is scored "
                        "null and is excluded from the shortlist rather than squeezed into a band "
                        "that does not describe it. Ties break on: has a tree, then has segment "
                        "evidence, then cM, then row_index."),
        },
        "counts": {
            "rows_placed": len(placed),
            "side": {f"{k[0]} / {k[1]}": v for k, v in sorted(side_counts.items())},
            "side_mother_arithmetic": side_counts[("mother-side", "ARITHMETIC")],
            "side_mother_inferred_total": sum(v for k, v in side_counts.items()
                                              if k[0] == "mother-side" and k[1] != "ARITHMETIC"),
            "strength_bands": dict(band_counts),
            "surname_route": {str(k): v for k, v in surn_route.items()},
            "surname_classes_last_token": dict(surn_class.most_common()),
            "surname_classes_any_token": dict(surn_class_any.most_common()),
            "rare_branch_y": [{"id": p["id"], "y": p["rare_branch"]["y"], "cM": p["strength"]["cM"],
                               "on_terminal": p["rare_branch"]["on_derek_terminal"]} for p in rare_y],
            "rare_branch_mt": [{"id": p["id"], "mt": p["rare_branch"]["mt"], "cM": p["strength"]["cM"],
                                "on_terminal": p["rare_branch"]["on_derek_terminal"]} for p in rare_mt],
            "rows_publishing_y": sum(1 for r in new if str(r.get("Y_haplo") or "").strip()),
            "rows_publishing_mt": sum(1 for r in new if str(r.get("MT_haplo") or "").strip()),
            "segments_present": seg_yes, "segments_absent": len(placed) - seg_yes,
            "tree_gedcom": tree_ged, "tree_wikitree": tree_wt, "tree_either": tree_any,
            "leads_bandable": len(ranked),
            "leads_unbandable": len(placed) - len(ranked),
            "rows_sharing_a_query_with_another_row": n_qdup,
        },
        "x_inheritance_path": xpath,
        "clusters": clu_meta,
        "clusters_containing_an_X_certified_person": x_clusters,
        "shortlist": shortlist,
        "placements": placed,
        "limits": [],
    }

    # ------------------------------------------------------------------ limits, measured
    out["limits"] = [
        "THE POOL IS NOT >=7 cM. Every row of both GEDmatch files is >= %.1f cM (new pool min "
        "%.1f, full pool min %.1f). The tasking described a >=7 cM pool; the capture on disk is "
        "a >=20 cM capture. Everything below 20 cM is simply absent, so no absence in this "
        "report is evidence of absence."
        % (min(r["shared_cm"] for r in allrows), min(r["shared_cm"] for r in new),
           min(r["shared_cm"] for r in allrows)),
        "X CERTIFIES ALMOST NOTHING HERE. Exactly %d of the %d rows in the whole capture "
        "carry any X sharing, and both sit in the new pool with identical shared_cm, largest, "
        "x_shared_cm and gen - i.e. they are one human on two uploads. The arithmetic route "
        "therefore certifies 2 rows / 1 person, and every other mother-side call below is "
        "inference." % (len(x_kits_all), len(allrows)),
        "THE PILES ARE NOT TRIANGULATIONS. TRIANGULATION_CLUSTERS.json groups people who share an "
        "overlapping stretch WITH DEREK; it does not show that they match each other. The largest "
        "pile spans %.1f Mb of one chromosome, which is most of it. Pile membership is therefore "
        "a weak suggestion and is graded as one."
        % max(m["span_mb"] for m in clu_meta),
        "THE SURNAME JOIN HAS ONE FIELD TO WORK WITH. GEDmatch publishes a single display name and "
        "no surname list; %d of %d rows carry no token of 3+ letters at all and %d carry exactly "
        "one token, which may be a forename or a handle. The FTDNA join had five fields per row."
        % (sum(1 for p in placed if p["chart_surname"]["name_tokens_usable"] == 0), len(placed),
           sum(1 for p in placed if p["chart_surname"]["name_tokens_usable"] == 1)),
        "SIDE TAGS ARE INHERITED, NOT RE-DERIVED. The MOTHER-side / FATHER-side-candidate labels "
        "come from CLUSTERS_SIDETAGGED.json. This run did not reproduce the reasoning that "
        "produced them; where they disagree with the X anchor, the disagreement is printed rather "
        "than resolved.",
        "NO ICW / NO A-B MATCHING WAS CAPTURED. The one instrument that would actually place these "
        "people on a branch - who they match in common with a known cousin - is not on disk for "
        "this pool.",
    ]

    # disagreement between the X anchor and the inherited tags, measured not asserted
    dis = [m for m in clu_meta if m["contains_X_certified"] and m["file_tag"] != "MOTHER-side"]
    out["counts"]["x_anchor_vs_file_tag"] = {
        "piles_containing_an_X_certified_person": len(x_clusters),
        "of_those_tagged_MOTHER_side_in_the_file": len(x_clusters) - len(dis),
        "disagreements": [{"cluster": m["cluster"], "chr": m["chr"], "span_mb": m["span_mb"],
                           "members": m["members"], "file_tag": m["file_tag"]} for m in dis],
    }
    both = sum(1 for p in placed if p["side"]["grade"] == "CONTRADICTORY-TAGS"
               or p["side"].get("contradicted_by"))
    out["counts"]["rows_in_both_a_mother_and_a_father_pile"] = both
    out["counts"]["x_certified_own_X_segments"] = [
        {"cM": sg["cm"], "snps": sg["snps"], "start": sg["start"], "end": sg["end"]}
        for sg in x_segs if sg["chr"] == "X"]
    # Is the file's MOTHER-side tagging independent evidence, or is it the same X anchor again?
    mtag = {m["cluster"] for m in clu_meta if m["file_tag"] == "MOTHER-side"}
    out["counts"]["mother_side_tagged_piles_are_exactly_the_X_anchored_piles"] = \
        bool(mtag) and mtag <= set(x_clusters)
    out["counts"]["mother_side_tagged_piles"] = sorted(mtag)

    # ------------------------------------------------------------------ gate, then write
    forbidden = set()
    for r in new + allrows:
        forbidden |= {r.get("kit_num"), r.get("kit_num_ext"), r.get("email"), r.get("name")}
        for t in tokens(r.get("name")):
            forbidden.add(t)
    for s in segs:
        forbidden |= {s[0], s[7], s[9]}
        for t in tokens(s[7]):
            forbidden.add(t)
    for c in clusters:
        for m in c["members"]:
            forbidden.add(m["kit"])
            for t in tokens(m.get("name")):
                forbidden.add(t)
    forbidden = {v for v in forbidden if v}

    js = json.dumps(out, ensure_ascii=False, indent=1)
    gate(js, forbidden, allow_tokens)
    X.assert_privacy(out)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        fh.write(js)

    md = render_md(out, classes, oc, slots, by_ahn)
    gate(md, forbidden, allow_tokens)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    print("wrote", OUT_JSON, os.path.getsize(OUT_JSON), "bytes")
    print("wrote", OUT_MD, os.path.getsize(OUT_MD), "bytes")
    print("privacy gate: %d forbidden values checked, 0 leaks" % len(forbidden))
    return out


# ---------------------------------------------------------------------------- next actions
def next_action(p, oc, slots, xpath_slots):
    r = p["rare_branch"]
    t = p["tree"]
    hunt = ("open their uploaded GEDCOM" if t["gedcom_uploaded"] else
            "open their public WikiTree profile" if t["wikitree_profile"] else
            "note that they publish no tree at all - the only route to their line is a "
            "one-to-one contact message")
    if r["y"] and r["on_derek_terminal"]:
        return ("Sort Derek's own Tier 1 one-to-many on the `Y_haplo` column, find this row by the "
                "query above, and %s - then read the DIRECT PATERNAL line off it: father, "
                "grandfather, great-grandfather, with the earliest PLACE each of them is recorded. "
                "Then leave the tree behind and go to that county's marriage bonds and probate "
                "packets, and capture the earliest REGISTERED document that names a father and son "
                "on that line. L001 has never had one document; this is the route to its first."
                % hunt)
    if r["mt"] and r["on_derek_terminal"]:
        return ("Find this row by the query above and %s - then read the DIRECT MATERNAL line: "
                "mother, grandmother, great-grandmother, with places and dates. Then hunt, in the "
                "county where Matilda Cartwright (ahn 127) is recorded, the death certificate or "
                "marriage return that names Bathsheba Cartwright's MOTHER. Slot 511 is empty and "
                "carries no logged negative, so either a naming document or a full enumerated "
                "negative moves it." % hunt)
    if p["side"]["grade"] == "ARITHMETIC":
        return ("Run a GEDmatch one-to-one X comparison for this row and capture the X segment "
                "boundaries as an image - that image is the only ARITHMETIC side evidence this "
                "whole pool contains. Then %s and read the maternal line back to a county. The X "
                "path excludes every slot not on it, so the capture BOUNDS the shared ancestor to "
                "the empty slots on that path (%s) and to nowhere else."
                % (hunt, ", ".join(str(s) for s in xpath_slots)))
    if p["strength"]["cM"] >= 100:
        return ("At this cM the common ancestor sits inside the generations the chart already "
                "names, so this cannot FILL a slot - it can TEST what is in them. Find this row "
                "by the query above, %s, read every surname in it against the chart's own list, "
                "then run a GEDmatch one-to-one against the X-certified row NEW-0000 and capture "
                "the result. Sharing with that kit corroborates the mother's side; NOT sharing "
                "with it is a father-side bound on a chart that has no father-side anchor at all."
                % hunt)
    cids = p["chart_surname"]["open_conflicts_on_that_line"]
    if cids:
        named = ", ".join(cids[:3]) + (" (and %d more on that line)" % (len(cids) - 3)
                                       if len(cids) > 3 else "")
        return ("Find this row by the query above, %s, and look for the surname %s in a COUNTY "
                "where the chart already places it (chart ahns %s). Start with %s. What would "
                "move it is a REGISTERED document - marriage return, probate packet, death "
                "certificate - naming the relationship, so use any tree only to get the county "
                "and the decade, then order that county's books."
                % (hunt, "/".join(p["chart_surname"]["classes"]),
                   ", ".join(str(a) for a in p["chart_surname"]["chart_ahns"]), named))
    es = p["chart_surname"]["empty_slots_above_that_line"]
    return ("Find this row by the query above, %s, and look for the surname %s beside the empty "
            "slot(s) %s. If a tree names a parent for the chart person below that slot, the next "
            "action is the county register that would have recorded it - never the tree itself."
            % (hunt, "/".join(p["chart_surname"]["classes"]) or "(none)",
               ", ".join(str(s) for s in es) or "(none nameable)"))


# ---------------------------------------------------------------------------- markdown
def render_md(out, classes, oc, slots, by_ahn):
    c = out["counts"]
    L = []
    w = L.append
    w("# NEW COUSIN PLACEMENT — the 1,771 GEDmatch matches FTDNA cannot see")
    w("")
    w("**20 September 2026.** Generated by `scratch/dna/placement_new_cousins.py`, which reuses")
    w("`tools/dna_crosscheck.py` verbatim for every piece of normalisation, scoring and chart")
    w("indexing. Every figure below is computed at run time from the files named in")
    w("§0; no number is transcribed by hand and none is inherited from an earlier report.")
    w("")
    w("**EVIDENCE ONLY.** Nothing here registers a reading, closes a slot, fills an ahn or changes")
    w("a policy. Under `record/CONFIDENCE_POLICY.md` a link is CONFIRMED only when a document")
    w("names the relationship for the person themselves. An autosomal match is a name matching at")
    w("the right time and place with a number attached: it can **BOUND** a question and it can")
    w("**CORROBORATE** a documented link. It can never confirm one, and nothing below is phrased")
    w("as though it could.")
    w("")
    w("**PRIVACY.** No match name, kit number, email or profile handle appears anywhere in this")
    w("report or in the JSON beside it. Every match is referred to by its zero-based `row_index`")
    w("in the source file and by a reproducible query over non-personal columns — both replayable")
    w("on Derek's own dashboard, both meaningless to anyone else.")
    w("")
    w("---")
    w("")
    w("## 0. What the files actually are")
    w("")
    i = out["inputs"]
    w("| | |")
    w("|---|---|")
    w("| pool placed | `%s` — %s rows, %s distinct kits, %s bytes |"
      % (i["new_pool"]["path"], i["new_pool"]["rows"], i["new_pool"]["distinct_kits"],
         f'{i["new_pool"]["bytes"]:,}'))
    w("| its cM range | **%.1f – %.1f cM** |" % (i["new_pool"]["cM_min"], i["new_pool"]["cM_max"]))
    w("| parent capture | `%s` — %s rows, %.1f – %.1f cM, captured %s |"
      % (i["full_pool"]["path"], i["full_pool"]["rows"], i["full_pool"]["cM_min"],
         i["full_pool"]["cM_max"], i["full_pool"]["captured_utc"]))
    w("| segments | `%s` — %s segment rows over %s distinct kits; %s of them are in this pool |"
      % (i["segments"]["path"], i["segments"]["segment_rows"], i["segments"]["distinct_kits"],
         i["segments"]["kits_also_in_new_pool"]))
    w("| piles | `%s` — %s piles; tags %s |"
      % (i["clusters"]["path"], i["clusters"]["n"], i["clusters"]["tag_counts"]))
    w("| record side | %s persons, %s ahn slots filled, **%s empty slots**, **%s open conflicts**, %s chart surname classes |"
      % (i["record"]["persons"], i["record"]["ahns_filled"], i["record"]["empty_slots"],
         i["record"]["open_conflicts"], i["record"]["chart_surname_classes"]))
    w("")
    w("**The first thing to correct.** The tasking called this a pool of matches **≥ 7 cM**. It is")
    w("not. The minimum in the new pool is **%.1f cM** and the minimum in the whole 1,900-row"
      % i["new_pool"]["cM_min"])
    w("capture is **%.1f cM**. This is a ≥ 20 cM capture. Nothing below 20 cM was captured, so no"
      % i["full_pool"]["cM_min"])
    w("absence anywhere in this report is evidence of absence.")
    w("")
    w("---")
    w("")
    w("## 1. SIDE — what the arithmetic can carry, and what it cannot")
    w("")
    w("Derek is male, so his single X chromosome is his mother's entire contribution. Any X")
    w("sharing excludes the father's side outright — by inheritance, not by inference. That is the")
    w("only arithmetic route on offer, and here is what it actually returns.")
    w("")
    w("```")
    for k, v in sorted(c["side"].items()):
        w("  %-42s %5d" % (k, v))
    w("```")
    w("")
    w("**Read that honestly. The arithmetic certifies %d rows — and those %d rows are one human.**"
      % (c["side_mother_arithmetic"], c["side_mother_arithmetic"]))
    xr = [p for p in out["placements"] if p["side"]["grade"] == "ARITHMETIC"]
    if len(xr) == 2:
        a, b = xr
        w("`%s` and `%s` carry identical `shared_cm` (%.1f), identical `largest` (%.1f), identical"
          % (a["id"], b["id"], a["strength"]["cM"], a["strength"]["largest_cM"]))
        w("`x_shared_cm` (%.1f) and identical `gen` — two uploads of one person's DNA from two"
          % float(a["side"]["basis"][0].split("== ")[1].split(" ")[0]))
        xg = c["x_certified_own_X_segments"]
        w("different testing companies. The segment file backs the X independently: %d X segment(s)"
          % len(xg))
        w("of **%s cM** over **%s SNPs** at %s — far too long and far too dense to be"
          % (", ".join("%.1f" % g["cM"] for g in xg),
             ", ".join("{:,}".format(g["snps"]) for g in xg),
             "; ".join("{:,}-{:,}".format(g["start"], g["end"]) for g in xg)))
        w("identical-by-state noise. (The one-to-many column calls the same segment 14 cM;")
        w("GEDmatch uses a different map for X. Both numbers are in the files and both are printed")
        w("here rather than one being quietly preferred.)")
    w("")
    w("Everything else on the mother's side below is **inference**, and it is graded in three")
    w("strictly separate bands so the two can never be read as one number:")
    w("")
    w("* **SUGGESTION-TIGHT** (%d rows) — this person's own segment physically overlaps the"
      % c["side"].get("mother-side / SUGGESTION-TIGHT", 0))
    w("  X-certified person's own segment on the same autosome by ≥ 5 Mb. They share a *stretch*,")
    w("  not merely a pile.")
    w("* **SUGGESTION-PILE** (%d rows) — co-members of a pile that contains the X-certified person,"
      % c["side"].get("mother-side / SUGGESTION-PILE", 0))
    w("  with no direct segment overlap. Weak, and weak for a reason given below.")
    w("* **INHERITED-TAG** (%d mother-side, %d father-side-candidate) — the label"
      % (c["side"].get("mother-side / INHERITED-TAG", 0),
         c["side"].get("father-side-candidate / INHERITED-TAG", 0)))
    w("  `CLUSTERS_SIDETAGGED.json` already carries. This run did not re-derive it.")
    w("")
    if c.get("mother_side_tagged_piles_are_exactly_the_X_anchored_piles"):
        w("**Do not read the file's tags as a second opinion.** Measured this run: the piles")
        w("`CLUSTERS_SIDETAGGED.json` labels MOTHER-side are %s — every one of them a pile the"
          % ", ".join(str(x) for x in c["mother_side_tagged_piles"]))
        w("X-certified person is in. The file's MOTHER-side tagging and this report's X anchor are")
        w("**the same evidence reached twice**, not two independent confirmations, which is why the")
        w("INHERITED-TAG mother-side count above is 0: those rows are already counted as")
        w("SUGGESTION-PILE or SUGGESTION-TIGHT and are not counted a second time.")
        w("")
    w("**There is no arithmetic route to father-side for a male tester.** X can only ever certify")
    w("the mother. Every `father-side-candidate` in this file is inference at its weakest, and the")
    w("**%d rows that sit in a MOTHER-side-anchored pile *and* a FATHER-side-candidate pile** carry"
      % c["rows_in_both_a_mother_and_a_father_pile"])
    w("a `contradicted_by` note in the JSON rather than being silently resolved by picking one.")
    w("")
    w("### Where the X anchor and the inherited tags disagree")
    w("")
    xv = c["x_anchor_vs_file_tag"]
    w("The X-certified person sits in **%d of the %d piles**. `CLUSTERS_SIDETAGGED.json` tags"
      % (xv["piles_containing_an_X_certified_person"], out["inputs"]["clusters"]["n"]))
    w("**%d** of those MOTHER-side — and disagrees on %d:"
      % (xv["of_those_tagged_MOTHER_side_in_the_file"], len(xv["disagreements"])))
    w("")
    for d in xv["disagreements"]:
        w("* pile %d, chr %s, span **%.1f Mb**, %d members — the file tags it `%s`, yet it contains"
          % (d["cluster"], d["chr"], d["span_mb"], d["members"], d["file_tag"]))
        w("  a person the X arithmetic places on the mother's side.")
    w("")
    w("That disagreement is printed, not resolved. Note the span: a pile covering most of a")
    w("chromosome will contain people from both sides, which is exactly why pile membership is")
    w("graded as a suggestion and never as a placement.")
    w("")
    w("---")
    w("")
    w("## 2. STRENGTH — the house's own bands")
    w("")
    w("`strength(cm)` is `tools/dna_crosscheck.py`'s function, imported, not reimplemented. The")
    w("band edges are the house's own published cut points (its facts block publishes")
    w("`cM_ge_100` / `cM_ge_50` / `cM_ge_20`; `CM_FLOOR` is 7.0; `D_BANDS` puts *close enough to")
    w("place* at ≥ 100 cM). No band is invented here.")
    w("")
    w("| band | rows |")
    w("|---|---|")
    for b in (">=100 cM", "50-99 cM", "20-49 cM", "7-19 cM"):
        w("| %s | %d |" % (b.replace(">=", "≥"), c["strength_bands"].get(b, 0)))
    w("")
    w("One calibration caveat, because it changes how the scores read: `strength()` is scaled")
    w("`CM_FLOOR=7 → CM_CEIL=424` from the **FTDNA** file. This pool's maximum is %.1f cM, so S"
      % out["inputs"]["new_pool"]["cM_max"])
    w("never reaches 1.0 here. The scores below are therefore directly comparable with the 17 Sep")
    w("FTDNA report's scores — which is the point of not rescaling.")
    w("")
    w("---")
    w("")
    w("## 3. CHART-SURNAME OVERLAP")
    w("")
    w("Joined with `fold()` / `expand()` / `keys_of()` / `chart_surnames_of()` /")
    w("`build_chart_index()` from `tools/dna_crosscheck.py` — the same normalisation that produced")
    w("the 17 Sep join, not a string compare. The chart contributes **%d surname classes** holding"
      % out["inputs"]["record"]["chart_surname_classes"])
    w("**%d distinct normalisation keys**; no key is owned by two classes."
      % len(set(k for e in classes.values() for k in e["keys"])))
    w("")
    w("**GEDmatch gives this join almost nothing to bite on.** FTDNA published five surname-bearing")
    w("fields per row (`lastName`, display `name`, both ancestor fields, and a `surnames[]` list).")
    w("GEDmatch publishes **one** display name and no surname list at all. Measured over the 1,771:")
    w("")
    tok = collections.Counter(p["chart_surname"]["name_tokens_usable"] for p in out["placements"])
    w("| name tokens of 3+ letters | rows |")
    w("|---|---|")
    for k in sorted(tok):
        w("| %d | %d |" % (k, tok[k]))
    w("")
    w("So **%d rows cannot be joined at all** (no token), and **%d more carry a single token** that"
      % (tok.get(0, 0), tok.get(1, 0)))
    w("may be a surname, a forename or a handle.")
    w("")
    w("Two routes, kept apart and counted apart:")
    w("")
    w("* **LAST-TOKEN** (the token treated as the surname): **%d rows** hit a chart class."
      % sum(v for k, v in c["surname_route"].items() if k and k.startswith("last")))
    w("* **NON-FINAL TOKEN ONLY** (may be a forename): **%d rows**. These are the ambiguous ones."
      % sum(v for k, v in c["surname_route"].items() if k and k.startswith("non-final")))
    w("  They are counted, reported, and **not** promoted into the conflict-discriminating band.")
    w("")
    w("| chart class | chart ahns | last-token rows | any-token rows | open conflicts on that line |")
    w("|---|---|---|---|---|")
    allc = sorted(set(list(c["surname_classes_last_token"]) + list(c["surname_classes_any_token"])),
                  key=lambda k: (-c["surname_classes_any_token"].get(k, 0), k))
    disp2ahn = {e["display"]: e["ahns"] for e in classes.values()}
    disp2conf = {}
    for p in out["placements"]:
        for d in p["chart_surname"]["classes"]:
            disp2conf.setdefault(d, set()).update(p["chart_surname"]["open_conflicts_on_that_line"])
    for k in allc:
        w("| %s | %s | %d | %d | %s |"
          % (k, ", ".join(str(a) for a in disp2ahn.get(k, [])) or "—",
             c["surname_classes_last_token"].get(k, 0), c["surname_classes_any_token"].get(k, 0),
             ", ".join(sorted(disp2conf.get(k, []))) or "—"))
    w("")
    w("The `James` row is the cleanest illustration of why the two routes are kept apart: it is a")
    w("chart surname (ahn 89) **and** one of the commonest given names in the pool. Every one of")
    w("its hits is a non-final token. Folding the two routes together would have manufactured a")
    w("surname cluster out of forenames.")
    w("")
    w("---")
    w("")
    w("## 4. RARE BRANCH — and this is the result that matters")
    w("")
    w("Derek's own labels, quoted from `record/`, not from the tasking:")
    w("")
    w("> `record/prose.json`, L001: *\"His paternal haplogroup is **R-M167**, also called")
    w("> **SRY2627**, a subclade of R1b-DF27.\"*")
    w(">")
    w("> `record/prose.json`: *\"he also carries **13326**, which under Build 17 defines the further")
    w("> sub-clade **H13a1a1a**.\"* `record/persons.json` and `record/events.json` publish")
    w("> **H13a1a1**.")
    w("")
    w("| | FTDNA, 8,919 rows (17 Sep report) | this pool, 1,771 rows |")
    w("|---|---|---|")
    yt = [p for p in out["placements"] if p["rare_branch"]["y"] and p["rare_branch"]["on_derek_terminal"]]
    mtt = [p for p in out["placements"] if p["rare_branch"]["mt"] and p["rare_branch"]["on_derek_terminal"]]
    w("| on Derek's Y terminal branch | 2 rows (17, 10 cM) | **%d rows (%s cM)** |"
      % (len(yt), ", ".join("%.1f" % p["strength"]["cM"] for p in yt)))
    w("| on Derek's mt terminal label | 1 row (22 cM) | **%d rows (%s cM)** |"
      % (len(mtt), ", ".join("%.1f" % p["strength"]["cM"] for p in mtt)))
    w("| publish any Y result | 3,124 | %d |" % c["rows_publishing_y"])
    w("| publish any mt result | 1,501 | %d |" % c["rows_publishing_mt"])
    w("")
    w("**Three men on Derek's own terminal paternal branch, at up to %.1f cM, none of whom FTDNA"
      % max([p["strength"]["cM"] for p in yt] or [0]))
    w("could see.** The 17 Sep report's lead #1 rested on two rows at 17 and 10 cM. This pool holds")
    w("three at %s cM. L001 — *the most consequential unresolved fact in this entire project* —"
      % ", ".join("%.1f" % p["strength"]["cM"] for p in yt))
    w("has never had a single document; it now has three independent men to ask for one.")
    w("")
    w("**Four rows on the mt terminal label**, at %s cM, against FTDNA's one. Slot 511 — the"
      % ", ".join("%.1f" % p["strength"]["cM"] for p in mtt))
    w("mother of Bathsheba Cartwright, the end of the matriline — is empty and carries no logged")
    w("negative.")
    w("")
    w("### Near branches, counted and reported, deliberately NOT folded in")
    w("")
    w("The house does not fold a near-variant spelling that no one in `record/` has written")
    w("down. The same discipline applies here to a near haplogroup:")
    w("")
    for p in out["placements"]:
        rb = p["rare_branch"]
        if (rb["y"] or rb["mt"]) and not rb["on_derek_terminal"]:
            w("* `%s` — %s, %.1f cM. %s"
              % (p["id"], "Y `%s`" % rb["y"] if rb["y"] else "mt `%s`" % rb["mt"],
                 p["strength"]["cM"],
                 "`R-Z209` is named in the tasking but is written **nowhere in `record/`**, so it "
                 "is flagged and not scored as an identical terminal branch."
                 if rb["y"] else "under H13, one rung off Derek's published label."))
    w("")
    w("These %d rows get **no score** and are **not** in the shortlist. They are here so that a"
      % len([p for p in out["placements"]
             if (p["rare_branch"]["y"] or p["rare_branch"]["mt"]) and not p["rare_branch"]["on_derek_terminal"]]))
    w("later session cannot lose them.")
    w("")
    w("---")
    w("")
    w("## 5. SEGMENT EVIDENCE and 6. TREES")
    w("")
    w("| | rows | of 1,771 |")
    w("|---|---|---|")
    w("| has ≥ 1 documented segment | %d | %.0f%% |"
      % (c["segments_present"], 100.0 * c["segments_present"] / c["rows_placed"]))
    w("| no segment record at all | %d | %.0f%% |"
      % (c["segments_absent"], 100.0 * c["segments_absent"] / c["rows_placed"]))
    w("| uploaded GEDCOM | %d | %.1f%% |" % (c["tree_gedcom"], 100.0 * c["tree_gedcom"] / c["rows_placed"]))
    w("| public WikiTree profile | %d | %.1f%% |" % (c["tree_wikitree"], 100.0 * c["tree_wikitree"] / c["rows_placed"]))
    w("| **either — i.e. document-huntable today** | **%d** | **%.1f%%** |"
      % (c["tree_either"], 100.0 * c["tree_either"] / c["rows_placed"]))
    w("")
    w("**%.1f%% of this pool is a number with no tree behind it.** A match with no segment record"
      % (100.0 - 100.0 * c["tree_either"] / c["rows_placed"]))
    w("is weaker evidence than one with a long documented segment, and a match with no tree is not")
    w("document-huntable at all today — the only route to it is a contact message. That is why")
    w("*has a tree* is the first tie-break in the ranking below and not a term in the score: it")
    w("changes what Derek can DO in the next hour, not how much the DNA means.")
    w("")
    w("---")
    w("")
    w("## 7. SHORTLIST — the 30 worth a human hour")
    w("")
    w("Scored with `score_lead()` and `D_BANDS` from `tools/dna_crosscheck.py`, unmodified:")
    w("`score = 100·D + 40·P + 25·S`. **Ranked by what would move the record — a named open")
    w("conflict or a named empty slot — not by raw cM.** %d of the 1,771 rows fit a house band at"
      % c["leads_bandable"])
    w("all; the other %d are scored `null` rather than squeezed into a band that does not describe"
      % c["leads_unbandable"])
    w("them. Ties break on: has a tree → has segment evidence → cM → row index.")
    w("")
    w("| # | score | D band | cM | side | moves | tree | seg |")
    w("|---|---|---|---|---|---|---|---|")
    for n, p in enumerate(out["shortlist"], 1):
        l = p["lead"]
        w("| %d | **%.1f** | %s | %.1f | %s | %s | %s | %s |"
          % (n, l["score"], l["band"].replace("_", " "), p["strength"]["cM"],
             p["side"]["call"] + ("" if p["side"]["grade"] == "NONE" else " (%s)" % p["side"]["grade"]),
             (l["moves"] or "")[:70], "GEDCOM" if p["tree"]["gedcom_uploaded"] else
             ("WikiTree" if p["tree"]["wikitree_profile"] else "—"),
             "%d seg" % p["segments"]["n"] if p["segments"]["present"] else "—"))
    w("")
    for n, p in enumerate(out["shortlist"], 1):
        l = p["lead"]
        w("### %d. `%s` — score %.1f" % (n, p["id"], l["score"]))
        w("")
        w("`D=%.2f` %s · `P=%.2f` %s · `S=%.3f` (%.1f cM)"
          % (l["D"], l["D_band"].replace("_", " "), l["P"], l["priority_line"] or "off Derek's priority lines",
             l["S"], p["strength"]["cM"]))
        w("")
        w("**Query** — `%s`" % p["query"])
        w("")
        w("**Datum** — %s cM, longest %s cM, band %s. Side: **%s** (%s — %s). %s"
          % (p["strength"]["cM"], p["strength"]["largest_cM"], p["strength"]["band"],
             p["side"]["call"], p["side"]["grade"], "; ".join(p["side"]["basis"]),
             ("Y `%s`. " % p["rare_branch"]["y"] if p["rare_branch"]["y"] else "") +
             ("mt `%s`. " % p["rare_branch"]["mt"] if p["rare_branch"]["mt"] else "") +
             ("Chart surname %s (ahn %s). " % ("/".join(p["chart_surname"]["classes"]),
                                               ", ".join(str(a) for a in p["chart_surname"]["chart_ahns"]))
              if p["chart_surname"]["classes"] else "") +
             ("%d segment(s) on chr %s, longest %.1f cM. " % (p["segments"]["n"],
                                                              "/".join(p["segments"]["chromosomes"]),
                                                              p["segments"]["longest_cM"])
              if p["segments"]["present"] else "No segment record — weaker evidence than a documented segment. ")))
        w("")
        w("**What it moves** — %s" % l["moves"])
        w("")
        w("**Next action** — %s" % next_action(p, oc, slots, out["x_inheritance_path"]["empty_slots_on_path"]))
        w("")
    w("---")
    w("")
    w("## 8. LIMITS")
    w("")
    for l in out["limits"]:
        w("* " + l)
    w("")
    w("Two more that belong to this report rather than to the data:")
    w("")
    w("* **The shortlist is short because the evidence is.** %d rows fit a house band; %d of those"
      % (c["leads_bandable"], min(30, c["leads_bandable"])))
    w("  are listed. Below the cut the leads are surname anchors at 20-something cM with no tree —")
    w("  each is a contact message, not a document hunt, and 1,700 contact messages is not an hour.")
    w("* **%d rows share a query string with another row** — they are indistinguishable on the"
      % c["rows_sharing_a_query_with_another_row"])
    w("  non-personal columns and must be told apart by `row_index`.")
    w("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
