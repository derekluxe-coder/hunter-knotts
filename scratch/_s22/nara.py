"""NARA catalog search harness. Retries until real JSON (endpoint intermittently
serves the SPA HTML shell with HTTP 200)."""
import json, time, urllib.parse, urllib.request, os, sys

BASE = "https://catalog.archives.gov/proxy/records/search"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))

import subprocess


def fetch(params, tries=6, pause=1.0):
    """Drive curl: urllib is served the SPA HTML shell by this host, curl is not
    (measured - all 4 header variants of curl returned JSON, urllib returned
    HTML on every attempt)."""
    url = BASE + "?" + urllib.parse.urlencode(params)
    last = ""
    for i in range(tries):
        try:
            p = subprocess.run(["curl", "-s", "--max-time", "90", url],
                               capture_output=True)
            raw = p.stdout
            if raw[:1] == b"{":
                return json.loads(raw.decode("utf-8", "replace")), url
            last = "non-JSON len=%d rc=%d" % (len(raw), p.returncode)
        except Exception as e:
            last = "%s: %s" % (type(e).__name__, e)
        time.sleep(pause * (i + 1))
    return {"__error__": last}, url


def summarize(d):
    """Return (total, [rows])"""
    if "__error__" in d:
        return None, []
    hits = d.get("body", {}).get("hits", {})
    total = hits.get("total", {})
    total = total.get("value") if isinstance(total, dict) else total
    rows = []
    for h in hits.get("hits", []):
        s = h.get("_source", {})
        rec = s.get("record", {}) or {}
        rows.append({
            "naId": rec.get("naId") or h.get("_id"),
            "title": rec.get("title"),
            "level": rec.get("levelOfDescription"),
            "recordType": rec.get("recordType"),
            "dates": json.dumps(rec.get("coverageDates") or rec.get("inclusiveStartDate") or "")[:120],
            "series": (rec.get("ancestors") or [{}])[-1].get("title") if rec.get("ancestors") else None,
            "objects": len((rec.get("digitalObjects") or [])),
            "scope": (rec.get("scopeAndContentNote") or "")[:400],
            "url": "https://catalog.archives.gov/id/%s" % (rec.get("naId") or h.get("_id")),
        })
    return total, rows


def run(label, q, **extra):
    params = {"q": q, "limit": extra.pop("limit", 20)}
    params.update(extra)
    d, url = fetch(params)
    total, rows = summarize(d)
    return {"label": label, "query": q, "params": params, "url": url,
            "total": total, "rows": rows,
            "error": d.get("__error__")}
