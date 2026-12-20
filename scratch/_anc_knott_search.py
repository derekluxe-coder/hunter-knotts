"""Slot 96/97 route: Joseph Knott(s)'s own Indiana death certificate.

WHY THIS ROUTE IS DETERMINATE (RESUME rule 10b -- state the route before
opening a page). Joseph Knott(s), ahn 48, b. ~1841, is on the 1900 census in
Monroe Twp, Madison Co., Indiana (image 351 on file). Indiana began statewide
death certificates in 1899 and the form has PRINTED fields for FATHER and
MOTHER OF DECEDENT. So if he died in Indiana after 1899, one certificate names
both parents for the person themselves -- which is exactly what slots 96 and 97
require and what a census or an index can never give.

WHY IT CAN BE WORKED TONIGHT while cowork-fable is credit-blocked: an Indiana
certificate of this era is a TYPED/PRINTED form. record/policy.json readers
says in its own words that "typed and printed text is read by the orchestrator
at magnification with the OCR cross-check and needs no engine target", so
check Q's two-family requirement does not apply to the printed fields. The
handwritten portions, if any, stay unread and unregistered.

HUMAN PACE, DELIBERATELY (never-list #6 / ToS): this is a SEARCH of an index,
one query, with waits. It does not iterate records, does not page through
results automatically, and does not touch an image. Reading and capturing an
image is a separate, later, deliberate step.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402


def text_of(css="body", limit=14000):
    got = BW.read_text(css, limit=limit)
    return got.get("text", "") if isinstance(got, dict) else (got or "")


# Ancestry collection 60716 = "Indiana, U.S., Death Certificates, 1899-2017".
# Surname loosened (Knott / Knotts both appear for this family in indexes).
URL = ("https://www.ancestry.com/search/collections/60716/"
       "?name=Joseph_Knott&birth=1841&birth_x=5-0-0"
       "&death=_indiana-usa_2384&count=50")

print("=== ONE search of an INDEX, human pace ===")
print(URL)
BW.navigate(URL, wait=9.0)
time.sleep(5)

print("location:", BW.evaluate("location.href"))
txt = text_of()
print(f"\npage chars: {len(txt)}")
print(txt[:3500])

shot = BW.screenshot("anc_knott_search_17sep")
print("\nscreenshot:", shot)
