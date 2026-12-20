"""Independent adversarial check of the TITL-truncation finding.
Reads ONLY. Measures the audited snapshot and the live file separately."""
import json, re, sys, collections

SRC = json.load(open('record/sources.json', encoding='utf-8'))
cap = {}
for s in SRC:
    c = re.sub(r"[\r\n\t]+", " ", (s.get("caption") or s["id"])).strip()
    cap[s["id"]] = c

def analyse(path, label):
    raw = open(path, encoding='utf-8').read().split("\n")
    # line numbers 1-based
    recs = []           # (xref, titl_lineno, titl_value, file_lineno, file_value)
    cur = None
    for i, ln in enumerate(raw, 1):
        m = re.match(r"^0 @(S\d+)@ SOUR$", ln)
        if m:
            cur = {"x": m.group(1), "titl": None, "tl": None, "file": None, "fl": None}
            recs.append(cur); continue
        if ln.startswith("0 "):
            cur = None; continue
        if cur is None: continue
        if ln.startswith("1 TITL "):
            cur["titl"] = ln[7:]; cur["tl"] = i
        elif ln.startswith("2 FILE "):
            cur["file"] = ln[7:]; cur["fl"] = i
    print(f"\n===== {label}: {path} =====")
    print("SOUR records                     :", len(recs))
    trunc = [r for r in recs if r["titl"] and r["titl"].endswith("…")]
    print("TITL values ending U+2026        :", len(trunc))
    print("TITL values NOT ending U+2026    :", len(recs) - len(trunc))
    # ellipsis is a real UTF-8 char?
    print("ellipsis codepoint               :", hex(ord(trunc[0]['titl'][-1])) if trunc else 'n/a')
    print("HEAD CHAR line                   :", [l for l in raw[:12] if l.startswith('1 CHAR')])
    lens = [len(r["titl"]) for r in recs if r["titl"] is not None]
    print("max emitted TITL value length    :", max(lens), " min:", min(lens))
    print("TITL values > 248 chars (5.5.1)  :", sum(1 for L in lens if L > 248))
    print("TITL values = 0 chars            :", sum(1 for L in lens if L == 0))
    print("max full LINE length             :", max(len(l) for l in raw))
    print("CONC/CONT lines in whole file    :", sum(1 for l in raw if re.match(r'^\d+ CON[CT]\b', l)))
    # discarded characters, matched by FILE id -> sources.json caption
    missing = [r for r in recs if r["file"] not in cap]
    print("SOUR whose FILE id not in sources.json:", len(missing))
    disc = 0; ntrunc_matched = 0; longest = 0
    for r in recs:
        c = cap.get(r["file"])
        if c is None: continue
        longest = max(longest, len(c))
        if len(c) > 200:
            ntrunc_matched += 1
            emitted = c[:200].rsplit(" ", 1)[0]
            disc += len(c) - len(emitted)
    print("captions >200 chars (would trunc):", ntrunc_matched)
    print("caption chars discarded          :", disc,
          f"(mean {disc//max(ntrunc_matched,1)} per truncated caption)")
    print("longest caption in sources.json  :", longest)
    # collisions
    by = collections.defaultdict(list)
    for r in recs:
        if r["titl"] is not None: by[r["titl"]].append(r)
    coll = {k: v for k, v in by.items() if len(v) > 1}
    print("TITL strings shared by >1 record :", len(coll), f"({sum(len(v) for v in coll.values())} records)")
    for k, v in coll.items():
        xs = " / ".join("@%s@" % r["x"] for r in v)
        print(f"  {xs}  titl_lines={[r['tl'] for r in v]}  emitted_len={len(k)}")
        for r in v:
            print("      FILE:", r["file"])
        caps = [cap.get(r["file"], "<<no caption>>") for r in v]
        # first divergence
        a, b = caps[0], caps[1]
        d = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        print("      captions first differ at char index:", d)
        print("      A cont:", repr(a[195:250]))
        print("      B cont:", repr(b[195:250]))
    return recs

for path, label in (('scratch/_gedverify/_audited_59bd9eb.ged', 'AUDITED SNAPSHOT'),
                    ('record/hunter-knotts.ged', 'LIVE FILE (moved on)')):
    analyse(path, label)
