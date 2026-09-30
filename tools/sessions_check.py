"""sessions_check — ONE command every session start: are we still signed in?

  tools/venv/Scripts/python.exe tools/sessions_check.py

Probes the research browser (port 9333; started if dead — that is the
documented restart path, Derek's personal Chrome is never touched) and each
research site's login state by loading a light page and testing header
markers. Reports the vault. Never restores on its own: for a logged-out site
with vaulted credentials it prints the exact restore route. No credentials
are ever printed.

Verdicts per site: IN / OUT / UNKNOWN (neither marker found — page may have
changed its wording; investigate by hand before concluding anything).
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser_worker  # noqa: E402

SITES = [
    # (label, url, logged-out marker, logged-in marker)
    ("familysearch", "https://www.familysearch.org/en/", "Sign In", "Sign Out"),
    ("ancestry",     "https://www.ancestry.com/",         "Sign In", "Sign Out"),
    ("fold3",        "https://www.fold3.com/",            "Sign In", "Sign Out"),
    ("newspapers",   "https://www.newspapers.com/",       "Sign In", "Sign Out"),
    ("gedmatch",     "https://www.gedmatch.com/site/login", "Log In", "Logout"),
    ("ftdna",        "https://www.familytreedna.com/",    "Sign In", "Sign Out"),
]

# 30 Sep 2026: A SITE UNDER A STAND-DOWN IS NEVER LOADED, not even its login
# page. NEXT_SESSION.md "HARD STAND-DOWN (20 Sep)": no session touches
# gedmatch.com for ANY reason until Derek confirms the account is reactivated
# (its bot detector disabled the account after automated downloads). This probe
# loaded the gedmatch login page at every run - exactly such a touch. Remove an
# entry ONLY on Derek's confirmation, and record it in NEXT_SESSION.md.
STAND_DOWN = {
    "gedmatch": "HARD STAND-DOWN since 20 Sep (account disabled) - not loaded "
                "until Derek confirms reactivation",
}

RESTORE_NOTE = {
    "gedmatch": "creds VAULTED: browser login from vault (human-paced typing, browser idle; never scripted — captcha).",
    "ftdna": "creds VAULTED: browser login from vault, or use the authenticated cookie session (~/.zcode/sessions/ftdna_cookies.txt).",
}


def main() -> int:
    st = browser_worker.status()
    if not st.get("up"):
        print("browser: DOWN — starting research profile (port 9333)…")
        try:
            browser_worker.start()
        except Exception as e:
            print(f"SESSIONS: browser UNAVAILABLE ({e}) — restart via tools/browser_worker.py and re-run.")
            return 1

    results = {}
    for label, url, out_m, in_m in SITES:
        if label in STAND_DOWN:
            results[label] = "STOOD-DOWN"
            continue
        verdict = "UNKNOWN"
        try:
            browser_worker.navigate(url, wait=4.0)
            txt = browser_worker.read_text("body", limit=4000).get("text", "")
            low = txt.lower()
            if in_m.lower() in low and out_m.lower() not in low:
                verdict = "IN"
            elif out_m.lower() in low and in_m.lower() not in low:
                verdict = "OUT"
            elif out_m.lower() in low:
                verdict = "OUT"
            elif in_m.lower() in low:
                verdict = "IN"
        except Exception as e:
            verdict = f"ERROR({str(e)[:40]})"
        results[label] = verdict

    try:
        browser_worker.navigate("about:blank", wait=1.0)
    except Exception:
        pass

    vault_names = []
    try:
        vpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vault_services.json")
        if os.path.exists(vpath):
            import json
            vault_names = json.load(open(vpath))
    except Exception:
        pass

    line = "SESSIONS: " + " · ".join(f"{k}={v}" for k, v in results.items())
    line += f" | vault: {', '.join(vault_names) or 'EMPTY'} | browser: up, port 9333"
    print(line)
    for label, verdict in results.items():
        if verdict == "STOOD-DOWN":
            print(f"  {label}: NOT PROBED — {STAND_DOWN[label]}")
        if verdict == "OUT" and label in RESTORE_NOTE:
            print(f"  restore {label}: {RESTORE_NOTE[label]}")
        if verdict == "OUT" and label not in RESTORE_NOTE:
            print(f"  restore {label}: cookie-only site (no vault entry) — if the session cannot be "
                  f"re-established by opening the site in the research browser, SET UP_VAULT.cmd with Derek "
                  f"ONLY IF he volunteers; never block research on it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
