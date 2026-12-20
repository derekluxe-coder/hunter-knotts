"""Read-only probe: runs publish.py step [8]'s exact dirt filter against a
synthetic fixture repo (/tmp/gt1) to see what the gate does and does not catch.
Skeptic session, 17 Sep 2026. Touches nothing in this repo."""
import subprocess, os, sys

BUILD = "C:/Users/derek/AppData/Local/Temp/gt1"
_DERIVED = {"deploy_manifest.json", ".tool_hashes.json", "VALIDATION.txt",
            ".last_scorecard.json", "RESUME.md", "completion.json",
            "persons_joined.json", "hunter-knotts.ged"}
_SYNCED_PREFIXES = ("deploy/main/record/", "deploy/share/record/")
_RENDERED = ("deploy/main/index.html", "deploy/main/database.html",
             "deploy/share/index.html", "deploy/share/database.html")


def _is_own_output(rel):
    rel = rel.replace("\\", "/")
    return rel.startswith(_SYNCED_PREFIXES) or rel in _RENDERED


def run(pathspec, label, use_own_output=True):
    out = subprocess.run(["git", "-C", BUILD, "status", "--porcelain", "--"] + pathspec,
                         capture_output=True, text=True).stdout or ""
    raw = [l for l in out.splitlines() if l.strip()]
    kept = [l for l in raw
            if os.path.basename(l[3:].strip().strip('"')) not in _DERIVED
            and not (use_own_output and _is_own_output(l[3:].strip().strip('"')))]
    dropped = [l for l in raw if l not in kept]
    print("--- %s  pathspec=%s  own-output-exclusion=%s" % (label, pathspec, use_own_output))
    for l in raw:
        print("      %-45s %s" % (l, "DROPPED" if l in dropped else "ABORTS"))
    print("    VERDICT: %s" % ("ABORT" if kept else "DEPLOYS (gate passes)"))
    print()


run(["record", "deploy", "tools", "*.py"], "PRE-17-SEP (both weakenings absent)", use_own_output=False)
run(["record", "deploy", "tools", ":(glob)*.py"], "AFTER FIX 1 ONLY (glob pathspec)", use_own_output=False)
run(["record", "deploy", "tools", ":(glob)*.py"], "TODAY (glob + own-output)", use_own_output=True)
