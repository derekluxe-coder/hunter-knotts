#!/usr/bin/env python3
"""
netlify.py — the deploy step that was never in the pipeline.

WHY THIS EXISTS
Until 1 Sep 2026, `publish.py --deploy` built and gated both site trees and
then STOPPED. The actual upload to Netlify happened inside a proprietary
browser connector, outside every check in this project. By this project's own
standard (RESUME rule 12: "a rule that is only prose is not a rule"), the rule
"never deploy without --verify-live afterwards" was unenforceable — the deploy
itself was invisible to the pipeline. Derek approved wiring the upload in.

This script uploads a site tree with the Netlify REST API's digest method:
  1. hash every file (SHA-1, which is what the API uses for dedup),
  2. POST the {path: hash} map to create a deploy,
  3. upload only the files the API marks "required" (unchanged files are
     reused from the previous deploy — a normal round uploads only what moved),
  4. poll until the deploy is ready, then report.

No connector, no CLI install, no browser. One token in the environment:
  NETLIFY_AUTH_TOKEN   create at app.netlify.app -> User settings -> Applications
                       -> Personal access tokens -> Generate new token

usage:  python netlify.py <tree> <main|share>      (called by publish.py --deploy)
        python netlify.py <tree> <main|share> --dry-run   (resolve sites only)
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.netlify.com/api/v1"
SITE_HINTS = {"main": "dmhtree.netlify.app", "share": "dmhtree-share.netlify.app"}
# Files the API may create itself, or that never carry content.
SKIP_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}


def token():
    t = os.environ.get("NETLIFY_AUTH_TOKEN") or os.environ.get("HK_NETLIFY_TOKEN")
    if not t:
        sys.exit(
            "netlify.py: no NETLIFY_AUTH_TOKEN in the environment.\n"
            "  Create one at app.netlify.app -> User settings -> Applications ->\n"
            "  Personal access tokens, then set it for this session:\n"
            "      set NETLIFY_AUTH_TOKEN=<token>        (Windows cmd)\n"
            "      export NETLIFY_AUTH_TOKEN=<token>     (bash)\n"
            "  Nothing has been deployed. The pipeline stopped before the upload."
        )
    return t


def call(method, url, tok, body=None, raw=None, tries=3):
    """One API request with retries. body is JSON; raw is bytes."""
    for attempt in range(tries):
        data = raw if raw is not None else (
            json.dumps(body).encode() if body is not None else None)
        headers = {"Authorization": f"Bearer {tok}"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if raw is not None:
            headers["Content-Type"] = "application/octet-stream"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                text = r.read().decode("utf-8", "replace")
                return r.status, json.loads(text) if text.strip() else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            if e.code in (401, 403):
                sys.exit(f"netlify.py: token rejected ({e.code}) — {detail}")
            if e.code < 500 and attempt == tries - 1:
                raise
            last = f"HTTP {e.code}: {detail}"
        except Exception as e:
            last = str(e)
        if attempt < tries - 1:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"netlify.py: {method} {url} failed after {tries} tries — {last}")


def resolve_site(which, tok):
    """Find the site id by its live domain. Discovery, not memory (verify.py rule)."""
    env_override = os.environ.get(f"HK_NETLIFY_SITE_ID_{which.upper()}")
    if env_override:
        return env_override
    status, sites = call("GET", API + "/sites?filter=all", tok)
    hint = SITE_HINTS[which]
    matches = [s for s in sites
               if hint in (s.get("default_domain") or "")
               or hint in ",".join(s.get("domain_aliases") or [])]
    if len(matches) != 1:
        names = [s.get("name") for s in sites][:40]
        sys.exit(f"netlify.py: expected exactly one site matching {hint}, "
                 f"found {len(matches)}. Sites visible to this token: {names}. "
                 f"If the site is under a different Netlify account, set "
                 f"HK_NETLIFY_SITE_ID_{which.upper()} to its site id.")
    s = matches[0]
    print(f"    site '{s.get('name')}' ({s.get('default_domain')}) id {s['id']}")
    return s["id"]


def deploy(tree, which, tok, dry_run=False):
    print(f"\n  [{which}] uploading {tree}")
    site_id = resolve_site(which, tok)
    if dry_run:
        print("    --dry-run: site resolved, no files uploaded")
        return

    files = {}
    for dirpath, _, names in os.walk(tree):
        for n in names:
            if n in SKIP_NAMES:
                continue
            p = os.path.join(dirpath, n)
            rel = os.path.relpath(p, tree).replace(os.sep, "/")
            files[rel] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    if not files:
        sys.exit(f"netlify.py: {tree} is empty — refusing to deploy an empty site")

    status, dep = call("POST", f"{API}/sites/{site_id}/deploys", tok,
                       {"files": files, "async": False})
    deploy_id = dep.get("id")
    # The API's "required" array carries the SHA-1 DIGESTS of the files it
    # wants, not their paths (the first live run assumed paths and died on
    # "API asked for <40 hex chars>"). Invert the map to get back to paths.
    inv = {}
    for rel_path, sha in files.items():
        inv.setdefault(sha, rel_path)
    required = []
    for r in dep.get("required") or []:
        required.append(inv.get(r, r) if len(r) == 40 and inv.get(r) else r)
    print(f"    deploy {deploy_id} created: {len(files)} files, "
          f"{len(required)} to upload")

    for i, rel in enumerate(required, 1):
        path = os.path.join(tree, rel.replace("/", os.sep))
        if not os.path.exists(path):
            sys.exit(f"netlify.py: API asked for {rel} but it is not in the tree")
        call("PUT", f"{API}/deploys/{deploy_id}/files/{urllib.parse.quote(rel)}",
             tok, raw=open(path, "rb").read())
        if i % 25 == 0 or i == len(required):
            print(f"      uploaded {i}/{len(required)}")

    for _ in range(60):
        status, d = call("GET", f"{API}/deploys/{deploy_id}", tok)
        if d.get("state") in ("ready", "error"):
            break
        time.sleep(2)
    if d.get("state") != "ready":
        sys.exit(f"netlify.py: deploy {deploy_id} finished in state "
                 f"'{d.get('state')}' — NOT live. "
                 f"Check the Netlify deploys log for {which}.")
    print(f"    LIVE at {d.get('ssl_url') or d.get('url')}  (deploy {deploy_id})")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tree, which = sys.argv[1], sys.argv[2]
    if which not in SITE_HINTS:
        sys.exit(f"netlify.py: site must be 'main' or 'share', got {which!r}")
    if not os.path.isdir(tree):
        sys.exit(f"netlify.py: {tree} is not a directory")
    tok = token()
    dry_run = "--dry-run" in sys.argv
    deploy(tree, which, tok, dry_run)
    print("    done." if not dry_run else "")


if __name__ == "__main__":
    main()
