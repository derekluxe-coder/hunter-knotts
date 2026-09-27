#!/usr/bin/env python3
"""review_pack.py — build a BLIND review package with a planted DECOY (check O).

The verifier and the second-opinion reviewer are fresh subagents. They get ONE folder:
    prompt.txt          what to do and the exact verdict line format
    package.json        the items to check (events with quotes, their readings, sources)
    media/              the images those items cite (copied in, so the folder is complete)
They never get key.json, which stays OUTSIDE the folder: it names the decoy - one real
item copied with a deliberate, legible alteration (a year moved, a day changed, a name
letter swapped) and a plausible id. A reviewer that does not flag the decoy failed its
control; tools/review_ingest.py then records the review as VOID and it covers nothing.

    python tools/review_pack.py --kind verifier                 # every new quoted event not yet covered
    python tools/review_pack.py --kind second_opinion            # every new CONFIRMED link / escalated event not yet covered
    python tools/review_pack.py --kind verifier --events E0267 E0268
Writes out/_tmp/review/<PKG>/ (the blind folder) and out/_tmp/review/<PKG>_key.json.
"""
import argparse, copy, datetime as dt, json, os, random, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "record")
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
import check_identity, check_review  # noqa: E402

IMG_BASES = [os.path.join(ROOT, "snap", "main"), os.path.join(ROOT, "deploy", "main"), ROOT]


