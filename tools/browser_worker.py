"""browser_worker — Chrome DevTools Protocol driver for the RESEARCH PROFILE.

The research profile (tools/browser-profile/) is a dedicated Chrome instance
holding Derek's paid-site logins (entered once, by hand — LOGIN_ONCE.md).
This module drives THAT instance only; Derek's personal Chrome is never
touched, and no cookies are ever extracted — Chrome uses its own sessions.

API map (used by reading_server tools and directly by scripts):
  start()            — launch profile Chrome with remote debugging (detached)
  ensure()           — start if needed; connect; returns connection status
  navigate(url)      — go to a URL, wait for load, return title
  read_text(css)     — visible text of the page (or a selector), truncated
  screenshot(path)   — save a PNG (goes to the record via the house gates)
  evaluate(js)       — run JS in the page (clicks, form fills, scroll)
  status()           — is Chrome up, which profile, current URL/title

Discipline: human-paced, read-only by intent. Site login pages change, so
per-site re-login recipes are calibrated live and stored in login_recipes.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import time
import urllib.request

import websocket

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "browser-profile")
PORT = 9333  # dedicated port; never 9222 (some tools scan for that)
SHOT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scratch", "browser_shots")

_ws = None
_msg_id = 0


def _devtools_json(path: str):
    url = f"http://127.0.0.1:{PORT}{path}"
    return json.load(urllib.request.urlopen(url, timeout=10))


def _find_page_target():
    pages = [t for t in _devtools_json("/json") if t.get("type") == "page"]
    if not pages:
        raise RuntimeError("no page target in research browser")
    return pages[0]["webSocketDebuggerUrl"]


def start(headless: bool = False):
    os.makedirs(PROFILE, exist_ok=True)
    cmd = [CHROME, f"--remote-debugging-port={PORT}", f"--user-data-dir={PROFILE}",
           "--remote-allow-origins=*", "--disable-popup-blocking",
           "--no-first-run", "--no-default-browser-check", "--window-size=1400,2000",
           "about:blank"]
    if headless:
        cmd.insert(1, "--headless=new")
    flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    subprocess.Popen(cmd, creationflags=flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        time.sleep(0.5)
        try:
            _devtools_json("/json/version")
            return {"ok": True, "profile": PROFILE, "port": PORT}
        except Exception:
            continue
    raise RuntimeError("research browser did not expose DevTools in 20s")


def _conn():
    global _ws
    if _ws is not None:
        try:
            _devtools_json("/json/version")
            return _ws
        except Exception:
            _ws = None
    try:
        _devtools_json("/json/version")
    except Exception:
        start()
    _ws = websocket.create_connection(_find_page_target(), timeout=30)
    return _ws


def _call(method: str, params: dict | None = None, timeout: float = 30.0):
    global _msg_id
    ws = _conn()
    _msg_id += 1
    mid = _msg_id
    ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            ws.settimeout(max(0.5, deadline - time.time()))
            m = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            break
        if m.get("id") == mid:
            if "error" in m:
                raise RuntimeError(f"{method}: {m['error']}")
            return m.get("result", {})
    raise RuntimeError(f"{method}: timed out")


def _ease():
    """Human pacing: sites flag machine-speed access. Slow is fast here."""
    time.sleep(1.2)


def navigate(url: str, wait: float = 3.0):
    r = _call("Page.navigate", {"url": url})
    time.sleep(wait)
    # wait for the document to settle (SPA pages keep loading after nav event)
    for _ in range(20):
        try:
            if evaluate("document.readyState") == "complete":
                break
        except Exception:
            pass
        time.sleep(1.0)
    _ease()
    title = ""
    for _ in range(10):
        title = evaluate("document.title") or ""
        if title:
            break
        time.sleep(1.0)
    return {"frameId": r.get("frameId"), "title": title}


def evaluate(js: str):
    r = _call("Runtime.evaluate", {"expression": js, "returnByValue": True}, timeout=60)
    return r.get("result", {}).get("value")


def evaluate_await(js: str, timeout: float = 120.0):
    """Runtime.evaluate with awaitPromise=True — for in-page fetch() calls
    that must carry the session cookies (Ancestry tile API, 3 Sep 2026)."""
    r = _call("Runtime.evaluate", {"expression": js, "returnByValue": True,
                                   "awaitPromise": True}, timeout=timeout)
    return r.get("result", {}).get("value")


def read_text(css: str = "body", limit: int = 20000):
    js = f"(function(){{var e=document.querySelector({json.dumps(css)});return e?e.innerText:document.body.innerText;}})()"
    t = evaluate(js) or ""
    return {"chars": len(t), "text": t[:limit]}


def screenshot(name: str = ""):
    os.makedirs(SHOT_DIR, exist_ok=True)
    path = os.path.join(SHOT_DIR, (name or f"shot_{int(time.time())}") + ".png")
    r = _call("Page.captureScreenshot", {"format": "png"})
    open(path, "wb").write(base64.b64decode(r["data"]))
    return {"file": path, "bytes": os.path.getsize(path)}


def connect_to(match: str):
    """Point the CDP connection at a page whose URL contains `match`
    (needed for OAuth popups, which are separate targets)."""
    global _ws
    for t in _devtools_json("/json"):
        if t.get("type") == "page" and match in t.get("url", ""):
            if _ws is not None:
                try:
                    _ws.close()
                except Exception:
                    pass
            _ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
            return t.get("url")
    return None


def targets():
    return [{"url": t.get("url"), "title": t.get("title")}
            for t in _devtools_json("/json") if t.get("type") == "page"]


def status():
    try:
        v = _devtools_json("/json/version")
        pages = [p.get("url") for p in _devtools_json("/json") if p.get("type") == "page"]
        return {"up": True, "chrome": v.get("Browser"), "profile": PROFILE, "pages": pages[:6]}
    except Exception:
        return {"up": False, "profile": PROFILE}
