#!/usr/bin/env python3
"""
_idfix_apply.py — repair the P0195/P0196 id collision introduced by commit 5d738831.

WHAT WENT WRONG
  The 19 Sep session minted "the next two free" person ids for Caspar Brünner (ahn 330)
  and Anna Brünner née Bäulein (ahn 331). They were not free: record/idmap.json's by_ahn
  map has assigned P0195 to ahn 98 (David Sherry) and P0196 to ahn 99 (Eliza [Sherry?])
  since 17 Sep — the only two slots the queue ledger has ever recorded as FILLED. The same
  commit wound "next" backwards 200 -> 197, so the next person minted would be handed
  P0197 (Jacob Hatton), then P0198 (Jane Stanley), then P0199 (James Ray).

  Nothing shows on the site because build.py:111 overwrites p["id"] from by_ahn and
  build.py:158-160 re-derives father_id/mother_id by ahn arithmetic. The RECORD is wrong;
  the published output is right. The record is the thing of value.

WHAT THIS DOES (7 edits, no ahn value touched, card count must stay 127)
  record/idmap.json
    1. "next": 197 -> 200                      (200 = one past P0199, the highest id issued)
    2. drop by_label "caspar brünner": P0195   (a label alias onto David Sherry's id)
    3. drop by_label "anna brünner, née bäulein": P0196
       ... and the trailing comma on the line above them
  record/persons.json
    4. ahn 165 Dorothea  "father_id": P0195 -> P0117   (the canonical id for ahn 330)
    5. ahn 165 Dorothea  "mother_id": P0196 -> P0135   (the canonical id for ahn 331)
    6. ahn 330 Caspar    remove "id": "P0195"          (+ the comma on the line above)
    7. ahn 331 Anna      remove "id": "P0196"

  Edits 6-7 REMOVE rather than rewrite: 18 of the 127 ahn-bearing entries carry no "id"
  key at all — including Caspar and Anna themselves before 5d738831, and their own parents
  at ahn 662/663. build.py mints the id from by_ahn for every ahn-bearing person, so a
  stored id is redundant and can only drift. This is a true revert of the bad addition.

  The genealogical finding (Dorothea's parent links) is KEPT. Only the ids were wrong.

SAFETY
  - refuses to run while tools/night_owner.py reports ACTIVE (never-list rule 5)
  - refuses unless every target string occurs EXACTLY once
  - backs both files up first, namespaced per run
  - preserves line endings byte-for-byte (idmap = LF, persons = CRLF) and the
    absent trailing newline, so the diff stays minimal
  - re-parses both files as JSON afterwards and re-checks the invariants
"""
import json, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DRY = "--apply" not in sys.argv

# ---------------------------------------------------------------- the gate
gate = subprocess.run([sys.executable, "tools/night_owner.py"],
                      capture_output=True, text=True).stdout
if "ACTIVE" in gate.upper():
    sys.exit("REFUSED: night_owner reports ACTIVE — another session owns record/.\n" + gate)
print("gate:", gate.strip().splitlines()[0] if gate.strip() else "(no output)")


def read(path):
    raw = open(path, "rb").read()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    return raw.decode("utf-8"), nl, raw.endswith(b"\n")


def write(path, text, nl, trailing):
    data = text.encode("utf-8")
    if not trailing and data.endswith(nl.encode()):
        data = data[: -len(nl.encode())]
    open(path, "wb").write(data)


def sub_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        sys.exit(f"REFUSED [{label}]: expected exactly 1 occurrence of {old!r}, found {n}")
    print(f"   [{label}] {old!r} -> {new!r}")
    return text.replace(old, new, 1)


stamp = time.strftime("%Y%m%d_%H%M%S")
BK = os.path.join(ROOT, "scratch", f"_idfix_backup_{stamp}")

# ------------------------------------------------------------- idmap.json
im_path = "record/idmap.json"
im_text, im_nl, im_trail = read(im_path)
print(f"\n{im_path}  ({'LF' if im_nl == chr(10) else 'CRLF'}, trailing newline={im_trail})")

im_new = sub_once(im_text, '"next": 197,', '"next": 200,', "1 next")

# the two bogus by_label aliases sit on the last two lines of by_label; removing them
# means the line before must lose its trailing comma. Operate on whole lines.
# NOTE: the file stores non-ASCII JSON-escaped ("caspar brünner"), so match on
# the id at the end of the line and confine the search to the by_label section —
# by_ahn also contains "P0195"/"P0196" and those entries are the CORRECT ones.
lines = im_new.split(im_nl)
lbl_start = [i for i, l in enumerate(lines) if '"by_label"' in l]
if len(lbl_start) != 1:
    sys.exit(f"REFUSED: expected exactly one by_label section, found {lbl_start}")
lb = lbl_start[0]
idx_caspar = [i for i, l in enumerate(lines) if i > lb and l.rstrip().rstrip(",").endswith('"P0195"')]
idx_anna = [i for i, l in enumerate(lines) if i > lb and l.rstrip().rstrip(",").endswith('"P0196"')]
if len(idx_caspar) != 1 or len(idx_anna) != 1:
    sys.exit(f"REFUSED: expected one by_label line each; caspar={idx_caspar} anna={idx_anna}")