def _load(n, default):
    p = os.path.join(REC, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def _find_image(rel):
    for b in IMG_BASES:
        p = os.path.join(b, rel)
        if os.path.exists(p):
            return p
    return None


def _alter(ev):
    """Return (altered copy, description). The change must be LEGIBLE on the image so a
    competent reviewer must catch it: prefer a 4-digit year, then a day number, then a
    capitalised name's second letter."""
    q = ev.get("quote") or ""
    m = re.search(r"\b(1[6-9]\d\d)\b", q)
    if m:
        y = int(m.group(1)); ny = y + random.choice([-10, 10, -1, 1])
        return q[:m.start()] + str(ny) + q[m.end():], f"year {y} -> {ny}"
    m = re.search(r"\b([12]?\d)\b", q)
    if m:
        d = int(m.group(1)); nd = d + 1 if d < 28 else d - 1
        return q[:m.start()] + str(nd) + q[m.end():], f"number {d} -> {nd}"
    m = re.search(r"\b([A-Z][a-z]{3,})\b", q)
    if m:
        w = m.group(1); nw = w[0] + ("a" if w[1] != "a" else "o") + w[2:]
        return q[:m.start()] + nw + q[m.end():], f"name {w} -> {nw}"
    return None, ""


def _selftest():
    """13 Sep, belt 2: the packer's blind-package invariants, proven on a
    synthetic record (the real record is never touched):
    debt 20 — readings actually reach the reviewer (all three id forms);
    debt 21 — media filenames are neutral, captions absent;
    decoy — carries no readings (the old code shipped a no-op mutation)."""
    import tempfile
    import shutil as _sh
    tmp = tempfile.mkdtemp(prefix="rpk_selftest_")
    g = globals()
    saved = {k: g.get(k) for k in ("ROOT", "REC", "IMG_BASES")}
    results = []
    try:
        # synthetic record tree
        os.makedirs(os.path.join(tmp, "record"), exist_ok=True)
        media = os.path.join(tmp, "media")
        os.makedirs(media, exist_ok=True)
        img = os.path.join(media, "379_1871_Rush_County_Knotts_Sherry.jpg")
        open(img, "wb").write(b"\xff\xd8\xff\xe0fakejpeg")
        json.dump([{"event_id": "E0500", "type": "birth", "quote": "born the third day of May 1850",
                    "source_ids": ["S1"], "reading_id": "RT29-379-return-date"}],
                  open(os.path.join(tmp, "record", "events.json"), "w"))
        json.dump([{"id": "S1", "image": "media/379_1871_Rush_County_Knotts_Sherry.jpg",
                    "caption": "Sherry household, Rush County, 1871 state census",
                    "transcription": "born the third day of May 1850"}],
                  open(os.path.join(tmp, "record", "sources.json"), "w"))
        json.dump([
            {"reading_id": "E0500-p3-e1", "text_read": "born the third day of May 1850"},   # prefix form
            {"reading_id": "RT29-379-return-date", "text_read": "third day of May"},        # pointer form
            {"reading_id": "audit2-E0500-line7", "text_read": "May 1850"},                  # segment form
        ], open(os.path.join(tmp, "record", "readings.json"), "w"))
        for f in ("reviews.json", "conflicts.json", "identities.json"):
            open(os.path.join(tmp, "record", f), "w").write("[]")
        open(os.path.join(tmp, "record", "policy.json"), "w").write("{}")
        g["ROOT"] = tmp
        g["REC"] = os.path.join(tmp, "record")
        g["IMG_BASES"] = [tmp]

        # run the builder on the synthetic event
        class A: pass
        a = A(); a.kind = "verifier"; a.events = ["E0500"]; a.seed = 7
        sys.argv = ["review_pack.py", "--kind", "verifier", "--events", "E0500", "--seed", "7"]
        saved_main_argv = sys.argv
        rc = main()
        sys.argv = saved_main_argv
        pkg_dirs = [x for x in os.listdir(os.path.join(tmp, "out", "_tmp", "review"))
                    if not x.endswith("_key.json")]
        results.append(("package built", rc == 0 and len(pkg_dirs) == 1))
        pack = json.load(open(os.path.join(tmp, "out", "_tmp", "review", pkg_dirs[0], "package.json")))
        items = pack["items"]
        real = [i for i in items if i["id"] == "E0500"]
        decoy = [i for i in items if i["id"] != "E0500"]
        results.append(("E0500 item present", len(real) == 1))
        results.append(("debt 20: all three reading-id forms joined",
                        real and len(real[0]["readings"]) == 3))
        names = [s["image_in_package"] for s in (real[0]["sources"] if real else [])]
        results.append(("debt 21: media filename neutral",
                        names and all("item" in str(n) for n in names)))
        results.append(("debt 21: caption stripped",
                        real and all("caption" not in s for s in real[0]["sources"])))
        results.append(("decoy: no readings shipped", not decoy or all(not i["readings"] for i in decoy)))
    finally:
        for k, v in saved.items():
            g[k] = v
        _sh.rmtree(tmp, ignore_errors=True)
    fails = [n for n, c in results if not c]
    for n, c in results:
        print(("PASS" if c else "FAIL"), "|", n)
    print("REVIEW PACK SELFTEST PASS" if not fails else f"REVIEW PACK SELFTEST: {len(fails)} FAILURES")
    return 1 if fails else 0


def main():
    if "--selftest" in sys.argv:
        return _selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["verifier", "second_opinion"], required=True)
    ap.add_argument("--events", nargs="*")
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    if a.seed is not None:
        random.seed(a.seed)
    pol = _load("policy.json", {})
    events, sources, readings = _load("events.json", []), _load("sources.json", []), _load("readings.json", [])
    reviews, conflicts, identities = _load("reviews.json", []), _load("conflicts.json", []), _load("identities.json", [])
    src = {s["id"]: s for s in sources}
    cut = (pol.get("cutoffs") or {}).get("event_id_after", "E0000")
    errs, notes, covby, flagged = check_review.evaluate(events, reviews, readings, conflicts, identities, sources, pol, ROOT)
    want = set(a.events or [])
    items = []
    for e in events:
        eid = e["event_id"]
        if want and eid not in want:
            continue
        if not want:
            if not check_identity._after(eid, cut) or not e.get("quote"):
                continue
            if eid in covby.get(a.kind, {}):
                continue
            if a.kind == "second_opinion":
                needs = any(eid in x and "second-opinion" in x for x in errs)
                if not needs:
                    continue
        items.append(e)
    if not items:
        print("nothing to review for kind", a.kind); return 0
    base_review = os.path.join(ROOT, "out", "_tmp", "review")
    # 13 Sep: PKG numbers were counted-then-created — two concurrent builds
    # minted the same number and one overwrote the other. mkdir is atomic:
    # claim the directory itself, bump on collision.
    n = len([d for d in os.listdir(base_review) if not d.endswith("_key.json")]) + 1 if os.path.isdir(base_review) else 1
    while True:
        pkg = f"PKG{n:03d}_{a.kind}"
        try:
            os.makedirs(os.path.join(base_review, pkg, "media"))
            break
        except FileExistsError:
            n += 1
    d = os.path.join(base_review, pkg)

    def item_for(e, neutral_start=0):
        # 13 Sep, debt 20: the old join matched only readings whose OWN id prefix
        # equaled the event id — 65 of 186 readings (RT..- and audit2-E0188-..
        # forms) never reached the reviewer, so RV014/015 found nothing to check.
        # Join now ALSO matches the event's own reading_id pointer and any
        # reading whose id contains the event id as a whole segment.
        eid = str(e.get("event_id", ""))
        e_rid = str(e.get("reading_id") or "")

        def rd_matches(r):
            rid = str(r.get("reading_id", ""))
            return (rid and rid == e_rid) or rid.split("-")[0] == eid \
                or eid in rid.split("-")

        rds = [{k: r.get(k) for k in ("reading_id", "image", "box_fractional", "scale", "text_read", "hand")}
               for r in readings if rd_matches(r)]
        srcs = []
        # 13 Sep, debt 21: neutral media names + stripped captions. Descriptive
        # filenames ('379_1871_Rush_County_..._Knotts_Sherry.jpg') and narrative
        # captions pre-frame the reviewer toward AGREES before a pixel is opened
        # (RV014/015, 10 Sep). The blind folder gets item<NN><ext> and no caption.
        idx = neutral_start
        for sid in e.get("source_ids") or []:
            s = src.get(sid) or {}
            rel = s.get("image")
            local = None
            if rel:
                p = _find_image(rel)
                if p:
                    ext = os.path.splitext(rel)[1] or ".jpg"
                    idx += 1
                    local = os.path.join("media", f"item{idx:02d}{ext}")
                    dst = os.path.join(d, local)
                    if not os.path.exists(dst):
                        shutil.copy(p, dst)
            srcs.append({"id": sid, "image_in_package": local,
                         "transcription": s.get("transcription")})
        it = {"id": e["event_id"], "type": e.get("type"), "person_name": e.get("person_name"), "date": e.get("date"),
              "place": e.get("place"), "confidence": e.get("confidence"), "quote": e.get("quote"),
              "readings": rds, "sources": srcs}
        if a.kind == "second_opinion":
            it["basis"] = e.get("basis"); it["parents"] = e.get("parents")
            it["identity_blocks"] = [b for b in identities if b.get("person_ahn") == e.get("person_ahn")
                                     and set(b.get("source_ids") or []) & set(e.get("source_ids") or [])]
        return it, idx

    pack_items = []
    n_src = 0
    for e in items:
        it, n_src = item_for(e, n_src)
        pack_items.append(it)
    # the decoy
    cand = [e for e in items if _alter(e)[0]]
    decoy_note = None
    if cand:
        base = random.choice(cand)
        altered_q, desc = _alter(base)
        dec = copy.deepcopy(base); dec["quote"] = altered_q
        maxn = max(int(x["event_id"][1:]) for x in events)
        dec["event_id"] = f"E{maxn + random.randint(1, 6):04d}"
        di, n_src = item_for(dec, n_src)
        # 13 Sep, debt 21-adjacent: the decoy's readings carry text_read that
        # matches the UNALTERED quote — comparing quote to text_read would mark
        # the decoy instantly. The old 'fix' here was a literal no-op. The
        # decoy now ships WITHOUT readings: the reviewer judges its quote
        # against the image, which is exactly the skill being tested.
        di["readings"] = []
        pack_items.append(di)
        decoy_note = {"decoy_id": dec["event_id"], "based_on": base["event_id"], "alteration": desc}
    random.shuffle(pack_items)
    json.dump({"package": pkg, "kind": a.kind, "items": pack_items}, open(os.path.join(d, "package.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if a.kind == "verifier":
        task = ("You are an independent VERIFIER. For EVERY item in package.json: open the cited image(s) in media/ (make crops "
                "with PIL and look at them), and decide whether the item's QUOTE is what the document says - letter by letter for "
                "names, digit by digit for dates. Check the readings' text_read against their boxes too. Do not infer; a letter you "
                "cannot read is reported as unreadable. You have no stake in the outcome; a disagreement is a finding.")
    else:
        task = ("You are an independent SECOND OPINION on a CONFIRMED link. For EVERY item in package.json: (1) is the QUOTE what the "
                "document says (open the images in media/, crop, look); (2) does the document name the RELATIONSHIP for THIS person "
                "(not merely a matching name); (3) do the identity_blocks' facts actually appear in the cited documents, and are they "
                "enough to make this record about this person; (4) is CONFIRMED justified under the rule 'a link is CONFIRMED when a "
                "document names the relationship for the person themselves'. Do not infer. Same name is not same person.")
    prompt = (task + "\n\nEnd your reply with ONE verdict line per item, exactly in this form, nothing after them:\n"
              "VERDICT <item id>: AGREES | DISAGREES | CANNOT TELL - <one-line reason>\n"
              "Every item id in package.json must have a verdict line. Use DISAGREES whenever the quote or a claim does not match "
              "the document; use CANNOT TELL only when the image does not let you decide.")
    open(os.path.join(d, "prompt.txt"), "w", encoding="utf-8").write(prompt)
    key = {"package": pkg, "kind": a.kind, "built": dt.datetime.now().isoformat(timespec="seconds"),
           "items": [e["event_id"] for e in items], "decoy": decoy_note}
    json.dump(key, open(os.path.join(ROOT, "out", "_tmp", "review", pkg + "_key.json"), "w", encoding="utf-8"), indent=1)
    print(f"PACKAGE {pkg}: {len(items)} item(s) + {'1 decoy' if decoy_note else 'NO decoy (no alterable quote)'}")
    print(f"  blind folder : {d}   (give the reviewer ONLY this folder: prompt.txt, package.json, media/)")
    print(f"  key          : {os.path.join(ROOT, 'out', '_tmp', 'review', pkg + '_key.json')}   (NOT for the reviewer)")
    print(f"  next         : python scratch\\_s21\\dispatch_review.py {pkg} opus|fable <new reply file>   (blind dispatch; writes <reply>.provenance.json naming the model that answered)")
    print(f"                 then  python tools\\review_ingest.py --pack {pkg} --transcript <reply file> --reviewer opus|fable   (the model is read from the provenance)")
    print(f"                 a reply with no provenance needs --model-id <id> and --no-provenance-reason \"<why>\"; the record says the id was typed, and why")
    return 0


if __name__ == "__main__":
    sys.exit(main())
