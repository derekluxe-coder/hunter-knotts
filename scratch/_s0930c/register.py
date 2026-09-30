"""Session s0930c (61a66725) registrar write 2 of 2: the German batch's reads.

ONE writer, three record files, every pre-existing byte outside the intended change unchanged (asserted):
  record/readings.json  - 16 readings APPENDED in the file's own format (indent 2, CRLF), under
                          crop.record's O_EXCL lock (the pattern of scratch/_s0930b/register.py).
  record/conflicts.json - C019, C020, C031, C035, C044: one new update key each + media ids in evidence
                          (round-trips at indent 1, CRLF - asserted).
  record/sources.json   - media/226 and media/396: transcription, verified_against_image, one caption
                          sentence (round-trips at indent 1, CRLF - asserted).
Texts come ONLY from the reviewed drafts file (pinned by sha256 once reviewed) + the engine's own runs.json
answers (quoted verbatim) + geometry.json (built from runs.json). --preview writes the exact entries to
scratch/_s0930c/preview_entries.json for review; --write also requires the guard (night_owner QUIET or
ACTIVE only on this session's own record/ writes, AND exactly one Claude Code CLI).
PARTIAL-WRITE RECOVERY: files are staged as .s0930c.tmp then replaced; if a crash lands between replaces,
restore the three files from HEAD (git checkout -- record/readings.json record/conflicts.json
record/sources.json) and re-run.
usage: python scratch/_s0930c/register.py [--preview | --write]
"""
import hashlib, json, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
DRAFTS = os.environ.get("S0930C_DRAFTS", "scratch/_s0930c/drafts_v1.json")
DRAFTS_SHA256 = os.environ.get("S0930C_DRAFTS_SHA256")          # required for --write
GEO = json.load(open("scratch/_s0930c/geometry.json", encoding="utf-8"))
READS, CONF, SRC = "record/readings.json", "record/conflicts.json", "record/sources.json"
RUNS = {r["run_id"]: r for r in json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))}
M226 = "media/226_Mechenried_MARRIAGE_index_p99_Humprechtshausen_B.jpg"
M396 = "media/396_Mechenried_marriages_pp105-106_1813-1814_frame07_0027.jpg"
EVIDENCE = {"C019": [M396, M226], "C020": [M396], "C031": [M396, M226], "C035": [M396, M226], "C044": [M226]}
OWN_FILES = {"routes_log.jsonl", "sources.json", "readings.json", "conflicts.json"}
MODEL = {"cowork-opus": "claude-opus-5-5", "cowork-fable": "claude-fable-5-1"}
DISPATCH = ("Both runs were dispatched in session 61a66725 through tools/reader_isolation.py from per-run orphan git "
            "worktrees (scratch/_s0930b/wt_dispatch.py; each run folder's worktree.json records the worktree and the "
            "reader's recorded cwd, inside it for every run); provenance sidecars show the requested family answered "
            "and the other required family did not.")
MODE = sys.argv[1] if len(sys.argv) > 1 else "--dry"

_raw = open(DRAFTS, "rb").read()
if MODE == "--write":
    if not DRAFTS_SHA256 or hashlib.sha256(_raw).hexdigest() != DRAFTS_SHA256:
        raise SystemExit("REFUSED: the drafts file is not the reviewed one (sha256 missing or mismatched)")
DR = json.loads(_raw.decode("utf-8"))


def crlf_dump(obj, indent):
    return json.dumps(obj, indent=indent, ensure_ascii=False).replace("\n", "\r\n").encode("utf-8")


def reading_entries():
    shas = {}
    out = []
    for d in DR["readings"]:
        g = GEO[d["target"]]
        img_rel = g["image"].replace("deploy/main/", "")
        if img_rel not in shas:
            shas[img_rel] = hashlib.sha256(open(g["image"], "rb").read()).hexdigest()[:16]
        quotes = []
        ctrl = None
        for reader in ("cowork-opus", "cowork-fable"):
            run = RUNS[g["runs"][reader]]
            assert run["status"] == "OK" and run["controls_ok"] and not run["uncontrolled"], run["run_id"]
            assert run["target_id"] == d["target"] and run["reader"] == reader, run["run_id"]
            quotes.append(f"{reader} {run['run_id']} ({MODEL[reader]}): '{run['answer']}'")
            ctrl = ctrl or run.get("control_readings")
        verdicts = "; ".join(f"{k}: {v}" for k, v in d["verdicts"].items())
        e = {
            "reading_id": d["reading_id"],
            "image": img_rel,
            "image_sha256": shas[img_rel],
            "box_fractional": g["box"],
            "scale": g["scale"],
            "text_read": d["text_read"],
            "note": (d["desc"] + " " + ". ".join(quotes) + ". Both runs' controls passed. "
                     f"Engine target {d['target']}, region read {g['region_read']} (native px, padded), scale "
                     f"{g['scale']}. BY LABEL: {verdicts}. {DR['_what']} {DISPATCH} {DR['reviewed']}"),
            "hand": "handwritten",
            "engine_targets": [d["target"]],
        }
        if d.get("exhausted"):
            e["exhausted"] = d["exhausted"]
        out.append(e)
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
    for cid, u in DR["conflict_updates"].items():
        c = next(x for x in data if x.get("conflict_id") == cid)
        if u["key"] in c:
            raise SystemExit(f"REFUSED: {cid} already has {u['key']}")
        c[u["key"]] = u["text"]
        ev = c.setdefault("evidence", [])
        for m in EVIDENCE[cid]:
            if m not in ev:
                ev.append(m)
    changed = [b.get("conflict_id") for a, b in zip(before, data) if a != b]
    assert sorted(changed) == sorted(DR["conflict_updates"]), changed
    return crlf_dump(data, 1), changed


