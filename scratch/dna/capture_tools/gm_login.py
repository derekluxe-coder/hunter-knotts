"""gm_login — re-establish the GEDmatch session in the research browser.

GEDmatch moved to Auth0 Universal Login (auth.gedmatch.com), a two-step
server-rendered form: email -> Continue -> password -> Continue. Credentials
come from Windows Credential Manager at runtime (tools/vault.py); the password
is never printed, never returned, never written to any file.

A captcha / passkey prompt is the DESIGNED human moment: the script detects it,
stops, and says so rather than hammering the form.

Run: tools/venv/Scripts/python.exe scratch/dna/capture_tools/gm_login.py
Exit 0 = signed in and verified against a real Tier-1 page.
"""
import json
import os
import sys
import time

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))), "tools")
sys.path.insert(0, TOOLS)
import browser_worker as bw  # noqa: E402
import vault  # noqa: E402

HOME = "https://app.gedmatch.com/index.php"
# A page that only a logged-in Tier-1 subscriber can render.
PROOF = "https://app.gedmatch.com/v_compare1.php"


def _pause(s=2.0):
    time.sleep(s)


def _txt(limit=3000):
    try:
        return bw.read_text("body", limit=limit).get("text", "")
    except Exception:
        return ""


def signed_in():
    """True when a GEDmatch app page renders without an auth redirect."""
    href = bw.evaluate("location.href") or ""
    return "app.gedmatch.com" in href and "auth.gedmatch.com" not in href


def blocked_by_human_wall():
    t = _txt(4000).lower()
    for marker in ("recaptcha", "captcha", "verify you are human",
                   "unusual activity", "too many attempts", "one-time code",
                   "verification code"):
        if marker in t:
            return marker
    return None


def fill(selector, value):
    """Set a field and fire the events a server-rendered form listens for."""
    js = ("(function(){var e=document.querySelector(%s);if(!e)return 'NOFIELD';"
          "var s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;"
          "s.call(e,%s);e.dispatchEvent(new Event('input',{bubbles:true}));"
          "e.dispatchEvent(new Event('change',{bubbles:true}));return 'OK';})()"
          % (json.dumps(selector), json.dumps(value)))
    return bw.evaluate(js)


def submit():
    js = ("(function(){var b=document.querySelector('button[type=submit][name=action],"
          "button[data-action-button-primary],button[type=submit]');"
          "if(!b)return 'NOBTN';b.click();return 'CLICKED';})()")
    return bw.evaluate(js)


def main():
    user, pw = vault.fetch("gedmatch")
    if not user or not pw:
        print("VAULT: no gedmatch credentials — Derek must run "
              "tools/venv/Scripts/python.exe tools/vault.py set gedmatch")
        return 2
    print(f"VAULT: credentials present for {user}")

    bw.connect_to("") or bw.connect_to("about:blank")
    bw.navigate(HOME, wait=6.0)

    if signed_in():
        print("ALREADY SIGNED IN:", bw.evaluate("location.href"))
    else:
        wall = blocked_by_human_wall()
        if wall:
            print(f"HUMAN WALL at identifier step ({wall}) — stopping. "
                  "Derek: log in by hand in the research browser.")
            return 3

        # Step 1 — email
        r = fill("input#username, input[name=username], input[type=email]", user)
        print("email field:", r)
        if r == "NOFIELD":
            print("UNEXPECTED PAGE — no email field. url:", bw.evaluate("location.href"))
            print(_txt(600))
            return 4
        _pause()
        print("submit 1:", submit())
        _pause(5.0)

        # Step 2 — password (same URL family, new form)
        wall = blocked_by_human_wall()
        if wall:
            print(f"HUMAN WALL at password step ({wall}) — stopping.")
            return 3
        r = fill("input#password, input[name=password], input[type=password]", pw)
        print("password field:", r)
        if r == "NOFIELD":
            print("no password field. url:", bw.evaluate("location.href"))
            print(_txt(800))
            return 5
        _pause()
        print("submit 2:", submit())
        _pause(8.0)

        for _ in range(6):
            if signed_in():
                break
            time.sleep(2.5)

        if not signed_in():
            wall = blocked_by_human_wall()
            print("NOT SIGNED IN after submit. url:", bw.evaluate("location.href"),
                  "| wall:", wall)
            print(_txt(700))
            return 6
        print("SIGNED IN:", bw.evaluate("location.href"))

    # PROVE it against a real Tier-1 tool page, not just the landing page.
    bw.navigate(PROOF, wait=6.0)
    href = bw.evaluate("location.href") or ""
    body = _txt(2500)
    ok = "app.gedmatch.com" in href and "auth.gedmatch.com" not in href
    print("PROOF url:", href)
    print("PROOF page first 300 chars:", body[:300].replace("\n", " | "))
    print("VERDICT:", "TIER-1 PAGE RENDERS — session live" if ok else "STILL WALLED")
    return 0 if ok else 7


if __name__ == "__main__":
    sys.exit(main())
