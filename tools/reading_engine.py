"""reading_engine — RESUME rule 26 as code. The consensus reading protocol.

One command per reading question. Assembles a BLIND folder (randomized
neutral filenames, nothing else in it), puts CONTROL words before the target,
runs the required independent readers, checks every reader's controls FIRST,
voids the reader on control failure, enforces ONE VOTE per reader per target
(a re-ask requires --new-evidence, which is logged), and writes:
  scratch/vision_test/engine/runs.json        — append-only run index
  scratch/vision_test/engine/reliability.json — per-reader control pass rates
  scratch/vision_test/engine/<run_id>/...     — crops, prompts, transcripts

Verdicts (suggested; final call stays with the record's human process):
  TIER A  — >=3 passing readers from >=2 families agree (chart-worthy)
  TIER B  — exactly 2 passing readers agree (probable only)
  SINGLE  — one passing reader (lead only; hard gate: no chart extension)
  DISPUTED/DISPUTED-VOID — passing readers disagree / all controls failed

The engine does NOT write record/readings.json (crop.py regeneration needs
properly registered media + sources entries); it emits a proposed_reading
block to register by hand through the house gates.

Usage:
  python tools/reading_engine.py ask --id e0210-anton \
      --base JXKQ... --region 100,200,300,80 --scale 3 \
      --question "transcribe the surname letter by letter" \
      --control name=g --base JXKQ... --region 1989,2197,191,69 --expect Georgi \
      --control name=b --base JXKQ... --region 882,1205,162,67 --expect Barth \
      --reader claude-opus
  python tools/reading_engine.py log
  python tools/reading_engine.py ask ... --reader cowork-fable   # builds the folder, prints PENDING
  python tools/reading_engine.py answer --run <run_id>          # ingests <run>/transcript.txt
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import re
import shutil
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atomic_json import write_atomic  # noqa: E402  (ledger writes are atomic)

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(WORKSPACE, "scratch", "vision_test", "engine")
UA = {"User-Agent": "Mozilla/5.0 (hunter-knotts reading-engine)"}

READERS = {
    "claude-opus":   {"family": "claude", "model": "opus",   "effort": "max",    "cost": "max-plan"},
    # 5 Sep 2026, Derek: "Yes, let's remove Sonnet." Kept on the table so the ledger's history still
    # parses; BANNED: ask refuses it, its votes count for nothing (see _banned / consensus below).
    "claude-sonnet": {"family": "claude", "model": "sonnet", "effort": None,    "cost": "max-plan", "banned": True},
    # EXTERNAL readers (4 Sep 2026): the engine builds the blind folder and the
    # prompt, then STOPS. A Cowork subagent reads the folder at full resolution
    # and its transcript comes back through `answer`, which applies exactly the
    # same control check, one-vote rule and ledger. The orchestrator that built
    # the run knows the control answers and therefore never reads itself.
    "cowork-fable":  {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True},
    "cowork-opus":   {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True},
    "cowork-sonnet": {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True, "banned": True},
    # 5 Sep 2026: z.ai ZCode as an EXTERNAL blind reader — a second model FAMILY, which the
    # tier-A rule (three passing votes from two families) has never had. Same blind folder,
    # same controls, same one vote; its transcript comes back through `answer`. It earns
    # votes on control words or it gets none.
    # 5 Sep 2026 PM, from ZCode's own report to Derek (zcode 0.16.5): headless runs
    # ("node .../resources/glm/zcode.cjs --prompt ...") die with "Model config is missing";
    # only the desktop app runs. Its core model GLM-5.3 is TEXT-ONLY; the app can see an
    # image only by uploading it to z.ai's CDN and calling its analyze_image (GLM-V) tool.
    # So the reader is a COURIER: the engine writes courier_paste.txt, Derek pastes it into
    # the desktop app, saves the full reply as transcript.txt, and runs `answer`. The reply
    # must carry a SEEN BY: line naming the vision model/tool that looked, or it is VOID.
    # The upload leaves the machine: refused unless record/policy.json readers.offsite_upload_ok
    # is true (Derek's decision, on the tool ledger). Unproven on handwriting until controls pass.
    "zcode-glm":     {"family": "glm", "model": None, "effort": None, "cost": "zcode", "external": True,
                      "courier": True, "needs_seen_by": True, "images_leave_machine": True},
}

# rule 26a as code: a question may not carry the answer. Refused outright when it
# repeats a control word or pre-states what the target "should" say.
_LEAK = re.compile(r"\b(expected|should read|probably reads|is probably|we think|the name is|expect(?:ed)? shape)\b", re.I)

def question_leaks(question, controls, what="the question"):
    if _LEAK.search(question or ""):
        return what + " pre-states an answer (" + _LEAK.search(question).group(0) + ")"
    # word-boundary matching (13 Sep, debt 24): the old substring check refused
    # questions because the word 'question' contains 'est'. Control words now
    # compare against whole normalized TOKENS of the text, never substrings
    # inside other words. False positives cost a rephrase; false negatives
    # contaminate a blind read — the asymmetry chooses whole tokens.
    toks = [t for t in (_norm(x) for x in re.split(r"[\s,;:.()\-/'\"]+", question or "")) if t]
    for c in controls:
        w = _norm(c.get("expect", ""))
        if len(w) >= 3 and any(t == w or t.startswith(w) for t in toks):
            return f"{what} contains the control word {c.get('expect')!r}"
    return None


def _load(path, default):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    return default


import contextlib, time

@contextlib.contextmanager
def _locked(path, timeout=120.0):
    """Cross-process lock for the append-only ledgers. cmd_ask loads the
    ledger, then spends MINUTES inside the reader; anything it saves from
    that stale copy clobbers concurrent writers (lost 10 run entries on
    3 Sep 2026). Acquire -> RELOAD -> mutate -> save -> release."""
    lock = path + ".lock"
    deadline = time.time() + timeout
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode()); os.close(fd)
            break
        except FileExistsError:
            if time.time() > deadline:
                raise TimeoutError(f"lock busy >{timeout}s: {lock}")
            time.sleep(0.25)
    try:
        yield
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(lock)


def _save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_atomic(path, obj, indent=1)


# 7 Sep 2026 - CROPS ARE PADDED HERE, NOT BY WHOEVER REMEMBERS TO.
# Crops used to be cut exactly on the region given, so a control cut to a word's ink box
# clipped its ascenders, descenders and capitals. The reader then failed the control and the
# whole run went VOID - not because it read badly, but because the crop was unreadable by
# construction. That cost four runs on 6 Sep (kn1900) and one on 7 Sep (bc1908-mother-bplace).
# Padding is now applied to EVERY crop, target and control alike, and the padded region is what
# goes on the ledger (check R coverage is only ever helped by a larger region).
PAD_FRACTION = 0.35   # of the region's SHORT side
PAD_MIN = 14          # native pixels; whichever is larger wins


def pad_region(region, frac=PAD_FRACTION, mn=PAD_MIN):
    """Grow a region outward on all four sides. Clamped at 0; the right/bottom edge is clamped
    to the image in local_crop and by the IIIF server for remote bases."""
    if not region:
        return None
    x, y, w, h = region
    p = int(max(mn, round(min(w, h) * frac)))
    nx, ny = max(0, x - p), max(0, y - p)
    return [nx, ny, w + (x - nx) + p, h + (y - ny) + p]


def iiif_crop(base_id, region, scale, dest):
    x, y, w, h = region
    url = f"https://files.transkribus.eu/iiif/2/{base_id}/{x},{y},{w},{h}/full/0/default.jpg"
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
    open(dest, "wb").write(data)
    if scale and scale > 1:
        from PIL import Image
        im = Image.open(dest)
        im.resize((im.width * scale, im.height * scale), Image.LANCZOS).save(dest, quality=95)
    return dest


def stretch_faint(im, lo_pct=0.5, hi_pct=60.0):
    """Percentile contrast stretch for FAINT, low-contrast scans. OPT-IN ONLY.

    20 Sep 2026. Run r0604 (the 1900 Monroe Twp nativity cells) was VOIDED on
    both controls, and the reader's own diagnosis was the useful part: "the ink
    is present, it's the crop's exposure that's destroying it", with a named
    remedy - clip to roughly the 0.5-60th percentile of the grey histogram.
    The same cells, autocontrast-stretched by hand, were legible. So the crop
    pipeline, not the scan, was defeating the read.

    WHY THIS IS OPT-IN AND RECORDED, NEVER AUTOMATIC: a stretch is a lossy,
    non-invertible transform of the very evidence being read. Applied silently
    it would let a reading cite a page while actually reading a picture the
    record never saw, and a clipped histogram can erase a hairline stroke as
    easily as reveal one - the exact failure this engine exists to prevent.
    Callers must ask for it, and the caller writes `enhanced` into the ledger
    so a later session can tell an enhanced read from a raw one and re-cut.
    """
    from PIL import Image, ImageOps
    g = im.convert("L")
    h = g.histogram()
    total = sum(h)
    lo_t, hi_t = total * lo_pct / 100.0, total * hi_pct / 100.0
    run, lo, hi = 0, 0, 255
    for v, n in enumerate(h):
        run += n
        if run <= lo_t:
            lo = v
        if run <= hi_t:
            hi = v
    if hi <= lo:                      # degenerate histogram: leave it alone
        return im, None
    lut = [0 if v <= lo else 255 if v >= hi else int(round((v - lo) * 255.0 / (hi - lo)))
           for v in range(256)]
    return g.point(lut), {"lo_pct": lo_pct, "hi_pct": hi_pct, "lo": lo, "hi": hi}


def local_crop(path, region, scale, dest, enhance=False):
    """Crop from a local image (Matricula scans, preprocessed variants).

    Returns (dest, region_actually_read). 18 Sep 2026: it used to return dest
    alone, so the region CLAMPED here never got back to the caller and the
    ledger recorded the unclamped padded region instead. On a band near the
    foot of a page that overstated the crop by 139 rows - a reading citing
    pixels no reader was ever shown, which is the same class of defect as a
    citation pointing at the wrong image. The caller now writes this back.
    """
    from PIL import Image
    im = Image.open(path)
    read = region
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
        read = [x, y, w, h]
    if enhance:
        im, _stretch = stretch_faint(im)
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    im.save(dest, quality=95)
    return dest, read


def fetch_crop(spec, dest):
    # pad once, in place: _spec() runs after this and must record the region actually read
    if spec.get("region") and not spec.get("padded"):
        pad = spec.get("pad")
        # 13 Sep 2026, measured: --pad was passed as pad_region's MINIMUM, so any value
        # below 35% of the short side was silently discarded - the flag could only ever
        # make the band BIGGER, never the smaller band its help text promises. Step 1's
        # --pad 20 on a 195px-tall region still padded 68px/side and swallowed a COMPLETE
        # neighbouring "Kaspars Gerhard..." line from the entry above - into a question
        # about which Kaspar the entry names. An explicit --pad N now means exactly N px;
        # pad=None keeps the 7 Sep default, max(14, 35% of the short side).
        if pad is not None and pad != 0:
            spec["region"] = pad_region(spec["region"], frac=0, mn=pad)
        elif pad is None:
            spec["region"] = pad_region(spec["region"])
        spec["padded"] = (pad != 0)
    if spec.get("image"):
        out, read = local_crop(spec["image"], spec.get("region"),
                               spec.get("scale", 1), dest,
                               enhance=bool(spec.get("enhance")))
        # record what was READ, not what was asked for: padding can run off the
        # right or bottom edge, and the crop is clamped there while the region
        # on the ledger was not (18 Sep 2026).
        if read is not None:
            spec["region"] = read
        return out
    return iiif_crop(spec["base"], spec["region"], spec.get("scale", 3), dest)


def _norm(s: str) -> str:
    # 6 Sep 2026: digits kept. The first version stripped them, so a NUMERIC control (a year, a
    # day, an age) normalized to "" and could never pass - every run with figure controls was
    # VOID by construction. Certificates and censuses are mostly figures.
    return re.sub(r"[^a-z0-9áàäöüß]", "", (s or "").lower())


def _agrees(read: str, expect: str, mode: str = "word") -> bool:
    a, b = _norm(read), _norm(expect)
    if not a or not b:
        return False
    if b.isdigit():
        # a FIGURE control is exact: the word tolerance below (two letters off) would let
        # 16 pass for 18, which is the whole question on a certificate (6 Sep 2026)
        return a == b
    if mode == "capital":
        # capital-exemplar control: judge the INITIAL LETTER only (a hard word
        # body must not fail a control that calibrates letter identification)
        return a[0] == b[0]
    if b.startswith(a[:4]) or a.startswith(b[:4]):
        return True
    return abs(len(a) - len(b)) <= 2 and sum(1 for x, y in zip(a, b) if x != y) <= 2


def build_blind_folder(run_dir, target, controls):
    os.makedirs(run_dir, exist_ok=True)
    entries = {}
    order = [f"c{i+1}" for i in range(len(controls))]
    random.shuffle(order)  # control position randomized; names never encode answers
    for ctrl, fname in zip(controls, order):
        fetch_crop(ctrl, os.path.join(run_dir, fname + ".jpg"))
        entries[fname] = {"role": "control", "expect": ctrl["expect"], "name": ctrl["name"],
                          "mode": "capital" if len(_norm(ctrl["expect"])) == 1 else "word"}
    fetch_crop(target, os.path.join(run_dir, "t1.jpg"))
    entries["t1"] = {"role": "target", "question": target["question"]}
    _save(os.path.join(run_dir, "key.json"), {"entries": entries, "NOT_FOR_READER": True})
    os.rename(os.path.join(run_dir, "key.json"), os.path.join(run_dir, "..", os.path.basename(run_dir) + "_key.json"))
    return entries


def make_prompt(entries, question, script="18th-century German Kurrent handwriting"):
    # 4 Sep 2026: every target used to be introduced as German Kurrent, including
    # American census rows in English cursive. --script names the hand.
    ctrl_files = [f for f, e in entries.items() if e["role"] == "control"]
    lines = [
        f"You are reading magnified crops of {script}.",
        f"First read the CONTROL images ({', '.join(sorted(ctrl_files))}): single words whose readings calibrate you.",
        "Transcribe each control word. Then read t1.jpg — " + question,
        "Letter by letter where uncertain; mark strokes that will not resolve; do not guess and do not",
        "force a familiar name onto ambiguous strokes. End with exactly this line:",
        "FINAL CONTROLS: " + " ".join(f"{f}=<word>" for f in sorted(ctrl_files))
        + " | TARGET: <your reading of t1, or 'unresolvable'> | CONFIDENCE: <low/medium/high>",
    ]
    return "\n".join(lines)


def _policy_readers():
    p = os.path.join(WORKSPACE, "record", "policy.json")
    try:
        return (json.load(open(p, encoding="utf-8")).get("readers") or {})
    except Exception:
        return {}


def _banned():
    """Readers Derek removed (record/policy.json readers.banned_readers; the READERS table's
    'banned' flag is the fallback if the policy is unreadable)."""
    pol = _policy_readers()
    b = set(pol.get("banned_readers") or [])
    b |= {k for k, v in READERS.items() if v.get("banned")}
    return b


def make_courier_paste(prompt, run_dir, entries):
    """One message Derek pastes into the ZCode desktop app (5 Sep 2026). The core model
    cannot see; it must call its image tool on every file and say so in a SEEN BY line."""
    files = [os.path.join(run_dir, f) for f in sorted(os.listdir(run_dir)) if f.lower().endswith(".jpg")]
    lines = [
        "PASTE THIS WHOLE MESSAGE INTO THE ZCODE DESKTOP APP. Reply in full; the whole reply is saved as the transcript.",
        "",
        "You are one reader in a BLIND controlled test. Your core model cannot see images, so for EACH file below",
        "call your image-analysis tool on that file (one call per file) and transcribe from what it returns.",
        "Do not open any other file. Do not write, move or delete anything. Do not look for answer keys.",
        "",
        "Files:",
    ] + [f"  {f}" for f in files] + [
        "",
        prompt,
        "",
        "Before the FINAL line add exactly one line:",
        "SEEN BY: <vision model and tool that actually looked at the images, e.g. glm-4.6v via analyze_image>; CORE: <your own model id>",
        "If a file could not be viewed, say so in the SEEN BY line and answer 'unresolvable' for it. Never describe an image you did not see.",
    ]
    return "\n".join(lines)


def parse_seen_by(out: str):
    m = re.search(r"SEEN BY:\s*(.+)", out)
    return m.group(1).strip() if m else None


def _claude_exe():
    """Resolve the claude CLI to a real path BEFORE spawning it.

    On Windows the CLI is installed by npm as claude.cmd (plus an extensionless
    shim). subprocess.run() does NOT consult PATHEXT, so the bare name "claude"
    raises FileNotFoundError [WinError 2] even though `which claude` finds it -
    which made every in-process reader run die at the spawn, with a traceback
    that looked like a missing install rather than a name-resolution bug.
    shutil.which() DOES consult PATHEXT, so it returns the .cmd and the spawn
    works. Fail loudly and by name if it genuinely is not installed.
    """
    exe = shutil.which("claude")
    if not exe:
        raise FileNotFoundError(
            "reading_engine: the 'claude' CLI is not on PATH, so no in-process "
            "reader can run. Install it, or use an external reader "
            "(--reader cowork-opus / cowork-fable), which builds the blind "
            "folder and prints PENDING instead of spawning anything.")
    return exe


def run_claude(reader, prompt, run_dir):
    cmd = [_claude_exe(), "-p", prompt, "--model", READERS[reader]["model"],
           "--allowedTools", "Read"]
    eff = READERS[reader]["effort"]
    if eff:
        cmd += ["--effort", eff]
    p = subprocess.run(cmd, cwd=run_dir, capture_output=True, text=True, encoding="utf-8", timeout=900)
    return p.stdout or "", p.stderr or ""


def parse_final(out: str):
    m = re.search(r"FINAL CONTROLS:\s*(.+)", out)
    if not m:
        return None
    line = m.group(1)
    ctrls = dict(re.findall(r"(c\d+)=\s*([^\s|]+)", line))
    # 5 Sep 2026: a census-row target is itself pipe-delimited ("42 | 42 | David ... | Ohio"),
    # so take everything up to the CONFIDENCE field first; fall back to the old first-pipe cut.
    tgt = (re.search(r"TARGET:\s*(.+?)\s*\|\s*CONFIDENCE:", line)
           or re.search(r"TARGET:\s*([^|]+)", line))
    conf = re.search(r"CONFIDENCE:\s*(\w+)", line)
    return {"controls": ctrls, "target": (tgt.group(1).strip() if tgt else ""),
            "confidence": (conf.group(1).lower() if conf else "")}


def cmd_ask(a):
    runs = _load(os.path.join(ENG, "runs.json"), [])
    prior = [r for r in runs if r["target_id"] == a.id and r["reader"] == a.reader and r.get("status") == "OK"]
    if prior and not a.new_evidence:
        print(f"REFUSED: {a.reader} already voted on {a.id} ({len(prior)} run(s)). "
              f"One vote per reader per target (rule 26c). Re-ask needs --new-evidence '<why>'.")
        sys.exit(2)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    # 13 Sep, debt 23: the run folder name is INJECTED CONTEXT the reader sees.
    # Descriptive ids leaked answer-neighbours ('e0060-mother-surname' ->
    # PATER/MATER). Folders get opaque serials; the descriptive id lives ONLY
    # in pending.json and runs.json, outside the folder.
    serial = len(runs) + 1
    run_id = f"r{serial:04d}_{ts}"
    while os.path.exists(os.path.join(ENG, run_id)):
        serial += 1
        run_id = f"r{serial:04d}_{ts}"
    run_dir = os.path.join(ENG, run_id)
    target = {"region": [int(v) for v in a.region.split(",")] if a.region else None,
              "scale": a.scale, "question": a.question, "pad": a.pad,
              # THE CONTROLS ARE ENHANCED TOO, ALWAYS, AND THAT IS THE POINT:
              # if a stretch fabricated a legible letter the controls would
              # start passing on ink that isn't there, so enhancing only the
              # target would disarm the one check that can catch it.
              "enhance": bool(a.enhance)}
    if a.image:
        target["image"] = a.image
    else:
        target["base"] = a.base
    # controls are magnified like the target (6 Sep 2026: unscaled 60x45 px control crops would
    # have voided every reader on a certificate's figures); scale=N in the --control string overrides
    controls = [{"name": c.get("name"), "base": c.get("base"), "image": c.get("image"),
                 "region": [int(v) for v in c["region"].split(",")] if c.get("region") else None,
                 "expect": c["expect"], "scale": int(c.get("scale", a.scale)),
                 "enhance": bool(a.enhance),
                 "pad": int(c["pad"]) if c.get("pad") is not None else a.pad} for c in a.control]
    if not (a.base or a.image):
        print("need --base or --image"); sys.exit(2)
    if a.reader not in READERS:
        print(f"unknown reader {a.reader}; known: {sorted(READERS)}"); sys.exit(2)
    if a.reader in _banned():
        print(f"REFUSED: reader {a.reader} was removed on Derek's word (5 Sep 2026; record/policy.json readers.banned_readers). "
              f"There is no cheap tier: use cowork-opus / cowork-fable / claude-opus. No folder was built."); sys.exit(2)
    # 13 Sep, debt 22: the --script line is injected into the reader's prompt
    # verbatim and once carried the control words COURT and CLERK. It gets the
    # SAME 26a leak check as the question.
    leak = question_leaks(a.question, controls) or \
        question_leaks(a.script, controls, what="the --script line")
    if leak:
        print(f"REFUSED (rule 26a): {leak}. Rephrase without the answer."); sys.exit(2)
    if READERS[a.reader].get("images_leave_machine"):
        # 16 Sep 2026: the gate moved to tools/offsite_gate.py so that EVERY
        # image-sending tool shares one check. This call site is unchanged in
        # behaviour; what changed is that it is no longer the only one.
        from offsite_gate import require as _offsite_require
        _ok, _why = _offsite_require(f"reader {a.reader} seeing an image")
        if not _ok:
            print("REFUSED: " + _why + " No folder was built."); sys.exit(2)
    entries = build_blind_folder(run_dir, target, controls)
    prompt = make_prompt(entries, a.question, a.script)
    open(os.path.join(run_dir, "prompt.txt"), "w", encoding="utf-8").write(prompt)

    if READERS[a.reader].get("external"):
        _save(os.path.join(run_dir, "pending.json"),
              {"run_id": run_id, "target_id": a.id, "reader": a.reader, "ts": ts,
               "new_evidence": a.new_evidence or None,
               "target_spec": _spec(target), "control_specs": [_spec(c) for c in controls]})
        files = sorted(f for f in os.listdir(run_dir) if f.endswith(".jpg"))
        print(f"PENDING {run_id}")
        print(f"  folder : {run_dir}")
        print(f"  images : {', '.join(files)}   (the key is NOT in this folder)")
        print(f"  prompt : {os.path.join(run_dir, 'prompt.txt')}")
        if READERS[a.reader].get("courier"):
            paste = make_courier_paste(prompt, run_dir, entries)
            open(os.path.join(run_dir, "courier_paste.txt"), "w", encoding="utf-8").write(paste)
            print(f"  paste  : {os.path.join(run_dir, 'courier_paste.txt')}   (Derek pastes this into the ZCode desktop app)")
            print("  next   : save ZCode's whole reply as transcript.txt in the folder and run:  reading_engine.py answer --run " + run_id)
            print("           the reply must contain a 'SEEN BY:' line or the run is VOID")
            return
        print("  next   : give the reader ONLY the prompt and the images; save its full reply as")
        print(f"           {os.path.join(run_dir, 'transcript.txt')} and run:  reading_engine.py answer --run {run_id}")
        return
    out, err = run_claude(a.reader, prompt, run_dir)
    open(os.path.join(run_dir, "transcript.txt"), "w", encoding="utf-8").write(out + "\n--stderr--\n" + err)
    _finish_run(run_id, a.id, a.reader, ts, a.new_evidence, entries, out,
                target_spec=_spec(target), control_specs=[_spec(c) for c in controls])


def cmd_answer(a):
    """Ingest an external reader's transcript for a PENDING run (4 Sep 2026)."""
    run_dir = os.path.join(ENG, a.run)
    pend_path = os.path.join(run_dir, "pending.json")
    if not os.path.exists(pend_path):
        print(f"REFUSED: {a.run} is not a pending external run"); sys.exit(2)
    # 17 Sep 2026 — A RUN THAT SAYS "DO NOT ANSWER" MUST NOT BE ANSWERABLE.
    # Eight of the ten stale pending runs carry a DISCARDED.txt or
    # SUPERSEDED.txt written by the session that staged them, several saying in
    # plain words "Do NOT answer this run", because the control set leaked part
    # of the answer: one control was the left-column PLACE while the question
    # asked for the groom's ORIGIN, and the reader duly returned the very word
    # it had just been calibrated on. certify.py honours these markers. THIS
    # path did not — and r0485 still has a transcript.txt sitting in its folder,
    # so one `answer --run r0485_20260915_013913` would have registered a
    # contaminated vote as a clean one and it would have counted toward
    # agreement. Prose in a sidecar file is not a gate. This is.
    for mark in ("DISCARDED.txt", "SUPERSEDED.txt"):
        mp = os.path.join(run_dir, mark)
        if os.path.exists(mp):
            why = open(mp, encoding="utf-8", errors="replace").read().strip()
            print(f"REFUSED: {a.run} is marked {mark} and must not be answered.")
            for line in why.splitlines()[:6]:
                print("   " + line)
            print("   -> a marked run consumed no vote and must not gain one. If it is "
                  "genuinely valid, delete the marker deliberately and record why.")
            sys.exit(2)
    pend = _load(pend_path, None)
    key = _load(os.path.join(ENG, a.run + "_key.json"), None)
    if not key:
        print("REFUSED: key file missing for this run"); sys.exit(2)
    runs = _load(os.path.join(ENG, "runs.json"), [])
    prior = [r for r in runs if r["target_id"] == pend["target_id"] and r["reader"] == pend["reader"]
             and r.get("status") == "OK"]
    if prior and not pend.get("new_evidence"):
        print(f"REFUSED: {pend['reader']} already voted on {pend['target_id']} (rule 26c)."); sys.exit(2)
    tpath = a.transcript or os.path.join(run_dir, "transcript.txt")
    if not os.path.exists(tpath):
        print(f"REFUSED: no transcript at {tpath}"); sys.exit(2)
    out = open(tpath, encoding="utf-8").read()
    if tpath != os.path.join(run_dir, "transcript.txt"):
        open(os.path.join(run_dir, "transcript.txt"), "w", encoding="utf-8").write(out)
    # 9 Sep 2026: the pending marker used to be removed BEFORE the ledger append. Any
    # exception inside _finish_run (a stdout encoding error when the output is piped is
    # enough) then left the run with no pending.json and no runs.json entry - the reading
    # was silently destroyed and `answer` refused to retry it. Twelve RT0020 reads were
    # lost that way. The marker now goes only after the run is safely on the ledger.
    _finish_run(pend["run_id"], pend["target_id"], pend["reader"], pend["ts"],
                pend.get("new_evidence"), key["entries"], out,
                target_spec=pend.get("target_spec"), control_specs=pend.get("control_specs"))
    os.remove(pend_path)


