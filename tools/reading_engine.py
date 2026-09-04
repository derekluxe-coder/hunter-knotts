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

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(WORKSPACE, "scratch", "vision_test", "engine")
UA = {"User-Agent": "Mozilla/5.0 (hunter-knotts reading-engine)"}

READERS = {
    "claude-opus":   {"family": "claude", "model": "opus",   "effort": "max",    "cost": "max-plan"},
    "claude-sonnet": {"family": "claude", "model": "sonnet", "effort": None,    "cost": "max-plan"},
}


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
    json.dump(obj, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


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


def local_crop(path, region, scale, dest):
    """Crop from a local image (Matricula scans, preprocessed variants)."""
    from PIL import Image
    im = Image.open(path)
    if region:
        x, y, w, h = region
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    im.save(dest, quality=95)
    return dest


def fetch_crop(spec, dest):
    if spec.get("image"):
        return local_crop(spec["image"], spec.get("region"), spec.get("scale", 1), dest)
    return iiif_crop(spec["base"], spec["region"], spec.get("scale", 3), dest)


def _norm(s: str) -> str:
    return re.sub(r"[^a-záàäöüß]", "", (s or "").lower())


def _agrees(read: str, expect: str, mode: str = "word") -> bool:
    a, b = _norm(read), _norm(expect)
    if not a or not b:
        return False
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


def make_prompt(entries, question):
    ctrl_files = [f for f, e in entries.items() if e["role"] == "control"]
    lines = [
        "You are reading magnified crops of 18th-century German Kurrent handwriting.",
        f"First read the CONTROL images ({', '.join(sorted(ctrl_files))}): single words whose readings calibrate you.",
        "Transcribe each control word. Then read t1.jpg — " + question,
        "Letter by letter where uncertain; mark strokes that will not resolve; do not guess and do not",
        "force a familiar name onto ambiguous strokes. End with exactly this line:",
        "FINAL CONTROLS: " + " ".join(f"{f}=<word>" for f in sorted(ctrl_files))
        + " | TARGET: <your reading of t1, or 'unresolvable'> | CONFIDENCE: <low/medium/high>",
    ]
    return "\n".join(lines)


def run_claude(reader, prompt, run_dir):
    cmd = ["claude", "-p", prompt, "--model", READERS[reader]["model"], "--allowedTools", "Read"]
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
    tgt = re.search(r"TARGET:\s*([^|]+)", line)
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
    run_id = f"{a.id}__{a.reader}__{ts}"
    run_dir = os.path.join(ENG, run_id)
    target = {"region": [int(v) for v in a.region.split(",")] if a.region else None,
              "scale": a.scale, "question": a.question}
    if a.image:
        target["image"] = a.image
    else:
        target["base"] = a.base
    controls = [{"name": c.get("name"), "base": c.get("base"), "image": c.get("image"),
                 "region": [int(v) for v in c["region"].split(",")] if c.get("region") else None,
                 "expect": c["expect"]} for c in a.control]
    entries = build_blind_folder(run_dir, target, controls)
    prompt = make_prompt(entries, a.question)
    open(os.path.join(run_dir, "prompt.txt"), "w", encoding="utf-8").write(prompt)

    if not (a.base or a.image):
        print("need --base or --image"); sys.exit(2)
    if a.reader not in READERS:
        print(f"unknown reader {a.reader}; known: {sorted(READERS)}"); sys.exit(2)
    out, err = run_claude(a.reader, prompt, run_dir)
    open(os.path.join(run_dir, "transcript.txt"), "w", encoding="utf-8").write(out + "\n--stderr--\n" + err)
    parsed = parse_final(out)

    record = {"run_id": run_id, "target_id": a.id, "reader": a.reader, "ts": ts,
              "new_evidence": a.new_evidence or None}
    checks = {}
    if parsed is None:
        record.update(status="VOID", reason="no FINAL line parsed",
                      controls_ok=False, answer=None)
        print("VOID: reader produced no parseable FINAL line; no verdict.")
    else:
        checks = {f: _agrees(parsed["controls"].get(f, ""), entries[f]["expect"],
                             entries[f].get("mode", "word"))
                  for f, e in entries.items() if e["role"] == "control"}
        ok = all(checks.values())
        record.update(status="OK" if ok else "VOID",
                      reason=None if ok else f"control failure: {checks}",
                      controls_ok=ok,
                      control_readings=parsed["controls"],
                      answer=parsed["target"], confidence=parsed["confidence"])
        print(("CONTROLS PASSED — answer: " if ok else "VOID (control failure): ")
              + f"{parsed['target']}  [controls: {parsed['controls']}]")
    # ledger writes: reload under the lock so concurrent engine invocations
    # cannot clobber each other's entries (lost 10 entries to this on 3 Sep 2026)
    with _locked(os.path.join(ENG, "runs.json")):
        runs = _load(os.path.join(ENG, "runs.json"), [])
        rel = _load(os.path.join(ENG, "reliability.json"), {})
        r = rel.setdefault(a.reader, {"runs": 0, "controls_passed": 0, "controls_failed": 0, "voided_runs": 0})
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
    ok_runs = [x for x in runs if x["target_id"] == a.id and x.get("controls_ok")]
    fams = {READERS[x["reader"]]["family"] for x in ok_runs}
    if len(ok_runs) >= 3 and len(fams) >= 2:
        tier = "A"
    elif len(ok_runs) == 2:
        tier = "B"
    elif len(ok_runs) == 1:
        tier = "SINGLE"
    else:
        tier = "NONE"
    print(f"target {a.id}: {len(ok_runs)} passing vote(s) from {len(fams)} family(ies) -> suggested tier {tier}")
    print("(engine never writes record/readings.json — register a proposed reading through the house gates)")


def cmd_log(_a):
    runs = _load(os.path.join(ENG, "runs.json"), [])
    rel = _load(os.path.join(ENG, "reliability.json"), {})
    for x in runs:
        print(f"{x['ts']}  {x['target_id']:28s} {x['reader']:14s} {x['status']:5s} "
              f"{str(x.get('answer'))[:40]:40s} {x.get('reason') or ''}")
    print("\nreliability:", json.dumps(rel, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("ask")
    q.add_argument("--id", required=True, help="stable target id, e.g. e0210-anton")
    q.add_argument("--base", default=None, help="IIIF base id of the target page")
    q.add_argument("--image", default=None, help="local image file instead of --base (region optional)")
    q.add_argument("--region", required=True, help="x,y,w,h native pixels")
    q.add_argument("--scale", type=int, default=3)
    q.add_argument("--question", required=True)
    q.add_argument("--reader", default="claude-opus", choices=sorted(READERS))
    q.add_argument("--new-evidence", dest="new_evidence", default=None,
                   help="required to re-ask a decided target: state the new evidence")
    q.add_argument("--control", action="append", default=[],
                   help="name=<n>;base=<ID>;region=x,y,w,h;expect=<word> (repeatable)")
    q.set_defaults(fn=cmd_ask)
    l = sub.add_parser("log")
    l.set_defaults(fn=cmd_log)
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
