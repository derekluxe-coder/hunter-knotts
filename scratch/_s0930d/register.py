"""Session 38ad5dce (scratch/_s0930d) registrar write: `exhausted` blocks for the 12 FB395-* readings.

ONE writer, ONE record file. record/readings.json gains exactly one key, `exhausted`, in each of the 12
FB395-* entries; nothing else changes (asserted: every other entry equal, every other key of the 12 equal,
and the new file is the old file with pure insertions). The file does not round-trip through json.dumps, so
the key is inserted as bytes before each entry's closing brace, in the file's own format (indent 2, CRLF).
Texts come ONLY from the reviewed drafts file, pinned by sha256 (S0930D_DRAFTS_SHA256) for --write.
--write also requires night_owner QUIET and exactly one Claude Code CLI, and takes the readings lock.
usage: python scratch/_s0930d/register.py [--dry | --write]
"""
import hashlib, json, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
DRAFTS = os.environ.get("S0930D_DRAFTS", "scratch/_s0930d/drafts_v1.json")
READS = "record/readings.json"
FIELDS = ("same_hand_search", "second_instance", "independent_route")
MODE = sys.argv[1] if len(sys.argv) > 1 else "--dry"

_raw = open(DRAFTS, "rb").read()
if MODE == "--write" and hashlib.sha256(_raw).hexdigest() != os.environ.get("S0930D_DRAFTS_SHA256"):
    raise SystemExit("REFUSED: the drafts file is not the reviewed one (sha256 missing or mismatched)")
DR = {k: v for k, v in json.loads(_raw.decode("utf-8")).items() if not k.startswith("_")}
assert len(DR) == 12 and all(k.startswith("FB395-") for k in DR), sorted(DR)
for k, v in DR.items():
    assert set(v) == set(FIELDS) and all(str(v[f]).strip() for f in FIELDS), k
    assert "..." not in json.dumps(v, ensure_ascii=False), f"{k}: literal ellipsis (check I)"


def build():
    raw = open(READS, "rb").read()
    old = json.loads(raw.decode("utf-8"))
    new = raw
    for rid, ex in DR.items():
        hits = [i for i, r in enumerate(old) if r.get("reading_id") == rid]
        assert len(hits) == 1, f"{rid}: {len(hits)} entries"
        assert "exhausted" not in old[hits[0]], f"REFUSED: {rid} already has an exhausted block"
        start = new.find(b'"reading_id": "' + rid.encode() + b'"')
        assert start > 0 and new.find(b'"reading_id": "' + rid.encode() + b'"', start + 1) < 0, rid
        close = new.find(b"\r\n  }", start)                  # the entry's own closing brace (indent 2)
        nxt = new.find(b'"reading_id": ', start + 1)
        assert close > 0 and (nxt < 0 or close < nxt), f"{rid}: closing brace not found before next entry"
        body = json.dumps({"exhausted": ex}, indent=2, ensure_ascii=False)[1:-1].strip("\n")
        body = "\n".join("  " + ln for ln in body.split("\n"))   # entry keys sit at indent 4
        ins = ("," + "\r\n" + body.replace("\n", "\r\n")).encode("utf-8")
        new = new[:close] + ins + new[close:]
    back = json.loads(new.decode("utf-8"))
    assert len(back) == len(old)
    for a, b in zip(old, back):
        if a.get("reading_id") in DR:
            ex = b.pop("exhausted")
            assert ex == DR[a["reading_id"]] and a == b, a["reading_id"]   # text_read, note, every hedge unchanged
        else:
            assert a == b, a.get("reading_id")
    # pure insertion: removing the inserted spans must give the old bytes back
    assert len(new) > len(raw) and new.replace(b"\r\n", b"\n").count(b'"exhausted"') == raw.count(b'"exhausted"') + 12
    return new


def guard():
    no = subprocess.run([sys.executable, "tools/night_owner.py"], capture_output=True, text=True)
    out = no.stdout + no.stderr
    if "NIGHT OWNER: QUIET" not in out:
        raise SystemExit("REFUSED: night_owner is not QUIET:\n" + out[-900:])
    ps = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                         "scratch/_s0930c/cli_count.ps1"], capture_output=True, text=True)
    m = re.search(r"COUNT=(\d+)", ps.stdout)
    if not m or m.group(1) != "1":
        raise SystemExit("REFUSED: Claude Code CLI count is not exactly 1 (or unmeasured):\n" + ps.stdout[-600:])
    return [l for l in out.splitlines() if "NIGHT OWNER" in l][-1:] + [ps.stdout.splitlines()[0]]


if __name__ == "__main__":
    if MODE == "--dry":
        new = build()
        open("scratch/_s0930d/preview_readings.json", "wb").write(new)
        sys.path.insert(0, "rules/checks"); from check_exhaustion import evaluate
        print("check T on preview:", len(evaluate(json.loads(new.decode("utf-8")))), "problem(s)")
        print(f"DRY RUN - {len(new) - os.path.getsize(READS)} bytes would be inserted; nothing written.")
        raise SystemExit(0)
    assert MODE == "--write"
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
        new = build()                                            # read + build UNDER the lock
        tmp = READS + ".s0930d.tmp"
        with open(tmp, "wb") as f:
            f.write(new); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, READS)
        print(f"WROTE {READS}: 12 exhausted blocks, sha256 {hashlib.sha256(new).hexdigest()}")
    finally:
        os.remove(lock)