def update_sources():
    raw = open(SRC, "rb").read()
    data = json.loads(raw.decode("utf-8"))
    assert crlf_dump(data, 1) == raw, "sources.json no longer round-trips; refusing"
    before = json.loads(raw.decode("utf-8"))
    for sid, u in DR["source"].items():
        s = next(x for x in data if x.get("id") == sid)
        assert not s.get("transcription"), f"{sid} already has a transcription"
        assert "..." not in u["transcription"], f"{sid}: ellipsis (check I)"
        s["transcription"] = u["transcription"]
        s["verified_against_image"] = u["verified_against_image"]
        if u["caption_append"] not in s["caption"]:
            s["caption"] += u["caption_append"]
    changed = [b.get("id") for a, b in zip(before, data) if a != b]
    assert sorted(changed) == sorted(DR["source"]), changed
    return crlf_dump(data, 1)


def guard():
    no = subprocess.run([sys.executable, "tools/night_owner.py"], capture_output=True, text=True)
    out = no.stdout + no.stderr
    if "NIGHT OWNER: QUIET" not in out:
        signs = [l.strip() for l in out.splitlines() if l.strip().startswith("- ")]
        m = re.search(r"newest non-derived: (\S+)\)", signs[0]) if len(signs) == 1 else None
        if not (m and "record/ data file touched" in signs[0] and m.group(1) in OWN_FILES):
            raise SystemExit("REFUSED: night_owner shows a sign this session did not make:\n" + out[-900:])
    ps = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                         "scratch/_s0930c/cli_count.ps1"], capture_output=True, text=True)
    m = re.search(r"COUNT=(\d+)", ps.stdout)
    if not m or m.group(1) != "1":
        raise SystemExit("REFUSED: Claude Code CLI count is not exactly 1 (or unmeasured):\n" + ps.stdout[-600:])
    return [l for l in out.splitlines() if "NIGHT OWNER" in l][-1:]


def build():
    ents = reading_entries()
    new_reads, n0, n1 = append_readings(ents)
    new_conf, changed = update_conflicts()
    new_src = update_sources()
    return ents, new_reads, new_conf, new_src, (n0, n1, changed)


if __name__ == "__main__":
    DR.setdefault("reviewed", "[REVIEW SENTENCE PENDING]")
    if MODE in ("--dry", "--preview"):
        ents, _, _, _, info = build()
        print(f"readings {info[0]} -> {info[1]}; conflicts changed {info[2]}; sources {list(DR['source'])}")
        if MODE == "--preview":
            json.dump({"readings": ents, "conflict_updates": DR["conflict_updates"], "sources": DR["source"],
                       "evidence_added": EVIDENCE}, open("scratch/_s0930c/preview_entries.json", "w",
                       encoding="utf-8"), ensure_ascii=False, indent=1)
            print("preview -> scratch/_s0930c/preview_entries.json")
        print("DRY RUN - nothing written.")
        raise SystemExit(0)
    assert MODE == "--write"
    assert "PENDING" not in DR["reviewed"], "the review sentence is not written"
    print("guard:", guard())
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
        ents, new_reads, new_conf, new_src, info = build()     # read + build UNDER the lock
        staged = []
        for path, blob in ((READS, new_reads), (CONF, new_conf), (SRC, new_src)):
            tmp = path + ".s0930c.tmp"
            with open(tmp, "wb") as f:
                f.write(blob); f.flush(); os.fsync(f.fileno())
            staged.append((tmp, path, len(blob)))
        for tmp, path, n in staged:
            os.replace(tmp, path)
            print("WROTE", path, n, "bytes")
        print(f"readings {info[0]} -> {info[1]}; conflicts changed {info[2]}")
    finally:
        os.remove(lock)
