"""Session s0930c registrar write 1 of 2: REGISTER the captured marriage-register frame
(Matricula 03160 frame 07_0027, pp.105-106) as media/396 BEFORE any reader sees it, so the
blind reads are made on exactly these bytes.

Writes (one writer):
  scratch/matricula/03160_07_0027_RT0046.jpg + a fetch_log.jsonl line (the raw capture, bytes unchanged)
  deploy/main/media, deploy/share/media, snap/main/media  <- the raw bytes, unchanged
  deploy/main/mediacat, deploy/share/mediacat, snap/main/mediacat  <- 400 px grayscale thumb
  record/sources.json  <- ONE entry appended; every pre-existing byte unchanged (the file round-trips
                          at indent 1, CRLF, no trailing newline - asserted, not assumed)
Guard: refuses unless tools/night_owner.py is QUIET, or ACTIVE with its ONLY sign a record/ file this
session wrote (routes_log.jsonl: RT0046), AND exactly one Claude Code CLI process is running.
usage: python scratch/_s0930c/register_media.py [--write]   (default is a dry run)
"""
import hashlib, io, json, os, re, shutil, subprocess, sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
RAW = "scratch/_s0930c/frames/07_0027.jpg"
RAW_SHA = "331393bdcbc54a73d0dba180aad9fa01afb7f13e06cc27168fc8e78aac2217b5"   # fetch_log.json, 08:59:48
CAPTURED = "2026-09-30T08:59:48"
NAME = "396_Mechenried_marriages_pp105-106_1813-1814_frame07_0027.jpg"
REL = "media/" + NAME
THUMB = "mediacat/396_t.jpg"
SRC = "record/sources.json"
OWN_FILES = {"routes_log.jsonl", "sources.json"}

CAPTION = (
    "CAPTURED 30 Sep 2026 08:59 ET at native resolution (2964x2738) from Matricula, Mechenried volume "
    "03160, marriage register (Matricula conjugatorum), frame 07_0027: the spread of pp.105 (left) and 106 "
    "(right), years 1813 and 1814. Captured under route RT0046 (logged 08:59:23, twenty-five seconds "
    "before; check P). REGISTERED BEFORE ANY READING so that blind reads are made on exactly these pixels. "
    "NOTHING IS READ OR CLAIMED FROM IT YET. Layout only: each marriage runs ACROSS the spread - the "
    "groom's columns on p.105 (place; Nomen sponsi; status, religio, domicilium; sponsi parentes; solutus "
    "an viduus; locus et tempus nativitatis et domicilii; tempus benedictionis nuptialis) and the bride's on "
    "p.106 (nomen sponsae; status; parentes sponsae; soluta an vidua; locus et tempus nativitatis; "
    "dispensatio; testes). HOW THIS FRAME WAS FOUND - two independent finding routes, worked separately: "
    "(a) BY INDEX: the Registerband marriage index p.99, Humprechtshausen letter B (media/226), read blind "
    "by both required families this session, gives one of its lines the folio 105 and the year 1814; "
    "(b) BY DATE: the family-book copulation cell of the lower household on p.124 (media/395, reading "
    "FB395-lower-cop, 181[4/6] Ju[l/n]i 6). THE FRAME MAP'S EXTRAPOLATION WAS OFF BY ONE: at two pages per "
    "frame from p.72 at 07_0010 it put p.105 at 07_0026, but 07_0026 carries pp.103-104 (1812-1813), read "
    "from its own page numbers. Frames 07_0025 to 07_0030 were fetched for navigation only and are not "
    "registered. THE TARGET is the LAST entry on the spread (place column Humprechtshausen); its writing ends "
    "above the lower edge of both pages, and 07_0028 (pp.107-108) opens with a different entry, so no "
    "continuation onto the next spread is apparent.")
REPOSITORY = ("Diözesanarchiv Würzburg via Matricula Online, volume 03160 (Mechenried: Taufen, Ehen, "
              "Sterbefälle 1741-1822), marriages, frame 07_0027 (frame map record/archives/matricula_03160_frames.json)")
