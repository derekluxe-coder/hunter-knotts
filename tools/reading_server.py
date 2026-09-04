"""Local reading-server for the Hunter-Knotts project (FastMCP, stdio).

Replaces three flaky npx-based MCP servers with one local Python process:
instant, offline startup; no registry, no quoting, no third-party surprises.

Launch (config): C:\\Users\\derek\\hunter-knotts\\tools\\venv\\Scripts\\python.exe
                 C:\\Users\\derek\\hunter-knotts\\tools\\reading_server.py

Tools:
  health_check      — versions, token presence, workspace; call first, always.
  kws_search        — free server-side keyword search over the uploaded corpus.
  crop_region       — exact-pixel IIIF crop, upscaled, saved + manifest line.
  preprocess_image  — CLAHE / bilateral / sauvola variant as a labeled witness.
  transkribus_read  — upload a page + run HTR (COSTS ~1 CREDIT/page; see desc).
  eye_test_inline   — returns a small crop as inline image content (for the
                      one-time test of whether this build can display images).
  page_witnesses    — what every existing transcript says at a line's coords.

Discipline (RESUME 24/26, plan v2): these tools move pixels and text; they do
not certify readings. Certification is reading_engine.py's consensus job.
"""
from __future__ import annotations

import contextlib
import datetime as _dt
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (WORKSPACE, os.path.join(WORKSPACE, "tools"), os.path.join(WORKSPACE, "scratch")):
    if p not in sys.path:
        sys.path.insert(0, p)

from fastmcp import FastMCP
from fastmcp.utilities.types import Image

CROPS_DIR = os.path.join(WORKSPACE, "scratch", "mcp_crops")
UA = {"User-Agent": "Mozilla/5.0 (hunter-knotts reading-server)"}

mcp = FastMCP("reading-server")


def _now() -> str:
    return _dt.datetime.now().isoformat(timespec="seconds")


def _quiet(fn, *a, **kw):
    """Run wrapped pipeline code with stdout redirected to stderr: stdio MCP
    servers must keep stdout exclusively for protocol frames."""
    with contextlib.redirect_stdout(sys.stderr):
        return fn(*a, **kw)


def _log_crop(entry: dict) -> None:
    os.makedirs(CROPS_DIR, exist_ok=True)
    with open(os.path.join(CROPS_DIR, "manifest.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


@mcp.tool
def health_check() -> dict:
    """Versions, workspace, Transkribus token presence, crop count. Call this
    first in any session to confirm the server is alive and wired."""
    import PIL, numpy, cv2
    tok = os.path.join(os.path.expanduser("~"), ".zcode", "tk_tokens.json")
    ses = os.path.join(os.path.expanduser("~"), ".zcode", "tk_session.json")
    return {
        "ok": True,
        "workspace": WORKSPACE,
        "time": _now(),
        "fastmcp": __import__("fastmcp").__version__,
        "PIL": PIL.__version__,
        "numpy": numpy.__version__,
        "opencv": cv2.__version__,
        "tk_auth": "session cookie (self-healing login; legacy token file: %s)"
                   % os.path.exists(tok) + ("; live session file present" if os.path.exists(ses) else "; no session yet — first call will login"),
        "crops_logged": sum(1 for _ in open(os.path.join(CROPS_DIR, "manifest.jsonl"), encoding="utf-8")) if os.path.exists(os.path.join(CROPS_DIR, "manifest.jsonl")) else 0,
    }


@mcp.tool
def kws_search(query: str, rows: int = 50) -> dict:
    """Free keyword search over every transcript uploaded to Transkribus
    collection 2495613 (no credits). Supports trailing '*' wildcards.
    Returns per-page: docId, docTitle, matched words, pixel polygons,
    iiifBaseUrl (use with crop_region)."""
    from tk_pipeline import token, COLID
    url = (f"https://transkribus.eu/TrpServer/rest/search/fulltext?query="
           f"{urllib.parse.quote(query)}&collId={COLID}&start=0&rows={int(rows)}")
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + _quiet(token), **UA})
    r = _quiet(json.load, urllib.request.urlopen(req, timeout=60))
    hits = []
    for ph in (r.get("pageHits", {}) or {}).get("PageHit", []):
        if isinstance(ph, dict):
            wc = ph.get("wordCoords") or []
            hits.append({
                "docId": ph.get("docId"), "docTitle": ph.get("docTitle"),
                "words": sorted({w.split(":")[0] for w in wc}),
                "polygons": [w.split(":", 1)[1] for w in wc if ":" in w],
                "iiifBaseUrl": ph.get("iiifBaseUrl"),
            })
    return {"numResults": r.get("numResults"), "hits": hits}


