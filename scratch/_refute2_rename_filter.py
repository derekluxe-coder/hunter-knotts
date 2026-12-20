import subprocess, os, sys

_DERIVED = {"deploy_manifest.json", ".tool_hashes.json", "VALIDATION.txt",
            ".last_scorecard.json", "RESUME.md", "completion.json",
            "persons_joined.json", "hunter-knotts.ged"}
_SYNCED_PREFIXES = ("deploy/main/record/", "deploy/share/record/")
_RENDERED = ("deploy/main/index.html", "deploy/main/database.html",
             "deploy/share/index.html", "deploy/share/database.html")


def _is_own_output(rel):
    rel = rel.replace("\\", "/")
    return rel.startswith(_SYNCED_PREFIXES) or rel in _RENDERED


raw = subprocess.run(["git", "-C", sys.argv[1], "status", "--porcelain", "--",
                      "record", "deploy", "tools", ":(glob)*.py"],
                     capture_output=True, text=True).stdout or ""
for l in raw.splitlines():
    p = l[3:].strip().strip('"')
    keep = (l.strip() and os.path.basename(p) not in _DERIVED
            and not _is_own_output(p))
    print(("KEPT   " if keep else "DROPPED"), repr(l), "| parsed =", repr(p))