CITATION = "Pfarrmatrikel Mechenried, Matricula conjugatorum, pp. 105-106 (1813-1814); Matricula 03160, frame 07_0027."
WRITE = "--write" in sys.argv


def crlf_dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False).replace("\n", "\r\n").encode("utf-8")


def guard():
    no = subprocess.run([sys.executable, "tools/night_owner.py"], capture_output=True, text=True)
    out = no.stdout + no.stderr
    if "QUIET" in out:
        verdict = "QUIET"
    else:
        signs = [l.strip() for l in out.splitlines() if l.strip().startswith("- ")]
        ok = (len(signs) == 1 and "record/ data file touched" in signs[0]
              and re.search(r"newest non-derived: (\S+)\)", signs[0])
              and re.search(r"newest non-derived: (\S+)\)", signs[0]).group(1) in OWN_FILES)
        if not ok:
            raise SystemExit("REFUSED: night_owner shows a sign this session did not make:\n" + out[-900:])
        verdict = "ACTIVE on this session's own write only: " + signs[0]
    ps = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                         "scratch/_s0930c/cli_count.ps1"], capture_output=True, text=True)
    m = re.search(r"COUNT=(\d+)", ps.stdout)
    if not m or m.group(1) != "1":
        raise SystemExit("REFUSED: Claude Code CLI count is not exactly 1 (or could not be measured):\n" + ps.stdout[-600:])
    return verdict


def build():
    raw = open(RAW, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == RAW_SHA, "the capture changed since it was fetched"
    im = Image.open(io.BytesIO(raw))
    assert im.size == (2964, 2738), im.size
    s_raw = open(SRC, "rb").read()
    data = json.loads(s_raw.decode("utf-8"))
    assert crlf_dump(data) == s_raw, "sources.json no longer round-trips; refusing"
    if any(x.get("id") == REL or str(x.get("id", "")).startswith("media/396") for x in data):
        raise SystemExit("REFUSED: a media/396 source already exists")
    entry = {"id": REL, "image": REL, "thumb": THUMB, "on_server": True, "route_id": "RT0046",
             "captured": CAPTURED, "caption": CAPTION, "repository": REPOSITORY, "citation": CITATION,
             "transcription": None, "verified_against_image": None, "people": []}
    new = crlf_dump(data + [entry])
    assert new.startswith(s_raw[:-3]), "a pre-existing byte changed"
    assert json.loads(new.decode("utf-8"))[:-1] == data
    w = 400
    th = im.convert("L").resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO(); th.save(buf, "JPEG", quality=85)
    return raw, new, buf.getvalue()


if __name__ == "__main__":
    raw, new_src, thumb = build()
    print("entry:", REL, "| thumb", len(thumb), "bytes | sources.json", len(new_src), "bytes")
    if not WRITE:
        print("DRY RUN - nothing written. Re-run with --write.")
        raise SystemExit(0)
    print("guard:", guard())
    raw, new_src, thumb = build()          # rebuild after the guard, from the live file
    copies = ["scratch/matricula/03160_07_0027_RT0046.jpg",
              "deploy/main/" + REL, "deploy/share/" + REL, "snap/main/" + REL]
    for p in copies:
        if os.path.exists(p):
            raise SystemExit(f"REFUSED: {p} already exists (never overwrite)")
    for p in copies:
        with open(p, "wb") as f:
            f.write(raw)
    for base in ("deploy/main/", "deploy/share/", "snap/main/"):
        with open(base + THUMB, "wb") as f:
            f.write(thumb)
    with open("scratch/matricula/fetch_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ok": True, "volume": "03160", "frame": "07_0027",
                            "file": "scratch/matricula/03160_07_0027_RT0046.jpg", "bytes": len(raw),
                            "ts": CAPTURED, "route_id": "RT0046"}) + "\n")
    tmp = SRC + ".s0930c.tmp"
    with open(tmp, "wb") as f:
        f.write(new_src); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, SRC)
    for p in copies:
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == RAW_SHA, p
    print("WROTE", SRC, len(new_src), "bytes; media + thumbs in 3 trees; raw kept at", copies[0])
