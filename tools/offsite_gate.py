#!/usr/bin/env python3
"""offsite_gate.py -- THE single check for "may this image leave the machine?"

WHY THIS FILE EXISTS. record/policy.json readers.offsite_upload_ok has governed
offsite uploads since 5 Sep 2026, and its own comment reserves the decision to
Derek. But the check was written INSIDE reading_engine.py, so it only ever
guarded reading_engine's own readers. On 16 Sep 2026 a tryout script sent 50
crops of record images to a third-party inference API without the flag ever
being consulted -- not by evading the gate, but by being a new tool that simply
did not know the gate existed. The flag was false the whole time.

That is the shape of failure this project keeps finding: a rule enforced in one
call site rather than in one PLACE, so the next tool is born non-compliant.
RESUME rule 12: a rule that is only prose is not a rule -- and a rule enforced
in exactly one function is prose everywhere else.

SO: every tool that can put a record image in front of a third party imports
this and calls require(). Nothing else. If a future tool forgets, the selftest
below at least names who the callers are supposed to be.

    from offsite_gate import require
    ok, why = require("ow_reader: Qwen read of a control card")
    if not ok:
        print("REFUSE: " + why); return 3
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "record" / "policy.json"

# Tools that send images off the machine and MUST call require(). Kept here so
# the selftest can check the list against reality rather than trusting a comment.
KNOWN_CALLERS = ("tools/ow_reader.py", "tools/ow_calibrate.py",
                 "tools/reading_engine.py")


def allowed(readers: dict | None = None) -> bool:
    """True only if record/policy.json readers.offsite_upload_ok is literally true.

    Fails CLOSED on a missing key, an unreadable file, or a non-boolean value:
    an unanswerable question about Derek's data is answered "no".
    """
    if readers is None:
        try:
            readers = json.loads(POLICY.read_text(encoding="utf-8")).get("readers") or {}
        except (OSError, ValueError):
            return False
    return readers.get("offsite_upload_ok") is True


def require(what: str, readers: dict | None = None):
    """(ok, reason_if_not). `what` names the act, for the refusal message."""
    if allowed(readers):
        return True, ""
    return False, (
        f"record/policy.json readers.offsite_upload_ok is not true, so "
        f"{what} may not happen: it would upload a crop of a record image to a "
        f"third-party server.\n"
        f"  That flag is Derek's decision, recorded in the tool ledger, not a "
        f"session's to assume: 'Set true only on Derek's word, in this file.'\n"
        f"  Nothing was sent.")


def selftest() -> int:
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  {name}"
              + ("" if good else f"\n          got {got!r} want {want!r}"))

    print("offsite_gate selftest")
    check("true -> allowed", allowed({"offsite_upload_ok": True}), True)
    check("false -> blocked", allowed({"offsite_upload_ok": False}), False)
    check("missing key -> blocked (fail closed)", allowed({}), False)
    # A truthy non-boolean must NOT open the gate: a config typo like the string
    # "false" is truthy in Python and would silently un-gate Derek's data.
    check('the STRING "false" does not open the gate',
          allowed({"offsite_upload_ok": "false"}), False)
    check('the STRING "true" does not open the gate either (bool only)',
          allowed({"offsite_upload_ok": "true"}), False)
    check("1 does not open the gate", allowed({"offsite_upload_ok": 1}), False)
    check("require() returns a reason when blocked",
          bool(require("x", {"offsite_upload_ok": False})[1]), True)
    check("require() names the act in its reason",
          "a-named-act" in require("a-named-act", {})[1], True)
    check("require() is silent when allowed",
          require("x", {"offsite_upload_ok": True}), (True, ""))
    # The callers really do call it -- a list that drifts is worse than none.
    for rel in KNOWN_CALLERS:
        src = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        check(f"{rel} consults the gate",
              "offsite_gate" in src or "offsite_upload_ok" in src, True)
    print(f"  live policy value: offsite_upload_ok -> {allowed()}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest())
