"""Is the research browser still logged into FamilySearch and Ancestry?

Three sign-in tabs were sitting open, which is a SIGNAL and not an answer. Lane A
is the whole American queue, so before any route is logged or any page opened,
establish the login state by measurement.

Human-paced by construction: two navigations with waits, no crawling, no
iteration over records (never-list #6, ToS).
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402

print("=== browser status ===")
try:
    print(BW.status())
except Exception as e:
    sys.exit(f"cannot reach the research browser: {e}")


def probe(label, url, needles):
    print(f"\n=== {label} ===")
    try:
        BW.navigate(url, wait=6.0)
    except Exception as e:
        print(f"  navigate FAILED: {e}")
        return None
    time.sleep(3)          # human pace, deliberately
    try:
        got = BW.read_text("body", limit=6000)
    except Exception as e:
        print(f"  read FAILED: {e}")
        return None
    txt = got.get("text", "") if isinstance(got, dict) else (got or "")
    low = txt.lower()
    print(f"  page text length: {len(txt)}")
    for n in needles:
        print(f"    {'HIT ' if n.lower() in low else 'miss'}  {n!r}")
    print("  first 240 chars:", repr((txt or "")[:240]))
    return low


fs = probe("FamilySearch — signed-in probe",
           "https://www.familysearch.org/en/tree/find",
           ["sign in", "create account", "find by name", "sign out",
            "my account", "password"])

anc = probe("Ancestry — signed-in probe",
            "https://www.ancestry.com/search/collections/60716/",
            ["sign in", "sign out", "search", "your account", "username"])

print("\n=== verdict (stated, not guessed) ===")


def verdict(name, low):
    if low is None:
        print(f"  {name}: UNKNOWN — the page could not be read")
        return
    wants_login = ("password" in low) or ("create account" in low and
                                          "sign in" in low)
    print(f"  {name}: {'LOGIN REQUIRED (session lapsed)' if wants_login else 'appears SIGNED IN'}")


verdict("FamilySearch", fs)
verdict("Ancestry", anc)
