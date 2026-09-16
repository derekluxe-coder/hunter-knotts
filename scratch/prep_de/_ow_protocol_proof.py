"""Prove the engine's controls-first protocol survives the open-weights API.

THE QUESTION THIS ANSWERS. reading_engine's protocol names its images c1, c2,
t1 and demands the reply end with
    FINAL CONTROLS: c1=<word> c2=<word> | TARGET: <...> | CONFIDENCE: <...>
A Claude reader in a blind folder learns that mapping from the FILENAMES it
passes to Read. Over an HTTP API there are no filenames -- the model gets a
list of anonymous images. If it cannot bind a label to an image, its control
answers are assigned by luck, and certify.py would be scoring a coin flip while
printing a confident PASS.

So this is tested, not assumed, and it is tested with SYNTHETIC images of known
words: record/policy.json readers.offsite_upload_ok is false, so no pixel of
Derek's record may leave the machine to answer a plumbing question.

The prompt is built by reading_engine.make_prompt and the reply is parsed by
reading_engine.parse_final and scored by reading_engine._agrees -- the
project's own machinery, not a local imitation of it.
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import ow_reader                                    # noqa: E402
import reading_engine as RE                         # noqa: E402

OUT = ROOT / "scratch" / "ow_protoproof"
OUT.mkdir(parents=True, exist_ok=True)

# Known answers. Deliberately NOT words from the record: this proves the
# PROTOCOL, and a protocol test that used real control words would be putting
# record ink through a lane the policy has not cleared.
WORDS = {"c1": "Mirabeau", "c2": "Dornhelm", "t1": "Wexelburg"}


def render(word, path):
    img = Image.new("RGB", (560, 160), "white")
    ImageDraw.Draw(img).text((30, 60), word, fill="black")
    img.resize((1680, 480), Image.LANCZOS).save(path)


paths = []
for name in ("c1", "c2", "t1"):
    p = OUT / f"{name}.png"
    render(WORDS[name], p)
    paths.append(p)

entries = {
    "c1": {"role": "control", "expect": WORDS["c1"], "name": "synthetic", "mode": "word"},
    "c2": {"role": "control", "expect": WORDS["c2"], "name": "synthetic", "mode": "word"},
    "t1": {"role": "target", "question": "what single word is written?"},
}
prompt = RE.make_prompt(entries, "what single word is written?",
                        script="plain rendered lettering")

print("=== the engine's own prompt, verbatim ===")
print(prompt)
print()

key = ow_reader.secret("DEEPINFRA_API_KEY")
if not key:
    sys.exit("REFUSE: lane is dry (no DEEPINFRA_API_KEY)")

spent = ow_reader.spend_last_24h()
if spent + ow_reader.MAX_ITEM_USD > ow_reader.DAILY_USD_CAP:
    sys.exit(f"REFUSE: daily cap (${spent:.4f}/${ow_reader.DAILY_USD_CAP:.2f})")

body = ow_reader.build_request(prompt, paths)
status, payload, raw = ow_reader.call_api(body, key)
reply, usage, finish = ow_reader.extract(payload or {})
cost, src = ow_reader.cost_of(usage)
swap, answered = ow_reader.model_check(payload or {})
bad = swap or ow_reader.reply_is_unusable(reply, status, r"FINAL CONTROLS:", finish)

ow_reader.append_journal({
    "ts": ow_reader._now(), "tool": "ow_reader", "purpose": "protocol-proof",
    "requested_model": ow_reader.MODEL_ID, "answered_by": answered,
    "endpoint": ow_reader.BASE_URL,
    "images": [{"path": str(p), "bytes": p.stat().st_size,
                "sha1": ow_reader.sha1_bytes(p.read_bytes()), "synthetic": True}
               for p in paths],
    "prompt_sha1": ow_reader.sha1_bytes(prompt.encode("utf-8")),
    "http_status": status, "finish_reason": finish,
    "tokens": {"prompt": usage.get("prompt_tokens"),
               "completion": usage.get("completion_tokens"),
               "total": usage.get("total_tokens")},
    "cost_usd": cost, "cost_source": src,
    "ok": bad is None, "refusal": bad, "out": None,
})

print("=== reply ===")
print(reply)
print()
print(f"answered by : {answered}")
print(f"http {status}  finish {finish}  cost "
      + (f"${cost:.6f} ({src})" if cost is not None else f"UNKNOWN ({src})"))

if bad:
    print(f"\nPROTOCOL PROOF REFUSED: {bad}")
    sys.exit(1)

parsed = RE.parse_final(reply)
print(f"\nparse_final -> {parsed}")
if not parsed:
    print("PROTOCOL PROOF FAIL: no FINAL CONTROLS line the engine can parse.")
    sys.exit(1)

ok = True
for cname in ("c1", "c2"):
    read = parsed["controls"].get(cname, "")
    agree = RE._agrees(read, WORDS[cname], "word")
    ok = ok and agree
    print(f"  {cname}: read {read!r:14} expect {WORDS[cname]!r:12} "
          f"-> {'AGREE' if agree else 'DISAGREE'}")
tgt_ok = RE._agrees(parsed["target"], WORDS["t1"], "word")
print(f"  t1: read {parsed['target']!r} expect {WORDS['t1']!r} "
      f"-> {'AGREE' if tgt_ok else 'DISAGREE'}")

print()
if ok:
    print("PROTOCOL PROOF PASS - the labels BIND: both controls came back on "
          "the right image, and parse_final read them straight out.")
else:
    print("PROTOCOL PROOF FAIL - the model could not bind labels to images. "
          "certify.py would be scoring a coin flip through this lane.")
sys.exit(0 if ok else 1)
