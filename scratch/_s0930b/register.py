"""Session 294d68b4 (scratch/_s0930b) registrar write: the media/395 family-book reads.

ONE writer. Three record files, each written so that every pre-existing byte outside the
intended change is unchanged (checked, not assumed):
  record/readings.json   - 12 readings APPENDED in the file's own format (indent 2, CRLF).
                           crop.record would rewrite the whole file at indent 1 with LF
                           (measured 30 Sep: the file does not round-trip through its dumper),
                           so entries are built exactly as crop.record builds them and inserted
                           before the closing bracket, under crop.record's own O_EXCL lock.
  record/conflicts.json  - six conflicts gain one update key each, and media/395 in their
                           evidence list (the file round-trips byte-identically at indent 1,
                           CRLF, no trailing newline - measured).
  record/sources.json    - media/395: verified_against_image, transcription, and one sentence
                           appended to its caption (round-trips at indent 1, CRLF - measured).
Source of every text: scratch/_s0930b/drafts_v4.json (built by build_v4.py), pinned by sha256 with
geometry.json: the writer refuses any other bytes. --write also refuses unless tools/night_owner.py
prints QUIET. PARTIAL-WRITE RECOVERY: the three files are staged as .s0930b.tmp and only then replaced;
if a crash lands between replaces, restore record/readings.json, conflicts.json and sources.json from
HEAD (git checkout -- <those three paths>) and rerun. Lock FIRST, then read, build and write (reading_engine
_locked pattern: acquire -> reload -> mutate -> save -> release).
usage: python scratch/_s0930b/register.py [--write]   (default is a dry run)
"""
import hashlib, json, os, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
DRAFTS = "scratch/_s0930b/drafts_v4.json"
# v4 = v3 (sha 534a9ef6..., checked by the final review) + that review's corrections, applied as suggested and
# verified field by field against v3 (every change maps to a finding; nothing else moved).
DRAFTS_SHA256 = "750a69c958700524335aae67691998d526175e9a2a986757b65d78721d704693"
GEO_SHA256 = "82565f6111f85f1712a9b523bc94026a0828b95c1a70ba22cf07861974288910"  # verified against every run by the final review
_raw = open(DRAFTS, "rb").read()
if hashlib.sha256(_raw).hexdigest() != DRAFTS_SHA256:
    raise SystemExit("REFUSED: drafts_v4.json is not the verified file (sha256 mismatch) - re-verify before registering")
DR = json.loads(_raw.decode("utf-8"))
_graw = open("scratch/_s0930b/geometry.json", "rb").read()
if hashlib.sha256(_graw).hexdigest() != GEO_SHA256:
    raise SystemExit("REFUSED: geometry.json is not the verified file (sha256 mismatch)")
GEO = json.loads(_graw.decode("utf-8"))
IMG_REL = "media/395_Familienbuch_Humprechtshausen_p124-125_frame03_0023.jpg"
IMG_ABS = os.path.join("deploy", "main", IMG_REL)
READS = "record/readings.json"
CONF = "record/conflicts.json"
SRC = "record/sources.json"
UPDATE_KEY = {"C019": "update_30sep", "C020": "update_30sep", "C031": "update_30sep",
              "C034": "update_30sep", "C035": "update_30sep_2", "C041": "update_30sep"}
REVIEWED = ("Registered 30 Sep 2026 by the session registrar (session 294d68b4, scratch/_s0930b) after "
            "adversarial review in isolated worktrees: round 1 (opus verifier, fable second opinion, opus "
            "record-consistency; review_results.json), round 2 on the corrections (opus, fable; "
            "rereview_results.json), and a final check of the round-2 corrections (opus, fable; "
            "finalcheck_results.json), whose own corrections were applied as suggested and checked field "
            "by field against the version it reviewed, not re-reviewed.")
FFEDA = {"fb124-lower-hv", "fb124-lower-cop", "fb124-lower-hm"}
DISPATCH_FFEDA = ("Both runs were dispatched in session ffeda0d2 through tools/reader_isolation.py from a "
                  "temp directory (not a worktree).")
DISPATCH_WT = ("Both runs were dispatched in session 294d68b4 through tools/reader_isolation.py from per-run "
               "orphan git worktrees (scratch/_s0930b/wt_dispatch.py; each run folder's worktree.json "
               "records the worktree and the reader's recorded cwd).")
WRITE = "--write" in sys.argv


def crlf_dump(obj, indent):
    return json.dumps(obj, indent=indent, ensure_ascii=False).replace("\n", "\r\n").encode("utf-8")


