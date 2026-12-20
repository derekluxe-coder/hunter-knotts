"""Is the research browser's ANCESTRY session live?

This matters more than it looks: the five determinate death certificates on the
board (Indiana 1899-2017, collection 60716) are reachable ONLY through Derek's
Ancestry account. If that session is dead too, the whole capture frontier for
today is closed and he has to be told immediately, not at the end of the session.

Test: navigate the research browser to an Ancestry page that DIFFERS when signed
out, and read what comes back. Never trust an already-rendered tab - the
FamilySearch check today proved a stale tab can show a signed-in header hours
after the cookie died.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tools"))
import browser_worker as bw  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

bw.connect_to("ancestry.com")
bw.navigate("https://www.ancestry.com/account/signin", wait=7.0)
time.sleep(3.0)
t1 = bw.read_text("body", limit=8000)["text"]
u1 = bw.evaluate("location.href") or ""
print("--- /account/signin landed at:", u1[:160])
print(t1[:700])
print()

# A signed-in account is redirected away from the sign-in page.
bw.navigate("https://www.ancestry.com/search/collections/60716/", wait=8.0)
for _ in range(12):
    t = bw.read_text("body", limit=40000)["text"]
    if len(t) > 800:
        break
    time.sleep(2.0)
t2 = bw.read_text("body", limit=40000)["text"]
u2 = bw.evaluate("location.href") or ""
print("--- collection 60716 landed at:", u2[:160])
print(t2[:1200])

with open(os.path.join(OUT, "anc_login_check.txt"), "w", encoding="utf-8") as fh:
    fh.write("SIGNIN URL: %s\n\n%s\n\n===== COLLECTION URL: %s\n\n%s" % (u1, t1, u2, t2))

print()
print("SIGNIN PAGE STILL SHOWN (=logged out):", "signin" in u1.lower() and "Password" in t1)
print("COLLECTION PAGE REACHED        :", "60716" in u2)
