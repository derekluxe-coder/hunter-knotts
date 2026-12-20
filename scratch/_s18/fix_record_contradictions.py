"""Bring the record's own rulebook into line with the two decisions Derek
authorised, so a fresh session cannot "obey the record" into reversing them.

This is the judge's finding 2 and the highest remaining risk for the next
session: NEXT_SESSION.md tells a session that where it disagrees with record/,
the RECORD WINS - and record/ still carries the control-card requirement as
enforced and still says PROBABLE links do not extend the chart. A session
following that instruction literally could re-impose control cards, refuse to
write a conclusion, or move to withdraw today's closure.

Nothing is deleted. Both rules keep their original text verbatim and gain an
amendment beside it, so the history of the decision survives.
"""
import io
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

AMEND = (
    "AMENDED 17 Sep 2026 ON DEREK'S EXPLICIT WORD ('I'll take all of your recommendations'), "
    "after measurement showed the chart had gained no person since 10 Sep and no event since "
    "11 Sep with ZERO slot closures in the project's life. CONTROL CARDS ARE NOW OPTIONAL. "
    "The clause above stands as the ORIGINAL rule and is kept verbatim; it is no longer enforced "
    "as written. WHAT IS UNCHANGED: two required reader families for handwriting, blind folders "
    "with neutral filenames, one vote per reader per target, --new-evidence to re-ask, "
    "disagreements recorded verbatim and never averaged. WHAT REPLACES THE CONTROL: a "
    "control-free run is recorded uncontrolled=true / controls_offered=0, the engine prints "
    "UNCONTROLLED READ, check Q surfaces it on every passing line, and the engine now refuses to "
    "print a tier implying agreement unless the answers are identical. See record/policy.json "
    "readers.control_cards, including where_agreement_is_weaker, which names the four conditions "
    "under which a control should still be cut."
)

# ------------------------------------------------------------ rules.json ---
P = "record/rules.json"
R = json.load(open(P, encoding="utf-8"))


def walk(o):
    if isinstance(o, dict):
        if o.get("id") == "R26b":
            o["amended_2026_09_17"] = AMEND
            o["status"] = "AMENDED - see amended_2026_09_17"
            return True
        return any(walk(v) for v in o.values())
    if isinstance(o, list):
        return any(walk(v) for v in o)
    return False


found = walk(R)
if found:
    write_atomic(P, R)
print(f"rules.json R26b amended: {found}")

# -------------------------------------------------- CONFIDENCE_POLICY.md ---
PC = "record/CONFIDENCE_POLICY.md"
txt = io.open(PC, encoding="utf-8").read()
OLD = "**PROBABLE LINKS do NOT extend the chart.**"
NEW = (
    "**PROBABLE LINKS do NOT extend the chart.**\n"
    "\n"
    "> **AMENDED 17 Sep 2026, on Derek's explicit word.** This rule stands as written for an\n"
    "> UNGROUNDED probable link, and that is still the common case: inference alone, a member\n"
    "> tree, or a plausible name extends nothing, ever. ONE EXCEPTION was added, because this\n"
    "> rule as an absolute is what stopped the chart: a PROBABLE link MAY extend the chart when\n"
    "> it is backed by a registered **GRADED CONCLUSION** (`tools/conclude.py`, id `GC...`) - a\n"
    "> written argument citing at least two registered documents, naming at least one excluded\n"
    "> alternative WITH its reason, and stating what would overturn it. It is graded PROBABLE,\n"
    "> never CONFIRMED, renders in ochre against confirmed's green with its own legend entry,\n"
    "> and is withdrawable in one command. `tools/queue_ledger.py` re-validates the conclusion at\n"
    "> the moment of closing, so it cannot be weakened after the slot has shut.\n"
    "> WHY: measured on 17 Sep, the chart had gained no person since 10 Sep and no event since\n"
    "> 11 Sep, with zero slot closures in the project's life. For American records before 1850\n"
    "> the single-document bar is reachable perhaps one time in five; the other four times the\n"
    "> correct genealogical answer is a reasoned conclusion across several documents, which this\n"
    "> rule forbade outright. The fix makes a RIGHT answer reachable; it does not lower care.\n"
    "> See `record/policy.json` -> `closures`. Full reasoning: `NEXT_SESSION.md` section 1.\n"
)
assert OLD in txt, "the PROBABLE-links line was not found verbatim"
if "AMENDED 17 Sep 2026" not in txt:
    txt = txt.replace(OLD, NEW, 1)
    io.open(PC, "w", encoding="utf-8", newline="").write(txt)
    print("CONFIDENCE_POLICY.md amended beside the original rule")
else:
    print("CONFIDENCE_POLICY.md already amended")
