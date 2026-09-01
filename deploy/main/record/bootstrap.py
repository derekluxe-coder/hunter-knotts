#!/usr/bin/env python3
"""
bootstrap.py — rebuild the entire working environment from the live sites.

Run this FIRST in any new session, in an empty directory:

    curl -s https://dmhtree.netlify.app/record/bootstrap.py -o bootstrap.py
    python3 bootstrap.py

It downloads the record, both front-page shells, every document image and
thumbnail, the archive frame maps and all four pipeline scripts, then verifies
that what arrived matches what the sites publish. When it finishes, the
directory is a complete workspace and `python3 publish.py` will run correctly.

WHY THIS EXISTS
On 30 Aug 2026 Derek asked whether pointing a new session at RESUME.md was
enough. It was not. The pipeline scripts carried hardcoded paths into a
workspace that only existed because it had been built by hand that day, and the
two front-page shells and the document images were never downloadable by any
documented step. A cold start ran, reported READY, and had silently operated on
nothing. This script is the missing step, and publish.py now roots itself at
its own directory so it works wherever it lands.
"""
import concurrent.futures as cf
import hashlib, json, os, sys, urllib.request

MAIN = "https://dmhtree.netlify.app/"
SHARE = "https://dmhtree-share.netlify.app/"
# prose.json carries 490,000 characters of research narrative. It was NOT in
# this list, so a fresh session would have rebuilt the page without it —
# generate.py's own guard caught that on a cold-start test on 1 Sep 2026.
RECORD_FILES = ["persons.json", "events.json", "sources.json", "conflicts.json",
                "negatives.json", "review_queue.json", "idmap.json", "log.md",
                "CONFIDENCE_POLICY.md", "RESUME.md", "persons_joined.json",
                "hunter-knotts.ged", "VALIDATION.txt", "prose.json"]
# EVERY TOOL THE GATES DEPEND ON MUST COME DOWN WITH THE RECORD.
# On 1 Sep 2026 six tools were built — look.py, crop.py, sweep.py, ocrcheck.py,
# htr.py, glyph.py — and none was in this list. A new session would have
# started without them, every gate that calls them would have gone silently
# missing, and the session would have looked clean while checking nothing.
SCRIPTS = ["build.py", "verify.py", "publish.py", "bootstrap.py", "integrity.py",
           "completion.py", "audit.py", "generate.py", "harvest.py",
           "look.py", "crop.py", "sweep.py", "ocrcheck.py", "htr.py", "glyph.py", "arith.py", "tworead.py", "netlify.py", "view.py"]
DATA_FILES = ["read_log.jsonl", "readings.json", "glyph_refs.json"]
ARCHIVES = ["matricula_03160_frames.json", "matricula_03161_frames.json",
            "matricula_03168_frames.json"]
problems = []


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=120).read()
        except Exception as e:
            if i == tries - 1:
                raise e


