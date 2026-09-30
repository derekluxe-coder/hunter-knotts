"""login_recipes — self-healing re-login for the research browser profile.

When a paid site's session dies mid-shift, the worker re-logs-in from the
vault at human pace. Recipes are (url, form selectors, submit selector,
signed-in test). Selectors DRIFT as sites redesign — each recipe carries a
status; CALIBRATED ones are trusted, DRAFT ones are calibrated live on first
use (the worker navigates, dumps the login form's fields, and the recipe is
corrected against reality before being trusted). Never guess a selector.

Usage via reading server / scripts:
  from login_recipes import ensure_logged_in
  ensure_logged_in("familysearch")   # returns True when the signed-in test passes
"""
from __future__ import annotations

import json
import time

import browser_worker as bw
import vault

RECIPES = {
    "familysearch": {
        "status": "CALIBRATED 3 Sep (field+submit selectors verified live on ident.familysearch.org; full flow verifies on first vault login)",
        # 30 Sep 2026: the bare host now answers "503 Service Unavailable" with
        # no form; this is the page familysearch.org itself redirects to.
        "login_url": "https://ident.familysearch.org/en/identity/login/",
        "fields": {"#userName": "user", "#password": "pass"},
        "submit": "#login",
        "signed_in_test": "(function(){var s=Array.prototype.filter.call(document.querySelectorAll('a,button'),function(e){return (e.innerText||'').trim().toUpperCase()==='SIGN IN';}).length;return !!document.querySelector('a[href*=\"signout\"], [href*=\"/signout\"], [aria-label*=\"Account: \"]') || (s===0 && !!document.querySelector('[data-testid*=\"account\" i], .account-menu, .current-user'));})()",
        "status_note": "signed_in_test REWRITTEN 3 Sep night (old !#userName test FALSE-POSITIVEd on any FS page). POSITIVE BRANCH CALIBRATED LIVE 3 Sep morning on the signed-in page: the account button carries aria-label='Account: DerekMHunter' -> selector [aria-label*='Account: ']. Signed-out branch also calibrated (no markers, 1 SIGN IN button). BOTH branches live-verified.",
    },
    "ancestry": {
        "status": "CALIBRATED 3 Sep morning (signed-in branch live-verified: .navAccountUsername/.navAccountImage present; signout branch verified earlier)",
        "login_url": "https://www.ancestry.com/signin",
        "fields": {"#signInNameInput": "user", "#passwordInput": "pass"},
        "submit": "#signInSubmitBtn",
        "signed_in_test": "!!document.getElementById('navAccountUsername') || !!document.querySelector('.navAccountImage')",
        "status_note": "signed-in branch calibrated live 3 Sep morning: the account element is id=navAccountUsername (class navRestrictedName). Signed-out branch verified earlier (signin link present).",
    },
    "fold3": {
        "status": "CALIBRATED 3 sep morning (signed-in branch live-verified: no sign-in links + nav user element; signout branch verified earlier)",
        "login_url": "https://www.fold3.com/login",
        "fields": {"#username": "user", "#password": "pass"},
        "submit": "button[type=submit], #login-submit",
        "signed_in_test": "(function(){var s=Array.prototype.filter.call(document.querySelectorAll('a,button'),function(e){return /sign in|log in/i.test((e.innerText||'').trim())||/login|signin/i.test(e.href||'');}).length;return s===0 && !!document.querySelector('[class*=\"user\" i]');})()",
    },
    "gedmatch": {
        "status": "CALIBRATED 20 Sep 2026 — full flow run live end to end, unattended, no captcha; "
                  "verified by rendering a Tier-1 tool page afterwards",
        "login_url": "https://app.gedmatch.com/index.php",
        # Auth0 Universal Login is a TWO-PAGE wizard: email -> Continue, then password ->
        # Continue. A single-page fields+submit recipe cannot drive it, hence "steps".
        "steps": [
            {"fields": {"input#username, input[name=username], input[type=email]": "user"},
             "submit": "button[type=submit][name=action], button[data-action-button-primary], button[type=submit]",
             "wait": 5.0},
            {"fields": {"input#password, input[name=password], input[type=password]": "pass"},
             "submit": "button[type=submit][name=action], button[data-action-button-primary], button[type=submit]",
             "wait": 8.0},
        ],
        # Signed in == an app.gedmatch.com page renders without the auth.gedmatch.com redirect.
        # Do NOT test on page text: a stale tab keeps its old title and DOM for hours after the
        # session dies, which read as "logged in" on 20 Sep when the session was in fact dead.
        "signed_in_test": "(function(){var h=location.href||'';"
                          "return h.indexOf('app.gedmatch.com')>-1 && h.indexOf('auth.gedmatch.com')===-1;})()",
        "status_note": "Session expires after a few hours of heavy tool use and the expiry is "
                       "SILENT — navigation 302s to auth.gedmatch.com. Anything driving GEDmatch "
                       "should call ensure_logged_in('gedmatch') first rather than trusting a "
                       "previously-open tab.",
    },
}


def _human_pause():
    time.sleep(2.0)  # typed like a person, not a script


# Walls that are a DESIGNED human moment, not a bug. When one of these appears the
# recipe stops and says so, instead of hammering a form that will never yield.
_HUMAN_WALL = ("recaptcha", "captcha", "verify you are human", "unusual activity",
               "too many attempts", "one-time code", "verification code",
               "continue with a passkey")


