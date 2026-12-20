"""Throwaway skeptic probe: does a billed call always leave a journal line?

Stubs call_api so NOTHING is spent. Deletes nothing outside scratch/_skeptic_ow/.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ow_reader as ow  # noqa: E402

tmp = ROOT / "scratch" / "_skeptic_ow"
tmp.mkdir(parents=True, exist_ok=True)
ow.JOURNAL = tmp / "journal.jsonl"
if ow.JOURNAL.exists():
    ow.JOURNAL.unlink()

from PIL import Image  # noqa: E402
img = tmp / "t1.png"
Image.new("RGB", (40, 20), "white").save(img)

BILLED = {"calls": 0}


def fake_call_api(body, key):
    BILLED["calls"] += 1            # <-- DeepInfra has billed by this point
    return 200, {"model": ow.MODEL_ID,
                 "choices": [{"message": {"content": "Hunterknotts\n"
                                          "FINAL CONTROLS: c1=Ibidem"},
                              "finish_reason": "stop"}],
                 "usage": {"estimated_cost": 0.0021}}, "raw body"


ow.call_api = fake_call_api
ow.offsite_upload_allowed = lambda readers=None: True
ow.secret = lambda n: "dummy-key"


class A:
    pass


def run(label, require_regex, payload=None):
    a = A()
    a.image = [str(img)]
    a.purpose = "draft"
    a.script = None
    a.prompt_file = None
    a.mode = "word"
    a.question = None
    a.out = str(tmp / "reply.txt")
    a.dry_run = False
    a.require_regex = require_regex
    before = BILLED["calls"]
    print(f"\n=== {label} ===")
    try:
        rc = ow.cmd_read(a)
        print("RETURN CODE:", rc)
    except BaseException as e:            # noqa: BLE001
        print("EXCEPTION ESCAPED cmd_read:", type(e).__name__, e)
    lines = (len(ow.JOURNAL.read_text(encoding="utf-8").splitlines())
             if ow.JOURNAL.exists() else 0)
    print("billed calls this run :", BILLED["calls"] - before)
    print("journal lines total   :", lines)
    print("spend_last_24h sees   :", ow.spend_last_24h())
    print(".FAILED written       :", Path(str(a.out) + ".FAILED").exists())
    print("reply.txt written     :", Path(a.out).exists())


run("A. caller typo: unbalanced group in --require-regex",
    "FINAL CONTROLS: (c1")
run("B. control: valid regex", r"FINAL CONTROLS:")