@mcp.tool
def crop_region(base_id: str, x: int, y: int, w: int, h: int, scale: int = 3,
                purpose: str = "") -> dict:
    """Exact-pixel IIIF crop from an uploaded page (base_id = the 24-char ID
    from kws_search or a page.xml imgUrl). Region is native pixels; scale
    upscales with LANCZOS for reading. Saves under scratch/mcp_crops/ and
    logs to its manifest.jsonl (purpose string lands in the log)."""
    from PIL import Image
    url = f"https://files.transkribus.eu/iiif/2/{base_id}/{x},{y},{w},{h}/full/0/default.jpg"
    data = _quiet(urllib.request.urlopen, urllib.request.Request(url, headers=UA), timeout=90).read()
    stamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"crop_{stamp}.jpg"
    os.makedirs(CROPS_DIR, exist_ok=True)
    path = os.path.join(CROPS_DIR, name)
    open(path, "wb").write(data)
    im = Image.open(path)
    if scale and scale > 1:
        big = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
        big.save(path, quality=95)
        size = big.size
    else:
        size = im.size
    entry = {"ts": _now(), "base_id": base_id, "region": [x, y, w, h],
             "scale": scale, "native": list(im.size), "delivered": list(size),
             "file": path, "purpose": purpose}
    _log_crop(entry)
    return entry


@mcp.tool
def preprocess_image(path: str, method: str, params_json: str = "{}") -> dict:
    """Make a preprocessing VARIANT (witness): method in {clahe, bilateral,
    sauvola, otsu}; params_json e.g. '{"clip":2.0}' (see tools/preprocess.py).
    Output is saved beside the source with a method label in the filename and
    returned with its full label. A variant NEVER replaces the source image
    in the record; any reading from it must cite the label and pass controls."""
    from PIL import Image
    import preprocess as pp
    params = json.loads(params_json or "{}")
    im = Image.open(path)
    out, label = pp.apply(im, method, **params)
    root, ext = os.path.splitext(path)
    safe = label.replace("(", "_").replace(")", "").replace(",", "-").replace("=", "")
    out_path = f"{root}__{safe}{ext or '.jpg'}"
    out.save(out_path, quality=95)
    return {"source": path, "method_label": label, "output": out_path, "size": out.size}


@mcp.tool
def transkribus_read(path: str, title: str = "", model_id: int = 579509) -> dict:
    """Upload a page image and run Handwritten Text Recognition.
    COSTS ~1 CREDIT PER PAGE — do not call casually; prefer existing
    transcripts (page_witnesses) and kws_search first.
    model_id: 579509 = Text Titan II (default), 27457 = German_Kurrent_17th-18th,
    37789 = Early Kurrent M1 (untested here). Returns transcript lines +
    saves .txt/.page.xml beside the other results in scratch/tk_results/."""
    from tk_pipeline import read_image, MODEL, KURRENT_SPEC, EARLY_KURRENT
    known = {579509: MODEL, 27457: KURRENT_SPEC, 37789: EARLY_KURRENT}
    model = known.get(model_id, model_id)
    xml, lines = _quiet(read_image, path, title=title or None, model=model)
    base = os.path.join(WORKSPACE, "scratch", "tk_results", (title or os.path.splitext(os.path.basename(path))[0]))
    open(base + ".page.xml", "w", encoding="utf-8").write(xml)
    open(base + ".txt", "w", encoding="utf-8").write("\n".join(lines))
    return {"model_id": model, "lines": len(lines), "transcript": base + ".txt",
            "page_xml": base + ".page.xml", "preview": lines[:12]}