def _human_wall_hit() -> str:
    try:
        txt = (bw.read_text("body", limit=4000).get("text", "") or "").lower()
    except Exception:
        return ""
    # "continue with a passkey" is offered alongside the normal form; only treat a
    # wall as blocking when the normal password path is absent.
    for m in _HUMAN_WALL:
        if m in txt and m != "continue with a passkey":
            return m
    return ""


def _fill(selector: str, value: str) -> str:
    """Set a field through the native setter so server-rendered and React forms
    both register the change (plain e.value is ignored by React-backed inputs)."""
    js = ("(function(){var e=document.querySelector(%s);if(!e)return 'NOFIELD';"
          "var s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;"
          "s.call(e,%s);e.dispatchEvent(new Event('input',{bubbles:true}));"
          "e.dispatchEvent(new Event('change',{bubbles:true}));return 'OK';})()"
          % (json.dumps(selector), json.dumps(value)))
    return bw.evaluate(js)


def _stepped_login(service: str, r: dict, user: str, pw: str) -> bool:
    """Multi-page login wizards (Auth0 Universal Login: email page, then password page).

    Calibrated live 20 Sep 2026 against auth.gedmatch.com — the whole GEDmatch Tier-1
    harvest had been blocked on 'one human login' until this ran unattended.
    """
    bw.navigate(r["login_url"], wait=6.0)
    if bw.evaluate(r["signed_in_test"]):
        return True
    for i, step in enumerate(r["steps"], 1):
        wall = _human_wall_hit()
        if wall:
            raise RuntimeError(f"{service}: human wall at step {i} ({wall}) — "
                               f"Derek must sign in by hand in the research browser")
        for sel, kind in step["fields"].items():
            got = _fill(sel, user if kind == "user" else pw)
            if got == "NOFIELD":
                raise RuntimeError(f"{service}: step {i} selector miss {sel!r} "
                                   f"(recipe {r['status']} — selectors likely drifted)")
        _human_pause()
        clicked = bw.evaluate(
            "(function(){var b=document.querySelector(%s);if(!b)return 'NOBTN';"
            "b.click();return 'CLICKED';})()" % json.dumps(step["submit"]))
        if clicked == "NOBTN":
            raise RuntimeError(f"{service}: step {i} submit button not found")
        time.sleep(step.get("wait", 6.0))
    for _ in range(6):
        if bw.evaluate(r["signed_in_test"]):
            return True
        time.sleep(2.5)
    wall = _human_wall_hit()
    raise RuntimeError(f"{service}: login submitted but signed-in test failed"
                       + (f" (human wall: {wall})" if wall else ""))


def ensure_logged_in(service: str) -> bool:
    """True if signed in (test passes) — re-login from vault if not."""
    r = RECIPES.get(service)
    if not r:
        raise RuntimeError(f"no recipe for {service!r}; known: {sorted(RECIPES)}")
    user, pw = vault.fetch(service)
    if not user:
        raise RuntimeError(f"no vault credentials for {service!r} — "
                           f"Derek: tools/venv/Scripts/python.exe tools/vault.py set {service}")
    if bw.evaluate(r["signed_in_test"]):
        return True
    if "steps" in r:  # multi-page wizard (Auth0 Universal Login)
        return _stepped_login(service, r, user, pw)
    bw.navigate(r["login_url"], wait=4.0)
    # 30 Sep 2026: fields go through _fill (native setter), never `e.value=`.
    # MEASURED on ident.familysearch.org: its username box is React-controlled
    # (props value/onChange, form submits via React onSubmit, no action URL);
    # plain assignment fired onChange 0 times, the native setter 1 time. So the
    # recipe typed into the DOM, React's state stayed empty, and the vault
    # re-login "failed its signed-in test" with correct selectors and creds.
    for sel, kind in r["fields"].items():
        if _fill(sel, user if kind == "user" else pw) == "NOFIELD":
            raise RuntimeError(f"{service}: selector miss {sel!r} "
                               f"(recipe {r['status']} — selectors likely drifted)")
        _human_pause()
    if "sso" in r:  # e.g. Fold3: click SSO button, follow the OAuth popup
        bw.evaluate("(function(){var b=Array.from(document.querySelectorAll('button')).find(function(e){return (e.innerText||'').includes("
                    + repr(r["sso"]["button_text"]) + ")});if(b)b.click();})()")
        import time as _t
        popup = None
        for _ in range(12):
            _t.sleep(1.5)
            popup = bw.connect_to(r["sso"]["popup_match"])
            if popup:
                break
        if not popup:
            raise RuntimeError(f"{service}: OAuth popup never appeared")
        for sel, kind in r["sso"]["fields"].items():
            if _fill(sel, user if kind == "user" else pw) == "NOFIELD":
                raise RuntimeError(f"{service}: SSO selector miss {sel!r}")
            _human_pause()
        bw.evaluate(f"(function(){{var e=document.querySelector({r['sso']['submit']!r});if(!e)throw new Error('submit miss');e.click();}})()")
        _t.sleep(8.0)
        bw.connect_to("fold3.com")
        if bw.evaluate(r["signed_in_test"]):
            return True
        raise RuntimeError(f"{service}: SSO completed but signed-in test failed")
    bw.evaluate(f"(function(){{var e=document.querySelector({r['submit']!r});"
                f"if(!e)throw new Error('submit miss');e.click();}})()")
    time.sleep(6.0)
    if bw.evaluate(r["signed_in_test"]):
        return True
    raise RuntimeError(f"{service}: re-login did not pass its signed-in test "
                       f"(recipe {r['status']} — selectors likely drifted; calibrate live)")