def reading_entries():
    sha = hashlib.sha256(open(IMG_ABS, "rb").read()).hexdigest()[:16]
    out = []
    for d in DR["readings"]:
        g = GEO[d["target"]]
        verdicts = "; ".join(f"{k}: {v}" for k, v in d["verdicts"].items())
        out.append({
            "reading_id": d["reading_id"],
            "image": IMG_REL,
            "image_sha256": sha,
            "box_fractional": g["box"],
            "scale": g["scale"],
            "text_read": d["text_read"],
            "note": (d["note"] + f" Engine target {d['target']}, region read {g['region_read']} "
                     f"(native px, padded), scale {g['scale']}. BY LABEL: {verdicts}. {DR['_what']} "
                     f"{DISPATCH_FFEDA if d['target'] in FFEDA else DISPATCH_WT} {REVIEWED}"),
            "hand": "handwritten",
            "engine_targets": [d["target"]],
        })
    return out


def append_readings(entries):
    raw = open(READS, "rb").read()
    old = json.loads(raw.decode("utf-8"))
    have = {r.get("reading_id") for r in old}
    clash = [e["reading_id"] for e in entries if e["reading_id"] in have]
    if clash:
        raise SystemExit(f"REFUSED: reading ids already present: {clash}")
    assert raw.endswith(b"\r\n]"), "readings.json does not end the way this writer expects"
    blocks = []
    for e in entries:
        body = json.dumps(e, indent=2, ensure_ascii=False)
        blocks.append("\n".join("  " + ln for ln in body.split("\n")))
    ins = (",\r\n" + ",\r\n".join(b.replace("\n", "\r\n") for b in blocks)).encode("utf-8")
    new = raw[:-3] + ins + b"\r\n]"
    back = json.loads(new.decode("utf-8"))
    assert back[:len(old)] == old and back[len(old):] == entries, "append check failed"
    assert new.startswith(raw[:-3]), "a pre-existing byte changed"
    return new, len(old), len(back)


def update_conflicts():
    raw = open(CONF, "rb").read()
    data = json.loads(raw.decode("utf-8"))
    assert crlf_dump(data, 1) == raw, "conflicts.json no longer round-trips; refusing"
    before = json.loads(raw.decode("utf-8"))
    for cid, text in DR["conflict_updates"].items():
        c = next(x for x in data if x.get("conflict_id") == cid)
        key = UPDATE_KEY[cid]
        if key in c:
            raise SystemExit(f"REFUSED: {cid} already has {key}")
        c[key] = text
        ev = c.setdefault("evidence", [])
        if IMG_REL not in ev:
            ev.append(IMG_REL)
    changed = [b.get("conflict_id") or b.get("person_id") for a, b in zip(before, data) if a != b]
    assert sorted(changed) == sorted(DR["conflict_updates"]), changed
    return crlf_dump(data, 1), changed


def update_source():
    raw = open(SRC, "rb").read()
    data = json.loads(raw.decode("utf-8"))
    assert crlf_dump(data, 1) == raw, "sources.json no longer round-trips; refusing"
    s = next(x for x in data if x.get("id") == IMG_REL)
    s["verified_against_image"] = DR["source"]["verified_against_image"]
    s["transcription"] = DR["source"]["transcription"]
    if DR["source"]["caption_append"] not in s["caption"]:
        s["caption"] += DR["source"]["caption_append"]
    return crlf_dump(data, 1)


def build():
    ents = reading_entries()
    new_reads, n0, n1 = append_readings(ents)
    new_conf, changed = update_conflicts()
    new_src = update_source()
    print(f"readings: {n0} -> {n1} ({[e['reading_id'] for e in ents]})")
    print(f"conflicts changed: {changed}")
    print("sources: media/395 verified_against_image + transcription + caption sentence")
    return new_reads, new_conf, new_src


if __name__ == "__main__":
    if not WRITE:
        build()
        print("DRY RUN - nothing written. Re-run with --write.")
        raise SystemExit(0)
    import subprocess
    no = subprocess.run([sys.executable, "tools/night_owner.py"], capture_output=True, text=True)
    if no.returncode != 0 or "QUIET" not in no.stdout:
        raise SystemExit("REFUSED: night_owner is not QUIET: " + (no.stdout + no.stderr)[-800:])
    print("night_owner:", [l for l in no.stdout.splitlines() if "NIGHT OWNER" in l][-1:])
    lock = READS + ".lock"
    deadline = time.time() + 60
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode()); os.close(fd); break
        except FileExistsError:
            if time.time() > deadline:
                raise SystemExit("readings.json lock busy >60s - another recorder is active")
            time.sleep(0.25)
    try:
        new_reads, new_conf, new_src = build()   # read + build UNDER the lock
        staged = []
        for path, blob in ((READS, new_reads), (CONF, new_conf), (SRC, new_src)):
            tmp = path + ".s0930b.tmp"
            with open(tmp, "wb") as f:
                f.write(blob); f.flush(); os.fsync(f.fileno())
            staged.append((tmp, path, len(blob)))
        for tmp, path, n in staged:
            os.replace(tmp, path)
            print("WROTE", path, n, "bytes")
    finally:
        os.remove(lock)