@mcp.tool
def page_witnesses(page_key: str, y: int, tolerance: int = 60) -> dict:
    """What every existing machine transcript says at a given y-coordinate on
    a page. page_key = transcript filename stem in scratch/tk_results/ (e.g.
    '03159_04_0011' finds all variants: Titan, kurrent27457, ...). Returns
    each witness's overlapping line text + coords, so word-level agreement
    between independent models can be compared without spending credits."""
    tkdir = os.path.join(WORKSPACE, "scratch", "tk_results")
    out = []
    for fn in sorted(os.listdir(tkdir)):
        if not fn.endswith(".page.xml") or not fn.startswith(page_key):
            continue
        stem = fn[:-len(".page.xml")]
        txt = open(os.path.join(tkdir, fn), encoding="utf-8").read()
        for m in re.finditer(r'<TextLine id="([^"]+)"[^>]*>\s*<Coords points="([^"]+)"/>(?:.*?)<Unicode>([^<]*)</Unicode>', txt, re.S):
            pts = [tuple(map(int, p.split(","))) for p in m.group(2).split()]
            ys = [p[1] for p in pts]
            if min(ys) - tolerance <= y <= max(ys) + tolerance:
                out.append({"witness": stem, "line": m.group(1),
                            "y_span": [min(ys), max(ys)],
                            "text": m.group(3).strip()})
    return {"page_key": page_key, "y": y, "witnesses": out}


@mcp.tool
def eye_test_inline() -> Image:
    """ONE-TIME route test: returns a small crop of the disputed 1703 line as
    INLINE image content. If the model on this route can display images, this
    arrives as a picture; if not, it arrives as a reference — which settles
    the vision question for good. (Crop is cut fresh from the public IIIF.)"""
    from PIL import Image as PILImage
    url = "https://files.transkribus.eu/iiif/2/JXKQUDSXOQEVCLJFWWVORHPL/500,740,1000,160/full/0/default.jpg"
    data = _quiet(urllib.request.urlopen, urllib.request.Request(url, headers=UA), timeout=90).read()
    p = os.path.join(CROPS_DIR, "eye_test_line.jpg")
    os.makedirs(CROPS_DIR, exist_ok=True)
    open(p, "wb").write(data)
    im = PILImage.open(p)
    im.resize((im.width * 2, im.height * 2), PILImage.LANCZOS).save(p, quality=95)
    return Image(p)


@mcp.tool
def browser_status() -> dict:
    """Is the RESEARCH browser (dedicated profile with Derek's paid-site
    logins) running? Never touches Derek's personal Chrome; no cookies are
    extracted — Chrome maintains its own sessions in the profile."""
    import browser_worker as bw
    return bw.status()


@mcp.tool
def browser_start() -> dict:
    """Launch the research browser (Chrome, dedicated profile, remote
    debugging). Derek logs into paid sites in it ONCE by hand (see
    tools/LOGIN_ONCE.md); sessions then persist for weeks."""
    import browser_worker as bw
    return bw.start()


@mcp.tool
def browser_navigate(url: str, wait: float = 3.0) -> dict:
    """Navigate the research browser (human-paced). Returns the page title."""
    import browser_worker as bw
    return bw.navigate(url, wait=wait)


@mcp.tool
def browser_read(css: str = "body", limit: int = 20000) -> dict:
    """Read visible text from the current research-browser page (or a CSS
    selector's element). This is how record results get into the record —
    with a screenshot for the citation."""
    import browser_worker as bw
    return bw.read_text(css=css, limit=limit)


@mcp.tool
def browser_screenshot(name: str = "") -> dict:
    """Save a PNG of the current research-browser page (scratch/browser_shots/).
    Evidence capture for the record's citation-with-image rule."""
    import browser_worker as bw
    return bw.screenshot(name=name)


@mcp.tool
def browser_evaluate(js: str):
    """Run JavaScript in the current research-browser page (clicks, form
    fills, scroll). Powerful; intended for the login recipes and precise
    element actions. Runs in Derek's research profile only."""
    import browser_worker as bw
    return bw.evaluate(js)


@mcp.tool
def ensure_logged_in(service: str) -> dict:
    """Self-healing re-login for a paid site from the OS vault (Windows
    Credential Manager). Returns {signed_in: true} or raises with the
    calibration note. Recipes are site-specific and marked DRAFT until
    calibrated live on first use."""
    import login_recipes as lr
    ok = lr.ensure_logged_in(service)
    return {"service": service, "signed_in": ok}


if __name__ == "__main__":
    mcp.run()
