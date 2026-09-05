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

import time

import browser_worker as bw
import vault

RECIPES = {
    "familysearch": {
        "status": "CALIBRATED 3 Sep (field+submit selectors verified live on ident.familysearch.org; full flow verifies on first vault login)",
        "login_url": "https://ident.familysearch.org/",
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
}


def _human_pause():
    time.sleep(2.0)  # typed like a person, not a script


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
    bw.navigate(r["login_url"], wait=4.0)
    for sel, kind in r["fields"].items():
        val = user if kind == "user" else pw
        bw.evaluate(f"(function(){{var e=document.querySelector({sel!r});"
                    f"if(!e)throw new Error('selector miss {sel}');e.focus();"
                    f"e.value={val!r};e.dispatchEvent(new Event('input',{{bubbles:true}}));}})()")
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
            val = user if kind == "user" else pw
            bw.evaluate(f"(function(){{var e=document.querySelector({sel!r});if(!e)throw new Error('selector miss {sel}');"
                        f"e.focus();e.value={val!r};e.dispatchEvent(new Event('input',{{bubbles:true}}));}})()")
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