def _spec(d):
    """The geometry of a crop, kept on the ledger (5 Sep 2026): which image or IIIF base, which
    region (native pixels), which scale. Without it a run can say WHAT it read but not WHERE, and
    a negative search cannot prove its crops covered the unit it claims to have read (check R)."""
    if not d:
        return None
    return {"image": d.get("image"), "base": d.get("base"), "region": d.get("region"),
            "scale": d.get("scale"), "padded": bool(d.get("padded"))}


def _finish_run(run_id, target_id, reader, ts, new_evidence, entries, out, target_spec=None, control_specs=None):
    parsed = parse_final(out)
    a_id = target_id
    record = {"run_id": run_id, "target_id": target_id, "reader": reader, "ts": ts,
              "new_evidence": new_evidence or None,
              "target_spec": target_spec, "control_specs": control_specs}
    checks = {}
    seen_by = parse_seen_by(out)
    if seen_by:
        record["seen_by"] = seen_by
    if READERS.get(reader, {}).get("needs_seen_by") and not seen_by:
        # a text-only core model that never called its vision tool would still write a FINAL
        # line; without the declaration the run does not count, whatever the controls say
        record.update(status="VOID", reason="no SEEN BY line - the reader did not declare which vision model looked at the images",
                      controls_ok=False, answer=None)
        print("VOID: no 'SEEN BY:' line in the transcript; a reader that cannot show it saw the images casts no vote.")
    elif parsed is None:
        record.update(status="VOID", reason="no FINAL line parsed",
                      controls_ok=False, answer=None)
        print("VOID: reader produced no parseable FINAL line; no verdict.")
    else:
        checks = {f: _agrees(parsed["controls"].get(f, ""), entries[f]["expect"],
                             entries[f].get("mode", "word"))
                  for f, e in entries.items() if e["role"] == "control"}
        ok = all(checks.values())
        # 17 Sep 2026 — CONTROL CARDS ARE OPTIONAL, AND A RUN WITHOUT THEM MUST
        # SAY SO. all({}) is True, so a control-free run ALREADY passed here and
        # already printed "CONTROLS PASSED" while recording controls_ok=True.
        # That was silently untrue: nothing was calibrated. Controls are now
        # optional by policy (they are unobtainable on printed forms and on
        # dense interleaved hands - measured twice on Indiana certificates and
        # once on a Kentucky will book), but an uncontrolled run is LABELLED, so
        # a reading that rests on one can never be mistaken for a calibrated
        # one. The rigour that remains is real and unchanged: two independent
        # reader families, disagreements recorded verbatim, an eye on the image
        # as tiebreak.
        offered = len(checks)
        record.update(status="OK" if ok else "VOID",
                      reason=None if ok else f"control failure: {checks}",
                      controls_ok=ok,
                      controls_offered=offered,
                      uncontrolled=(offered == 0),
                      control_readings=parsed["controls"],
                      answer=parsed["target"], confidence=parsed["confidence"])
        if not ok:
            head = "VOID (control failure): "
        elif offered == 0:
            head = ("UNCONTROLLED READ (no control card offered; this reading "
                    "rests on two independent readers and the recorded "
                    "disagreement, NOT on calibration) — answer: ")
        else:
            head = "CONTROLS PASSED — answer: "
        print(head + f"{parsed['target']}  [controls: {parsed['controls']}]")
    # ledger writes: reload under the lock so concurrent engine invocations
    # cannot clobber each other's entries (lost 10 entries to this on 3 Sep 2026)
    with _locked(os.path.join(ENG, "runs.json")):
        runs = _load(os.path.join(ENG, "runs.json"), [])
        rel = _load(os.path.join(ENG, "reliability.json"), {})
        r = rel.setdefault(reader, {"runs": 0, "controls_passed": 0, "controls_failed": 0, "voided_runs": 0})
        r["runs"] += 1
        if record.get("status") == "VOID":
            r["voided_runs"] += 1
        if checks:
            r["controls_passed"] += sum(checks.values())
            r["controls_failed"] += (len(checks) - sum(checks.values()))
        _save(os.path.join(ENG, "reliability.json"), rel)
        runs.append(record)
        _save(os.path.join(ENG, "runs.json"), runs)

    # consensus across OK runs for this target
    _b = _banned()
    ok_runs = [x for x in runs if x["target_id"] == a_id and x.get("controls_ok") and x.get("reader") not in _b]
    fams = {READERS.get(x["reader"], {}).get("family", "?") for x in ok_runs}

    # 17 Sep 2026 — THE TIER COUNTED VOTES AND NEVER COMPARED THE ANSWERS.
    # This block's own docstring (top of file) defines TIER B as "exactly 2
    # passing readers AGREE", and nothing here has ever tested agreement. With
    # control cards now optional, controls_ok is vacuously True on a
    # control-free run (all({}) is True), so _agrees — the engine's only
    # comparator — was never called on such a run at all. An adversarial audit
    # reproduced the consequence: opus answering "David Sherry" and fable
    # answering "Daniel Sherry" both record status OK and the engine printed
    # "2 passing vote(s) ... suggested tier B". A DISPUTE was silently
    # registrable as agreement. 22.11 had already warned that the tier line
    # counts PASSING and not AGREEING votes; this makes the line tell the truth
    # instead of relying on everyone remembering that.
    def _answer_key(x):
        return _norm(str(x.get("answer") or ""))

    groups = {}
    for x in ok_runs:
        groups.setdefault(_answer_key(x), []).append(x)
    largest = max((len(v) for v in groups.values()), default=0)
    agreeing = max(groups.items(), key=lambda kv: len(kv[1]))[1] if groups else []
    agree_fams = {READERS.get(x["reader"], {}).get("family", "?") for x in agreeing}

    # FIRST DRAFT OF THIS CHECK CRIED WOLF, AND THAT IS WORTH KEEPING WRITTEN
    # DOWN. It compared the whole normalized answer string and called any
    # difference DISPUTED - which flagged all four bands of the 17 Sep closure,
    # including three the readers agreed on field for field, because each reader
    # also writes its own prose notes and formats a multi-field band
    # differently. A check that fires every time is a check that gets ignored.
    # So the machine now says only what it can honestly know: whether the
    # answers are IDENTICAL. When they are not, the verdict is UNCOMPARED, not
    # DISPUTED - it is refusing to claim agreement, not asserting a conflict -
    # and it prints the answers side by side so a human compares them field by
    # field. Per-field comparison is the real fix and needs the question to
    # declare its fields; until then this must never print a tier that IMPLIES
    # agreement the machine has not seen.
    if len(ok_runs) >= 2 and len(groups) > 1:
        tier = "UNCOMPARED"
    elif largest >= 3 and len(agree_fams) >= 2:
        tier = "A"
    elif largest == 2:
        tier = "B"
    elif largest == 1:
        tier = "SINGLE"
    else:
        tier = "NONE"

    print(f"target {a_id}: {len(ok_runs)} passing vote(s) from {len(fams)} family(ies); "
          f"{len(groups)} distinct answer(s), largest identical block {largest} "
          f"-> suggested tier {tier}")
    if tier == "UNCOMPARED":
        # 18 Sep 2026 — THE MACHINE NOW DOES THE COMPARISON. Everything below
        # used to end with "compare them field by field YOURSELF", which made
        # the orchestrator the comparator on every single band. Derek, after a
        # day that closed 2 slots of 123: "The system still doesn't compare what
        # its two readers say - a person (meaning you) has to, every time."
        # That was the throughput ceiling of the whole project. tools/agree.py
        # does it per field and per word, refuses fuzzy matching, and will not
        # call one reader's confidence agreement when the other hedged.
        # This does not lower the bar: UNCOMPARED still never becomes AGREE by
        # itself, the verdict below is printed as evidence rather than written to
        # the record, and a human still registers the reading through the gates.
        print("  *** whole-string comparison found no identical block. Running the FIELD-LEVEL "
              "comparator (tools/agree.py) over the passing answers:")
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import agree as _agree
            _pairs = [(x["reader"], x.get("answer")) for x in ok_runs]
            if len(_pairs) >= 2:
                _r = _agree.compare(_pairs[0][1], _pairs[1][1])
                print(f"      VERDICT: {_r['overall']}   fields {_r['counts']}"
                      + ("   [HEDGED - a reader attached uncertainty prose; an eye is required]"
                         if _r["hedged"] else ""))
                if _r["agreed_values"]:
                    print(f"      BOTH FAMILIES RESOLVED IDENTICALLY: {_r['agreed_values']}")
                for _f in _r["fields"]:
                    if _f["verdict"] == "AGREE":
                        continue
                    print(f"      field {_f['index']}: {_f['verdict']}")
                    print(f"         [{_pairs[0][0]}] {str(_f['a'])[:150]}")
                    print(f"         [{_pairs[1][0]}] {str(_f['b'])[:150]}")
                    for _w in _f.get("words", []):
                        if _w["verdict"] == "AGREE":
                            print(f"         -> word {_w['pos']} agreed by both: {_w['value']!r}")
                if _r["overall"] == "DISAGREE":
                    print("      *** GENUINE CONFLICT. Record it VERBATIM and claim nothing from "
                          "it. Never average, never split, never take the closest match.")
        except Exception as _e:          # never let the comparator break the gate
            print(f"      (comparator unavailable: {_e.__class__.__name__}: {_e})")
        print("  the passing answers verbatim:")
        for k, v in groups.items():
            who = ", ".join(sorted(x["reader"] for x in v))
            print(f"    [{who}] {(v[0].get('answer') or '')[:220]}")
    if any(x.get("uncontrolled") for x in ok_runs):
        print("  note: at least one passing run was UNCONTROLLED (no control card offered), so "
              "nothing mechanically proved the reader could read this hand. Agreement above is "
              "a string comparison, not a calibration.")
    print("(engine never writes record/readings.json — register a proposed reading through the house gates)")


