#!/usr/bin/env python3
"""Post-fix verification. Every check FAILS LOUDLY if the fix did something it should not."""
import hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
fails = []


def check(name, fn):
    try:
        msg = fn()
        print(f"  PASS  {name}: {msg}")
    except AssertionError as e:
        fails.append(name)
        print(f"  FAIL  {name}: {e}")
    except Exception as e:
        fails.append(name)
        print(f"  ERROR {name}: {e!r}")


im = json.load(open("record/idmap.json", encoding="utf-8"))
ps = json.load(open("record/persons.json", encoding="utf-8"))


def c1():
    v = list(im["by_ahn"].values()) + list(im["by_label"].values())
    mx = max(int(x[1:]) for x in v if re.fullmatch(r"P\d+", x))
    assert im["next"] == 200 and im["next"] > mx, (im["next"], mx)
    assert "caspar brünner" not in im["by_label"], "bogus alias still present"
    assert "anna brünner, née bäulein" not in im["by_label"], "bogus alias still present"
    assert im["by_ahn"]["98"] == "P0195" and im["by_ahn"]["99"] == "P0196", "ahn 98/99 ids moved"
    assert im["by_ahn"]["330"] == "P0117" and im["by_ahn"]["331"] == "P0135"
    return f"next={im['next']} max_issued=P{mx:04d} by_label={len(im['by_label'])}"


def c2():
    bad = [(p["ahn"], p["id"]) for p in ps
           if (p.get("id") or "").startswith("P") and p.get("ahn")
           and p["id"] != im["by_ahn"].get(str(p["ahn"][0]))]
    assert not bad, bad
    d = [p for p in ps if p.get("ahn") and p["ahn"][0] == 165][0]
    assert d["father_id"] == "P0117" and d["mother_id"] == "P0135", (d["father_id"], d["mother_id"])
    return f"0 id mismatches; ahn165 father={d['father_id']} mother={d['mother_id']}"


def c3():
    n = len([p for p in ps if p.get("ahn")])
    occ = {p["ahn"][0] for p in ps if p.get("ahn")}
    e = len({s for a in occ for s in (2 * a, 2 * a + 1) if s not in occ})
    assert n == 127, f"card source count changed to {n}"
    assert e == 128, f"empty slots changed to {e}"
    return f"cards(source)={n} empty_slots={e} (locked at cards+1)"


def cards(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    i = h.index("var P = [")
    arr, _ = json.JSONDecoder().raw_decode(h[i + 8:])
    return arr


def c4():
    out = []
    for f in ("deploy/main/index.html", "deploy/share/index.html"):
        P = cards(f)
        a331 = [c for c in P if c["ahn"] == 331]
        assert len(P) == 127, f"{f} has {len(P)} cards"
        assert a331 and a331[0]["t"] == "c", f"{f} ahn331 tier={a331[0]['t'] if a331 else 'ABSENT'}"
        out.append(f"{os.path.basename(os.path.dirname(f))}=127")
    return " ".join(out) + " · ahn331 t='c' (Confirmed) on both"


def c5():
    P = cards("deploy/main/index.html")
    occ = {c["ahn"] for c in P}
    unreachable = sorted(x for x in occ
                         if any(y not in occ for y in [x // (2 ** k) for k in range(1, x.bit_length())] if y >= 1))
    assert not unreachable, f"cards the page cannot position: {unreachable}"
    return "all 127 reachable from ahn 1 (the renderer will draw every one)"


def c6():
    bad = []
    for f in os.listdir("record"):
        # mirror publish.py:551, which excludes dotfiles from its own record==deploy
        # gate: record/.tool_hashes.json is re-persisted AFTER the copy to deploy
        # (publish.py:1142), so it is expected to differ by one run.
        if f.startswith(".") or not f.endswith((".json", ".md", ".jsonl")):
            continue
        a = hashlib.sha256(open(f"record/{f}", "rb").read()).digest()
        for d in ("deploy/main", "deploy/share"):
            p = f"{d}/record/{f}"
            if os.path.exists(p) and hashlib.sha256(open(p, "rb").read()).digest() != a:
                bad.append(f"{f}@{d}")
    assert not bad, bad
    return "record/ byte-identical in both deploy trees"


def c7():
    b = open("record/persons.json", "rb").read()
    crlf, lf = b.count(b"\r\n"), b.count(b"\n") - b.count(b"\r\n")
    assert lf == 0, f"{lf} bare LF appeared — line endings drifted"
    d = subprocess.run(["git", "diff", "--numstat", "--", "record/persons.json", "record/idmap.json"],
                       capture_output=True, text=True).stdout.strip()
    return f"CRLF={crlf} bareLF=0 · diff numstat: {d.replace(chr(10), ' | ')}"


def c8():
    r = subprocess.run([sys.executable, "integrity.py"], capture_output=True, text=True)
    m = re.search(r"hard errors\s*:\s*(\d+)", r.stdout)
    n = int(m.group(1)) if m else -1
    assert n == 0, f"integrity.py reports {n} hard errors"
    assert "[S]" not in r.stdout, "an [S] id-ledger error survived"
    return "integrity.py: 0 hard errors, no [S] findings"


print("POST-FIX VERIFICATION")
for nm, fn in (("idmap invariants", c1), ("record ids agree with ledger", c2),
               ("chart arithmetic", c3), ("deployed card count + tier", c4),
               ("renderer reachability", c5), ("record == deploy", c6),
               ("formatting / diff size", c7), ("integrity gate", c8)):
    check(nm, fn)

print()
print("RESULT:", "ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
sys.exit(1 if fails else 0)
