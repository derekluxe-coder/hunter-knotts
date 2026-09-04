# -*- coding: utf-8 -*-
"""ftdna_browser_login — restore the FTDNA session through the RESEARCH BROWSER.

The sanctioned route per the record: logins go through the browser (the real
form, human-paced), never a scripted POST. Credentials come from the vault at
runtime and are NEVER printed, logged, or written to disk. Prints only IN/OUT.
"""
import sys, time, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import browser_worker
from vault import fetch

user, pw = fetch("ftdna")
assert user and pw, "vault has no ftdna credentials"

browser_worker.navigate("https://www.familytreedna.com/sign-in", wait=5.0)
time.sleep(2)

# locate the sign-in form fields (kit/email + password) by common FTDNA ids
js_probe = """(function(){
  var out=[];
  document.querySelectorAll('input').forEach(function(i){
    out.push({id:i.id, name:i.name, type:i.type, ph:i.placeholder||''});
  });
  return JSON.stringify(out);
})()"""
import json
fields = json.loads(browser_worker.evaluate(js_probe) or "[]")
uid = next((f for f in fields if f.get("type") == "text" or "kit" in (f.get("id","")+f.get("name","")).lower() or "email" in (f.get("id","")+f.get("ph","")).lower()), None)
pid = next((f for f in fields if f.get("type") == "password"), None)
if not uid or not pid:
    print("OUT — form fields not found:", fields)
    sys.exit(1)

def set_val(sel_kind, key, value):
    # native setter so frameworks see the input; then blur, human-paced
    browser_worker.evaluate(
        f"(function(){{var i=document.getElementById({json.dumps(key)})||"
        f"document.querySelector('input[{sel_kind}={json.dumps(key)}]');"
        f"var s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;"
        f"s.call(i,{json.dumps(value)});i.dispatchEvent(new Event('input',{{bubbles:true}}));"
        f"i.dispatchEvent(new Event('change',{{bubbles:true}});)}})()" if False else
        f"(function(){{var i=document.getElementById({json.dumps(key)})||"
        f"document.querySelector('input[{sel_kind}={json.dumps(key)}]');"
        f"var s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;"
        f"s.call(i,{json.dumps(value)});"
        f"i.dispatchEvent(new Event('input',{{bubbles:true}}));"
        f"i.dispatchEvent(new Event('change',{{bubbles:true}}));}})()")
    time.sleep(1.5)

set_val("id", uid.get("id") or uid.get("name"), user)
set_val("id", pid.get("id") or pid.get("name"), pw)
time.sleep(1.0)

# submit the form (click a submit button if present, else requestSubmit)
browser_worker.evaluate(
    "(function(){var b=document.querySelector('button[type=submit],input[type=submit],button.btn-primary');"
    "if(b){b.click();return 'clicked';}"
    "var f=document.querySelector('form');if(f){f.requestSubmit();return 'submitted';}return 'none';})()")
time.sleep(8)

browser_worker.navigate("https://www.familytreedna.com/my/dashboardv2", wait=6.0)
time.sleep(2)
txt = (browser_worker.read_text("body", limit=3000).get("text") or "").lower()
url = browser_worker.evaluate("location.href") or ""
if "sign-in" in url or "sign in" in txt[:400]:
    print("OUT — login did not take; url:", url)
    sys.exit(1)
marker = user.lower() in txt or "dashboard" in txt or "kit" in txt
print("IN — dashboard reached:" if marker else "UNCLEAR — check by hand; url:", url)
browser_worker.screenshot("ftdna_after_login")
