"""tray_reconcile — machine-computed list of engine readings still unfiled.

Read-only over record/. Answers ONE question per OK engine target:
does the record already carry the artifact of this reading (a reading_id,
a ledger upgrade, a source, an event citation, a conflict update)?

Verdicts:
  FILED   - target id (or its run ids) appears in record/ artifacts
  UNFILED - OK runs exist, no record artifact mentions the target or its runs
Evidence for every verdict is the literal file:field hits.

Output: scratch/tray_reconciliation.json + a printed table.
"""
import json, os, re, sys

ROOT = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")

runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
targets = {}   # target_id -> [run_id,...]  (OK runs only)
for r in runs:
    if str(r.get("status")).upper() == "OK":
        targets.setdefault(r["target_id"], []).append(r["run_id"])

RECORD_FILES = ["readings.json", "events.json", "sources.json", "conflicts.json",
                "verification_ledger.json", "persons.json", "persons_joined.json",
                "log.md", "RESUME.md"]
blobs = {}
for f in RECORD_FILES:
    p = os.path.join(ROOT, "record", f)
    if os.path.exists(p):
        blobs[f] = open(p, encoding="utf-8", errors="replace").read()

# scratch registration scripts show what past batches filed
reg_blob = ""
for f in sorted(os.listdir(os.path.join(ROOT, "scratch"))):
    if re.match(r"register_.*\.py$", f) or "batch" in f.lower():
        reg_blob += open(os.path.join(ROOT, "scratch", f), encoding="utf-8", errors="replace").read()
blobs["(scratch register/batch scripts)"] = reg_blob

audit_jobs = {}
aj = os.path.join(ENG, "audit_jobs.json")
if os.path.exists(aj):
    for j in json.load(open(aj, encoding="utf-8")):
        audit_jobs[j.get("id", "")] = j.get("image", "")

def media_refs(target_id):
    """media/NNN ids named in the target's run folders (prompt/transcript)."""
    refs = set()
    for run_id in targets[target_id]:
        d = os.path.join(ENG, run_id)
        if not os.path.isdir(d):
            continue
        for fn in ("prompt.txt", "transcript.txt"):
            p = os.path.join(d, fn)
            if os.path.exists(p):
                txt = open(p, encoding="utf-8", errors="replace").read()
                refs |= set(re.findall(r"media/\d+[A-Za-z0-9_.]*", txt))
    return sorted(refs)

out, unfiled = [], []
for tid in sorted(targets):
    hits = []
    for fname, blob in blobs.items():
        if tid in blob:
            hits.append(fname)
        else:
            for run_id in targets[tid]:
                if run_id in blob:
                    hits.append(f"{fname}:{run_id[:40]}")
                    break
    # a target is FILED if any record artifact (not scratch scripts alone) names it
    record_hits = [h for h in hits if not h.startswith("(scratch")]
    verdict = "FILED" if record_hits else ("FILED(scratch-only)" if hits else "UNFILED")
    entry = {"target": tid, "ok_runs": targets[tid], "verdict": verdict,
             "evidence": hits, "media_named_in_runs": media_refs(tid),
             "audit_job_image": audit_jobs.get(tid, "")}
    out.append(entry)
    if verdict == "UNFILED":
        unfiled.append(entry)

dst = os.path.join(ROOT, "scratch", "tray_reconciliation.json")
json.dump({"ok_targets": len(out), "unfiled": len(unfiled), "targets": out},
          open(dst, "w", encoding="utf-8"), indent=1)
print(f"OK targets: {len(out)}   UNFILED: {len(unfiled)}   -> {dst}\n")
for e in out:
    mark = "**UNFILED**" if e["verdict"] == "UNFILED" else e["verdict"]
    print(f"{mark:18} {e['target']:42} runs={len(e['ok_runs'])} media={','.join(e['media_named_in_runs']) or '-'}")
    if e["verdict"] == "UNFILED":
        print(f"{'':18} evidence: {e['evidence'] or 'no record file mentions target or runs'}")