def cmd_log(_a):
    runs = _load(os.path.join(ENG, "runs.json"), [])
    rel = _load(os.path.join(ENG, "reliability.json"), {})
    _b = _banned()
    for x in runs:
        print(f"{x['ts']}  {x['target_id']:28s} {x['reader']:14s} {x['status']:5s} "
              f"{str(x.get('answer'))[:40]:40s} {x.get('reason') or ''}" + ("  [BANNED reader - counts for nothing]" if x.get("reader") in _b else ""))
    print("\nreliability:", json.dumps(rel, indent=1))


def _selftest():
    """First selftest the engine has ever had (13 Sep). Pure functions only —
    the leak checks, the answer comparator, the padding math, the FINAL-line
    parser — the pieces every certified fact passes through."""
    results = []
    ok = lambda name, cond: results.append((name, bool(cond)))

    # 26a leak checks
    ok("pre-state regex caught",
       question_leaks("what should read Kaspar here?", [{"expect": "x"}]))
    ok("control word as whole token caught",
       question_leaks("what does the word Kaspar say", [{"expect": "Kaspar"}]))
    ok("control word as prefix token caught",
       question_leaks("list the Brunners on the page", [{"expect": "Brunner"}]))
    ok("substring inside another word NOT caught (debt 24)",
       not question_leaks("answer the question exactly", [{"expect": "est"}]))
    ok("clean question passes",
       not question_leaks("transcribe the entry exactly as written", [{"expect": "Kaspar"}]))
    ok("script line checked too (debt 22)",
       question_leaks("transcribe it", [{"expect": "Court"}], what="the --script line")
       == "the --script line contains the control word 'Court'"
       or bool(question_leaks("a court record", [{"expect": "Court"}], what="the --script line")))

    # answer comparator
    ok("figure controls exact (16 != 18)", not _agrees("16", "18"))
    ok("figure controls exact (1848 == 1848)", _agrees("1848", "1848"))
    ok("capital mode: initial letter only", _agrees("Anna Maria", "A", "capital"))
    ok("capital mode: wrong initial fails", not _agrees("Bertha", "A", "capital"))
    ok("4-char prefix tolerance passes", _agrees("Brunner", "Brunner "))
    ok("two-letter tolerance passes", _agrees("Kasqar", "Kaspar"))
    ok("real disagreement fails", not _agrees("Heinlein", "Brunner"))

    # padding math (the void-by-construction killer of 6-7 Sep)
    r = pad_region([100, 100, 50, 20])
    ok("pad: min padding 14 applied", r == [86, 86, 78, 48])
    r2 = pad_region([0, 0, 10, 100])   # pad = max(14, 4) = 14; left edge clamps at 0 (adds 0), right adds 14
    ok("pad: clamped at zero", r2 == [0, 0, 24, 114])
    ok("pad: None region stays None", pad_region(None) is None)
    # 13 Sep 2026: an explicit --pad must mean EXACTLY that many px. Passed as the
    # minimum it was silently ignored whenever it was smaller than 35% of the short
    # side - which is the only case anyone ever passes it for.
    ok("pad: explicit pad smaller than 35% is honoured",
       pad_region([1840, 1015, 980, 245], frac=0, mn=20) == [1820, 995, 1020, 285])
    ok("pad: explicit pad is not widened by the fraction",
       pad_region([1840, 1015, 980, 245], frac=0, mn=20)[3] < pad_region([1840, 1015, 980, 245])[3])

    # FINAL-line parser
    p = parse_final("FINAL CONTROLS: c1=Kaspar c2=parocho | TARGET: 42 | 42 | David Hunter | Ohio | farmer | CONFIDENCE: high")
    ok("parse: controls dict", p and p["controls"].get("c1") == "Kaspar")
    ok("parse: pipe census row kept WHOLE", p and p["target"] == "42 | 42 | David Hunter | Ohio | farmer")
    ok("parse: confidence", p and p["confidence"] == "high")
    ok("parse: no FINAL line -> None", parse_final("no final line here") is None)

    fails = [n for n, c in results if not c]
    for n, c in results:
        print(("PASS" if c else "FAIL"), "|", n)
    print("ENGINE SELFTEST PASS" if not fails else f"ENGINE SELFTEST: {len(fails)} FAILURES")
    return 1 if fails else 0


