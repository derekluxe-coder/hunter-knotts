"""FamilySearch auth state, measured against the thing Lane A actually needs.

The first version of this check reported "appears SIGNED IN" for a page whose
own nav bar read "SIGN UP / SIGN IN". The picture disagreed with the metric and
the picture was right (22.15(j), 22.20(5) -- third time this pattern has paid
out). So this asks a question only a logged-in session can answer: a RECORD
SEARCH RESULT, which is what every slot-128 route needs.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import browser_worker as BW  # noqa: E402


def text_of(css="body", limit=8000):
    got = BW.read_text(css, limit=limit)
    return got.get("text", "") if isinstance(got, dict) else (got or "")


# A real slot-128 question: Hunter households in Jessamine Co. KY marriages.
# One navigation, human pace. No iteration, no crawl.
URL = ("https://www.familysearch.org/en/search/record/results"
       "?q.surname=Hunter&q.marriagePlace=Jessamine%2C%20Kentucky"
       "&f.recordCountry=United%20States&f.collectionId=1804888")
print("navigating to a FamilySearch RECORD SEARCH (the Lane A capability)")
BW.navigate(URL, wait=8.0)
time.sleep(4)

txt = text_of()
low = txt.lower()
print(f"\npage chars: {len(txt)}")
print("first 400:", repr(txt[:400]))

signals = {
    "nav offers SIGN IN (logged OUT)": "sign in" in low,
    "nav offers SIGN UP (logged OUT)": "sign up" in low,
    "has results count": ("results" in low and any(c.isdigit() for c in txt)),
    "asks to sign in to view": "sign in to view" in low or "to view this" in low,
    "on the ident login host": "ident.familysearch.org" in (
        BW.evaluate("location.host") or ""),
}
print("\nsignals:")
for k, v in signals.items():
    print(f"  {'YES' if v else 'no '}  {k}")

print("\nlocation:", BW.evaluate("location.href"))
shot = BW.screenshot("fs_auth_probe_17sep")
print("screenshot:", shot)

logged_out = signals["nav offers SIGN IN (logged OUT)"] or signals[
    "on the ident login host"]
print("\nVERDICT:", "LOGGED OUT - Lane A via FamilySearch is not available"
      if logged_out else "LOGGED IN - FamilySearch records reachable")
