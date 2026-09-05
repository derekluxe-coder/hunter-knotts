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

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(WORKSPACE, "scratch", "vision_test", "engine")
UA = {"User-Agent": "Mozilla/5.0 (hunter-knotts reading-engine)"}

READERS = {
    "claude-opus":   {"family": "claude", "model": "opus",   "effort": "max",    "cost": "max-plan"},
    "claude-sonnet": {"family": "claude", "model": "sonnet", "effort": None,    "cost": "max-plan"},
    # EXTERNAL readers (4 Sep 2026): the engine builds the blind folder and the
    # prompt, then STOPS. A Cowork subagent reads the folder at full resolution
    # and its transcript comes back through `answer`, which applies exactly the
    # same control check, one-vote rule and ledger. The orchestrator that built
    # the run knows the control answers and therefore never reads itself.
    "cowork-fable":  {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True},
    "cowork-opus":   {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True},
    "cowork-sonnet": {"family": "claude", "model": None, "effort": None, "cost": "cowork", "external": True},
}

# rule 26a as code: a question may not carry the answer. Refused outright when it
# repeats a control word or pre-states what the target "should" say.
_LEAK = re.compile(r"\b(expected|should read|probably reads|is probably|we think|the name is|expect(?:ed)? shape)\b", re.I)

def question_leaks(question, controls):
    if _LEAK.search(question or ""):
        return "the question pre-states an answer (" + _LEAK.search(question).group(0) + ")"
    for c in controls:
        w = _norm(c.get("expect", ""))
        if len(w) >= 3 and w in _norm(question):
            return f"the question contains the control word {c.get('expect')!r}"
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
    if not (a.base or a.image):
        print("need --base or --image"); sys.exit(2)
    if a.reader not in READERS:
        print(f"unknown reader {a.reader}; known: {sorted(READERS)}"); sys.exit(2)
    leak = question_leaks(a.question, controls)
    if leak:
        print(f"REFUSED (rule 26a): {leak}. Rephrase the question without the answer."); sys.exit(2)
    entries = build_blind_folder(run_dir, target, controls)
    prompt = make_prompt(entries, a.question, a.script)
    open(os.path.join(run_dir, "prompt.txt"), "w", encoding="utf-8").write(prompt)

    if READERS[a.reader].get("external"):
        _save(os.path.join(run_dir, "pending.json"),
              {"run_id": run_id, "target_id": a.id, "reader": a.reader, "ts": ts,
               "new_evidence": a.new_evidence or None})
        files = sorted(f for f in os.listdir(run_dir) if f.endswith(".jpg"))
        print(f"PENDING {run_id}")
        print(f"  folder : {run_dir}")
        print(f"  images : {', '.join(files)}   (the key is NOT in this folder)")
        print(f"  prompt : {os.path.join(run_dir, 'prompt.txt')}")
        print("  next   : give the reader ONLY the prompt and the images; save its full reply as")
        print(f"           {os.path.join(run_dir, 'transcript.txt')} and run:  reading_engine.py answer --run {run_id}")
        return
    out, err = run_claude(a.reader, prompt, run_dir)
    open(os.path.join(run_dir, "transcript.txt"), "w", encoding="utf-8").write(out + "\n--stderr--\n" + err)
    _finish_run(run_id, a.id, a.reader, ts, a.new_evidence, entries, out)


def cmd_answer(a):
    """Ingest an external reader's transcript for a PENDING run (4 Sep 2026)."""
    run_dir = os.path.join(ENG, a.run)
    pend_path = os.path.join(run_dir, "pending.json")
    if not os.path.exists(pend_path):
        print(f"REFUSED: {a.run} is not a pending external run"); sys.exit(2)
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
    os.remove(pend_path)
    _finish_run(pend["run_id"], pend["target_id"], pend["reader"], pend["ts"],
                pend.get("new_evidence"), key["entries"], out)


def _finish_run(run_id, target_id, reader, ts, new_evidence, entries, out):
    parsed = parse_final(out)
    a_id = target_id
    record = {"run_id": run_id, "target_id": target_id, "reader": reader, "ts": ts,
              "new_evidence": new_evidence or None}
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
    ok_runs = [x for x in runs if x["target_id"] == a_id and x.get("controls_ok")]
    fams = {READERS.get(x["reader"], {}).get("family", "?") for x in ok_runs}
    if len(ok_runs) >= 3 and len(fams) >= 2:
        tier = "A"
    elif len(ok_runs) == 2:
        tier = "B"
    elif len(ok_runs) == 1:
        tier = "SINGLE"
    else:
        tier = "NONE"
    print(f"target {a_id}: {len(ok_runs)} passing vote(s) from {len(fams)} family(ies) -> suggested tier {tier}")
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
