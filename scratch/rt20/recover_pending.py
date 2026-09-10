# recover_pending.py - rebuild pending.json for RT0020 runs whose marker was consumed by
# the pre-fix `answer` (it removed pending.json BEFORE the ledger append, so any exception
# in _finish_run destroyed the run).  The _key.json and transcript.txt both survive, and
# the target/control specs are exactly what ask_rt20.py passed, with --pad 0, so the run
# can be reconstituted faithfully rather than re-read.
import json, os, re

ROOT = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")
IMG = lambda n: "scratch/jess_pr_HI_img%03d.jpg" % n

CONTROL_SPECS = [
    {"image": IMG(330), "base": None, "region": [3395, 410, 340, 145], "scale": 3, "padded": False},
    {"image": IMG(330), "base": None, "region": [3215, 1580, 375, 140], "scale": 3, "padded": False},
    {"image": IMG(493), "base": None, "region": [930, 712, 270, 115], "scale": 3, "padded": False},
]

TARGET_SPECS = {
    "nh1854-h575-heading":       {"image": IMG(330), "region": [2400, 140, 1900, 270]},
    "nh1854-h575-hunter-debits": {"image": IMG(330), "region": [2500, 900, 1600, 610]},
    "nh1854-h576-balance":       {"image": IMG(331), "region": [330, 660, 2050, 250]},
    "nh1854-h576-certificate":   {"image": IMG(331), "region": [320, 950, 2100, 560]},
    "nh1855-i237-heading":       {"image": IMG(492), "region": [2660, 840, 2250, 260]},
    "nh1855-i237-distribution":  {"image": IMG(492), "region": [2660, 2290, 1560, 930]},
    "nh1855-i238-certificate":   {"image": IMG(493), "region": [320, 835, 2100, 440]},
}

runs_on_ledger = set()
for r in json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8")):
    runs_on_ledger.add(r["run_id"])

wanted = [l.strip() for l in open(os.path.join(ROOT, "scratch", "rt20", "runs.txt"),
                                  encoding="utf-8") if l.strip()]
wanted = sorted(set(wanted))

made = []
for run_id in wanted:
    d = os.path.join(ENG, run_id)
    if run_id in runs_on_ledger:
        print("on ledger already :", run_id); continue
    if os.path.exists(os.path.join(d, "pending.json")):
        print("still pending     :", run_id); continue
    if not os.path.exists(os.path.join(d, "transcript.txt")):
        print("NO TRANSCRIPT     :", run_id); continue
    m = re.match(r"^(.*)__(cowork-[a-z]+)__(\d{8}_\d{6})$", run_id)
    target_id, reader, ts = m.group(1), m.group(2), m.group(3)
    tspec = dict(TARGET_SPECS[target_id])
    pend = {
        "run_id": run_id, "target_id": target_id, "reader": reader, "ts": ts,
        "new_evidence": None,
        "target_spec": {"image": tspec["image"], "base": None,
                        "region": tspec["region"], "scale": 2, "padded": False},
        "control_specs": CONTROL_SPECS,
    }
    json.dump(pend, open(os.path.join(d, "pending.json"), "w", encoding="utf-8"), indent=1)
    made.append(run_id)
    print("REBUILT pending   :", run_id)

print("\nrebuilt %d pending markers" % len(made))
