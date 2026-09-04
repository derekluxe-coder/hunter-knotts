#!/usr/bin/env python3
"""
Transkribus Metagrapho pipeline for the Hunter-Knotts record.

Local/archive images -> Text Titan II (modelId 579509) -> ALTO XML + plain text.

CREDENTIALS (never in chat, never on disk):
  TRANSKRIBUS_USERNAME / TRANSKRIBUS_PASSWORD
  Read from the environment; if absent there, from HKCU\\Environment
  (what `setx` writes), so no app restart is needed.
The access token lives in memory only. It is never printed or saved.

Usage:
  python tk_read.py pages.json          # submit + poll + save all pages
  python tk_read.py pages.json --check  # only verify credentials work

pages.json format: [{"name": "...", "url": "https://..."}, ...]
Results land in scratch/tk_results/<name>.alto.xml and <name>.txt
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

API = "https://transkribus.eu/processing/v1"
TOKEN_URL = ("https://account.readcoop.eu/auth/realms/readcoop"
             "/protocol/openid-connect/token")
CLIENT_ID = "transkribus-api-client"
MODEL_ID = 579509  # Text Titan II -- transkribus.org/models/text-titan-ii
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")
RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tk_results")


def credentials():
    user = os.environ.get("TRANSKRIBUS_USERNAME")
    pw = os.environ.get("TRANSKRIBUS_PASSWORD")
    if user and pw:
        return user, pw
    # `setx` writes HKCU\Environment; child processes of a long-running app
    # do not see it until restart, so read the registry directly.
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            user = user or winreg.QueryValueEx(k, "TRANSKRIBUS_USERNAME")[0]
            pw = pw or winreg.QueryValueEx(k, "TRANSKRIBUS_PASSWORD")[0]
    except OSError:
        pass
    if not (user and pw):
        sys.exit(
            "MISSING CREDENTIALS.\n"
            "One-time setup (Derek):\n"
            "  1. account.readcoop.eu -> sign in -> set a DEDICATED password\n"
            "     (Account console -> Sign-in/security. NOT your Google password.)\n"
            "  2. In Command Prompt:\n"
            '       setx TRANSKRIBUS_USERNAME "derekluxe@gmail.com"\n'
            '       setx TRANSKRIBUS_PASSWORD "that-new-dedicated-password"\n'
            "  3. Re-run this script. The password stays in your user env;"
            " it is never printed, saved, or sent anywhere but readcoop.eu."
        )
    return user, pw


def get_token():
    user, pw = credentials()
    data = urllib.parse.urlencode({
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "username": user,
        "password": pw,
    }).encode()
    req = urllib.request.Request(TOKEN_URL, data=data,
                                 headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        body = e.read()[:200]
        if e.code == 400 and b"invalid_grant" in body:
            sys.exit("Token server rejected the credentials (invalid_grant). "
                     "Check the username/password set via setx.")
        sys.exit(f"Token request failed: HTTP {e.code} {body}")
    except urllib.error.URLError as e:
        sys.exit(f"Token server unreachable: {e}")


def api(method, path, token, body=None, raw=False):
    url = f"{API}{path}"
    headers = {"User-Agent": UA, "Authorization": f"Bearer {token}"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            blob = r.read()
            return blob if raw else json.loads(blob or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> HTTP {e.code}: {e.read()[:300]}")


def alto_to_text(alto_xml):
    """Join ALTO String/@CONTENT per TextLine, lines per TextBlock."""
    ns = {"a": "http://www.loc.gov/standards/alto/ns-v3#"}
    root = ET.fromstring(alto_xml)
    out = []
    for block in root.iter():
        if not block.tag.endswith("TextBlock"):
            continue
        lines = []
        for line in block.iter():
            if line.tag.endswith("TextLine"):
                words = [s.attrib.get("CONTENT", "")
                         for s in line.iter() if s.tag.endswith("String")]
                if words:
                    lines.append(" ".join(words))
        if lines:
            out.append("\n".join(lines))
    return "\n\n".join(out)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pages = json.load(open(sys.argv[1], encoding="utf-8"))
    token = get_token()
    print("credentials OK; token acquired (not shown)")

    if "--check" in sys.argv:
        who = api("GET", "/processes?count=1", token)
        print("API responded:", json.dumps(who)[:200])
        return

    os.makedirs(RESULTS_DIR, exist_ok=True)
    pending = []
    for p in pages:
        body = {"config": {"modelId": MODEL_ID},
                "image": {"imageUrl": p["url"]}}
        r = api("POST", "/processes", token, body)
        pid = r.get("processId") or r.get("id")
        print(f"submitted {p['name']}: processId={pid} ({json.dumps(r)[:160]})")
        if pid:
            pending.append((p, pid))

    deadline = time.time() + 20 * 60
    while pending and time.time() < deadline:
        time.sleep(10)
        still = []
        for p, pid in pending:
            st = api("GET", f"/processes/{pid}", token)
            status = str(st.get("status", st)).upper()
            print(f"  {p['name']}: {status}")
            if "FINISH" in status:
                alto = api("GET", f"/processes/{pid}/alto", token, raw=True)
                open(os.path.join(RESULTS_DIR, f"{p['name']}.alto.xml"),
                     "wb").write(alto)
                text = alto_to_text(alto)
                open(os.path.join(RESULTS_DIR, f"{p['name']}.txt"),
                     "w", encoding="utf-8").write(text)
                print(f"  -> saved tk_results/{p['name']}.txt "
                      f"({len(text)} chars)")
            elif "FAIL" in status or "ERROR" in status or "CANCEL" in status:
                print(f"  !! {p['name']} FAILED: {json.dumps(st)[:300]}")
            else:
                still.append((p, pid))
        pending = still

    if pending:
        print(f"TIMEOUT with {len(pending)} unfinished; re-run poll later "
              f"with processIds above.")
    print("DONE. Results in", RESULTS_DIR)


if __name__ == "__main__":
    main()