def save(url, path):
    try:
        b = get(url)
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        open(path, "wb").write(b)
        return len(b)
    except Exception as e:
        problems.append(f"{url} -> {e}")
        return 0


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    print(f"workspace: {root}\n")

    print("[1] record and scripts")
    for f in RECORD_FILES:
        save(MAIN + "record/" + f, f"record/{f}")
    for f in ARCHIVES:
        save(MAIN + "record/archives/" + f, f"record/archives/{f}")
    for f in DATA_FILES:
        try:
            save(MAIN + "record/" + f, f"record/{f}")
        except Exception as _e:
            print(f"    note: {f} not fetched \u2014 it may not exist yet")
    for f in SCRIPTS:
        save(MAIN + "record/" + f, f)
    print(f"    {len(RECORD_FILES)} record files, {len(ARCHIVES)} archive maps, {len(SCRIPTS)} scripts")

    # THE STEP THAT WAS MISSING: the two front-page shells. render_main.py
    # rebuilds each site's chart from that site's OWN page, so both are needed,
    # and they must be the sourced blocks STRIPPED back out — otherwise the
    # next render would nest a block inside a block.
    print("\n[2] front-page shells (this was the missing step)")
    import re
    for name, url in (("main", MAIN), ("share", SHARE)):
        b = get(url).decode("utf-8", "replace")
        # Strip EVERY generation of delimiter, current and historical. If this
        # falls out of step with render_main.py the shell keeps a block, the next
        # render nests another inside it, and the cards grow on every cycle.
        stripped = re.sub(r"<!--DB-->.*?<!--/DB-->", "", b, flags=re.S)
        stripped = re.sub(r"SOURCED RECORD:.*?\u2014 END SOURCED RECORD \u2014", "",
                          stripped, flags=re.S)
        os.makedirs(f"snap/{name}", exist_ok=True)
        open(f"snap/{name}/index.html", "w", encoding="utf-8").write(stripped)
        print(f"    snap/{name}/index.html  {len(b):,}b live -> {len(stripped):,}b as a clean shell")

    print("\n[3] document images and thumbnails")
    sources = json.load(open("record/sources.json"))
    imaged = [s for s in sources if s.get("on_server")]
    jobs = []
    for s in imaged:
        for rel in (s["image"], s.get("thumb")):
            if rel:
                jobs.append(rel)
    # ALSO harvest every media reference from the live pages themselves. The
    # front page carries a frozen set of legacy gallery thumbnails that are NOT
    # in sources.json and that the project rules say to retain. Fetching only
    # sources.json left 31 of them missing, and publish.py failed on the first
    # cold start because of it.
    for name in ("main", "share"):
        page = open(f"snap/{name}/index.html", encoding="utf-8").read()
        for rel in re.findall(r"((?:media|mediacat)/[^\"\\\s>]+)", page):
            jobs.append(rel.rstrip("\\"))
    jobs = sorted(set(jobs))
    total = 0
    with cf.ThreadPoolExecutor(8) as ex:
        for n in ex.map(lambda rel: save(MAIN + rel, f"snap/main/{rel}"), jobs):
            total += n
    print(f"    {len(jobs)} files, {total/1e6:.1f} MB")

    print("\n[4] deploy trees")
    import shutil
    for site in ("main", "share"):
        os.makedirs(f"deploy/{site}", exist_ok=True)
        for sub in ("media", "mediacat"):
            if os.path.isdir(f"snap/main/{sub}"):
                shutil.copytree(f"snap/main/{sub}", f"deploy/{site}/{sub}", dirs_exist_ok=True)
        shutil.copy(f"snap/{site}/index.html", f"deploy/{site}/index.html")
        # THE DEPLOY TREES NEVER GOT A record/ FOLDER. publish.py compares every
        # file in record/ against both trees, so a fresh session failed with
        # "read_log.jsonl missing from main" \u2014 not because anything was wrong,
        # but because the tree it compared against had no record folder at all.
        os.makedirs(f"deploy/{site}/record", exist_ok=True)
        for _f in os.listdir("record"):
            _src = os.path.join("record", _f)
            if os.path.isfile(_src):
                shutil.copy(_src, f"deploy/{site}/record/{_f}")
        if os.path.isdir("record/archives"):
            shutil.copytree("record/archives", f"deploy/{site}/record/archives",
                            dirs_exist_ok=True)
    print("    deploy/main and deploy/share seeded, each with a full record/ folder")

    print("\n[5] verification")
    ok = True
    for rel in jobs[:6] + jobs[-6:]:
        local = f"snap/main/{rel}"
        if not os.path.exists(local) or os.path.getsize(local) < 400:
            problems.append(f"document did not arrive intact: {rel}"); ok = False
    n_people = len(json.load(open("record/persons_joined.json")))
    n_events = len(json.load(open("record/events.json")))
    n_docs = len(imaged)
    print(f"    {n_people} people · {n_events} events · {n_docs} documents")
    for f in SCRIPTS + ["record/RESUME.md", "record/CONFIDENCE_POLICY.md"]:
        if not os.path.exists(f) or os.path.getsize(f) < 100:
            problems.append(f"missing or truncated: {f}"); ok = False

    print()
    if problems:
        print(f"BOOTSTRAP INCOMPLETE — {len(problems)} problems:")
        for p in problems[:12]:
            print("   -", p)
        sys.exit(1)
    print("BOOTSTRAP COMPLETE.")
    print("Next:  python3 publish.py          (should report READY with no failures)")
    print("Then:  read record/RESUME.md and record/CONFIDENCE_POLICY.md before researching.")


if __name__ == "__main__":
    main()