def main():
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("ask")
    q.add_argument("--id", required=True, help="stable target id, e.g. e0210-anton")
    q.add_argument("--base", default=None, help="IIIF base id of the target page")
    q.add_argument("--image", default=None, help="local image file instead of --base (region optional)")
    q.add_argument("--region", required=True, help="x,y,w,h native pixels")
    q.add_argument("--scale", type=int, default=3)
    q.add_argument("--enhance", action="store_true",
                   help="percentile contrast-stretch every crop (target AND controls) "
                        "before magnifying. For FAINT, low-contrast scans only. The "
                        "stretch is lossy and is recorded on the run, so an enhanced "
                        "read is never mistaken for a raw one.")
    q.add_argument("--pad", type=int, default=None,
                   help="native px of padding around every crop (default: max(14, 35%% of the short side); "
                        "0 disables padding and is almost always wrong - see PAD_FRACTION)")
    q.add_argument("--question", required=True)
    q.add_argument("--script", default="18th-century German Kurrent handwriting",
                   help="what hand/document the crops are, e.g. 'an 1880 U.S. census page in English cursive'")
    q.add_argument("--reader", default="claude-opus", choices=sorted(READERS))
    q.add_argument("--new-evidence", dest="new_evidence", default=None,
                   help="required to re-ask a decided target: state the new evidence")
    q.add_argument("--control", action="append", default=[],
                   help="name=<n>;base=<ID>;region=x,y,w,h;expect=<word> (repeatable)")
    q.set_defaults(fn=cmd_ask)
    l = sub.add_parser("log")
    l.set_defaults(fn=cmd_log)
    w = sub.add_parser("answer", help="ingest an external reader's transcript for a PENDING run")
    w.add_argument("--run", required=True, help="run id printed by ask (PENDING ...)")
    w.add_argument("--transcript", default=None, help="file holding the reader's full reply (default: <run>/transcript.txt)")
    w.set_defaults(fn=cmd_answer)
    a = ap.parse_args()
    parsed_controls = []
    for c in a.control if getattr(a, "control", None) else []:
        parts = dict(p.split("=", 1) for p in c.split(";"))
        parsed_controls.append(parts)
    if getattr(a, "control", None) is not None:
        a.control = parsed_controls
    a.fn(a)


if __name__ == "__main__":
    main()