ic, ia = idx_caspar[0], idx_anna[0]
for i, want in ((ic, "caspar"), (ia, "anna")):
    if want not in lines[i].lower():
        sys.exit(f"REFUSED: line {i+1} is not the expected {want} alias: {lines[i]!r}")
if ia != ic + 1:
    sys.exit(f"REFUSED: the two alias lines are not adjacent ({ic}, {ia})")
if not lines[ic - 1].rstrip().endswith(","):
    sys.exit(f"REFUSED: line above the aliases does not end in a comma: {lines[ic-1]!r}")
print(f"   [2-3] dropping lines {ic+1}-{ia+1}: {lines[ic].strip()} / {lines[ia].strip()}")
print(f"         and the trailing comma on line {ic}: {lines[ic-1].strip()}")
lines[ic - 1] = lines[ic - 1].rstrip()[:-1]        # drop the trailing comma
del lines[ic:ia + 1]
im_new = im_nl.join(lines)

# ----------------------------------------------------------- persons.json
ps_path = "record/persons.json"
ps_text, ps_nl, ps_trail = read(ps_path)
print(f"\n{ps_path}  ({'CRLF' if ps_nl == chr(13)+chr(10) else 'LF'}, trailing newline={ps_trail})")

ps_new = sub_once(ps_text, '"father_id": "P0195"', '"father_id": "P0117"', "4 father")
ps_new = sub_once(ps_new, '"mother_id": "P0196"', '"mother_id": "P0135"', "5 mother")

for label, idstr in (("6 caspar id", "P0195"), ("7 anna id", "P0196")):
    plines = ps_new.split(ps_nl)
    hits = [i for i, l in enumerate(plines) if l.strip() == f'"id": "{idstr}"']
    if len(hits) != 1:
        sys.exit(f"REFUSED [{label}]: expected one bare id line for {idstr}, found {hits}")
    i = hits[0]
    if not plines[i - 1].rstrip().endswith(","):
        sys.exit(f"REFUSED [{label}]: line above is not comma-terminated: {plines[i-1]!r}")
    print(f"   [{label}] dropping line {i+1}: {plines[i].strip()}   "
          f"(and the comma on line {i}: {plines[i-1].strip()})")
    plines[i - 1] = plines[i - 1].rstrip()[:-1]
    del plines[i]
    ps_new = ps_nl.join(plines)

# ------------------------------------------------------------- validate
for name, txt in ((im_path, im_new), (ps_path, ps_new)):
    try:
        json.loads(txt)
    except Exception as e:
        sys.exit(f"REFUSED: {name} would not be valid JSON after the edit: {e!r}")
print("\nboth files parse as valid JSON after the edit.")

if DRY:
    print("\nDRY RUN — nothing written. Re-run with --apply to commit the edit to disk.")
    sys.exit(0)

os.makedirs(BK, exist_ok=True)
shutil.copy2(im_path, os.path.join(BK, "idmap.json"))
shutil.copy2(ps_path, os.path.join(BK, "persons.json"))
print(f"\nbackup written: {BK}")

write(im_path, im_new, im_nl, im_trail)
write(ps_path, ps_new, ps_nl, ps_trail)
print("APPLIED.")

# ------------------------------------------------------------- re-verify
im = json.load(open(im_path, encoding="utf-8"))
ps = json.load(open(ps_path, encoding="utf-8"))
allv = list(im["by_ahn"].values()) + list(im["by_label"].values())
mx = max(int(v[1:]) for v in allv)
assert im["next"] == 200 and im["next"] > mx, (im["next"], mx)
assert "caspar brünner" not in im["by_label"]
assert "anna brünner, née bäulein" not in im["by_label"]
assert im["by_ahn"]["98"] == "P0195" and im["by_ahn"]["99"] == "P0196"
assert im["by_ahn"]["330"] == "P0117" and im["by_ahn"]["331"] == "P0135"
d = [p for p in ps if p.get("ahn") and p["ahn"][0] == 165][0]
assert d["father_id"] == "P0117" and d["mother_id"] == "P0135", (d["father_id"], d["mother_id"])
bad = [(p["ahn"], p["id"]) for p in ps
       if (p.get("id") or "").startswith("P") and p.get("ahn")
       and p["id"] != im["by_ahn"].get(str(p["ahn"][0]))]
assert not bad, bad
n = len([p for p in ps if p.get("ahn")])
occ = {p["ahn"][0] for p in ps if p.get("ahn")}
e = len({s for a in occ for s in (2 * a, 2 * a + 1) if s not in occ})
assert n == 127 and e == 128, (n, e)
b = open(ps_path, "rb").read()
assert b.count(b"\r\n") == 5239 and b.count(b"\n") - b.count(b"\r\n") == 0, "line endings drifted"
print(f"VERIFIED: next={im['next']} max_issued=P{mx:04d} · cards={n} · empty_slots={e} · "
      f"id mismatches=0 · Dorothea f={d['father_id']} m={d['mother_id']}")
