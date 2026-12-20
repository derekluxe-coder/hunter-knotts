"""Skeptic probe: does a 200 reply get lost when --out's parent dir is missing?

Isolated: JOURNAL is redirected into a scratch sandbox, call_api is stubbed, so
no money is spent and the real scratch/ow_jobs.jsonl is not touched.
"""
import json
import sys
import types
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import ow_reader as ow  # noqa: E402

tmp = ROOT / "scratch" / "_skeptic_ow" / ("probe_" + uuid.uuid4().hex[:8])
tmp.mkdir(parents=True)
ow.JOURNAL = tmp / "jail" / "ow_jobs.jsonl"          # sandboxed ledger

img = tmp / "crop.png"
img.write_bytes(bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806"
    "0000001f15c4890000000a4944415478da63000100000500010d"
    "0a2db40000000049454e44ae426082"))

ow.offsite_upload_allowed = lambda *a, **k: True
ow.secret = lambda name: "FAKE-KEY"


def fake_call_api(body, key):
    payload = {"model": ow.MODEL_ID,
               "choices": [{"message": {"content": "Anna Margaretha Knoth"},
                            "finish_reason": "stop"}],
               "usage": {"prompt_tokens": 100, "completion_tokens": 7,
                         "estimated_cost": 0.00046}}
    return 200, payload, json.dumps(payload)


ow.call_api = fake_call_api

outpath = tmp / "run" / "transcript.txt"      # run/ does NOT exist
print("parent exists before:", outpath.parent.exists())

a = types.SimpleNamespace(image=[str(img)], prompt_file=None, mode="word",
                          question=None, purpose="draft", script=None,
                          out=str(outpath), require_regex=None, dry_run=False)
try:
    print("RETURN CODE:", ow.cmd_read(a))
except BaseException as e:
    print("RAISED:", type(e).__name__, e)

print("out file exists after:", outpath.exists())
print("--- journal rows ---")
for line in ow.JOURNAL.read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    print({k: r.get(k) for k in
           ("ok", "cost_usd", "out", "http_status", "refusal")})
rows = ow.load_journal()
print("status rollup: %d call(s), %d saved"
      % (len(rows), sum(1 for r in rows if r.get("ok"))))
print("reply text recoverable from disk?",
      any(p.is_file() and "Knoth" in p.read_text(errors="ignore")
          for p in tmp.rglob("*") if p.suffix in (".txt", ".json", ".jsonl")))
