"""Skeptic probe: is the Z.ai clause of fenced_yard_check proven by selftest?

Spends nothing (selftest makes no calls). Touches no file outside scratch/.
"""
import io
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import ow_reader as ow  # noqa: E402

LINE = "ALLOWED once policy.json names the lane"


def run(label):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = ow.selftest()
    txt = buf.getvalue()
    hit = [l for l in txt.splitlines() if LINE in l]
    print(f"--- {label}")
    print(f"    exit={rc}  fails={len(re.findall(r'^  FAIL', txt, re.M))}")
    print(f"    the check in question: {hit[0].strip() if hit else '(missing)'}")
    print(f"    routing_is_zai() -> {ow.routing_is_zai()}")
    return rc


# 1. live routing (whatever this machine is on)
run("as shipped, live routing")

# 2. pretend the session IS Z.ai-routed
ow.routing_is_zai = lambda: True
run("routing_is_zai patched True (guard SHOULD be what fires)")

# 3. now DELETE the Z.ai clause from fenced_yard_check entirely and re-run
src = (ROOT / "tools" / "ow_reader.py").read_text(encoding="utf-8")
m = re.search(r"^def fenced_yard_check.*?^    return None\n", src, re.S | re.M)
fn = m.group(0)
gutted = re.sub(
    r"    if routing_is_zai\(\):\n(?:        .*\n)+", "", fn)
assert "routing_is_zai" not in gutted, "clause not actually removed"
exec(compile(gutted, "<gutted>", "exec"), ow.__dict__)
print("\n[the never-list #1 clause is now GONE from fenced_yard_check]")
run("guard deleted, routing still Z.ai")
