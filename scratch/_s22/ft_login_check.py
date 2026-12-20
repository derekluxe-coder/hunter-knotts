"""Is the research browser's FamilySearch session actually live?

The dig's 12 queries all landed on a sign-in wall. Two explanations, and they lead
to opposite actions, so measure rather than guess:
  (a) I attached to the wrong tab (one of the stale ident.familysearch.org ones), or
  (b) the FamilySearch session has expired and Derek must sign in by hand.

Test: attach to the tab that was rendering results as DerekMHunter, RELOAD it, and
see what comes back. A cached render proves nothing; a reload proves the cookie.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

print("--- page targets ---")
for t in bw.targets():
    print("  ", (t["url"] or "")[:120])

which = bw.connect_to("familysearch.org/en/search/full-text")
print("\nattached to:", which)

before = bw.read_text("body", limit=2500)["text"]
print("\n--- BEFORE reload (may be a cached render) ---")
print(before[:400])

bw.navigate("https://www.familysearch.org/en/search/full-text/results?q.text=%22guardian%20to%20Thomas%20Hunter%22", wait=8.0)
for _ in range(15):
    t = bw.read_text("body", limit=60000)["text"]
    if "Full-Text Search Results" in t or "Sign In" in t[:400]:
        break
    time.sleep(2.0)

after = bw.read_text("body", limit=60000)["text"]
print("\n--- AFTER reload ---")
print(after[:900])

signed_in = "DerekMHunter" in after
print("\nSIGNED IN:", signed_in)
print("HIT LOGIN WALL:", after.strip().startswith("Sign In") or "Forgot username or password" in after[:600])
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ft_login_check.txt"),
          "w", encoding="utf-8") as fh:
    fh.write(after)
