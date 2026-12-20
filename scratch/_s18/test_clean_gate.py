"""Break-test publish.py's clean-tree gate filter.

Replicates the exact filter from publish.py step [8] and drives it with both
real dirt and this-run's-own-output, so the two must be told apart.
"""
import os

_DERIVED = {"deploy_manifest.json", ".tool_hashes.json", "VALIDATION.txt",
            ".last_scorecard.json", "RESUME.md", "completion.json",
            "persons_joined.json", "hunter-knotts.ged"}
_SYNCED_PREFIXES = ("deploy/main/record/", "deploy/share/record/")
_RENDERED = ("deploy/main/index.html", "deploy/main/database.html",
             "deploy/share/index.html", "deploy/share/database.html")


def _is_own_output(rel):
    rel = rel.replace("\\", "/")
    return rel.startswith(_SYNCED_PREFIXES) or rel in _RENDERED


def blocks(porcelain_line):
    rel = porcelain_line[3:].strip().strip('"')
    if os.path.basename(rel) in _DERIVED:
        return False
    return not _is_own_output(rel)


CASES = [
    # (porcelain line, must_block, why)
    (" M deploy/main/record/priorities.json", False, "step-3 sync of record/"),
    (" M deploy/share/record/priorities.json", False, "step-3 sync of record/"),
    (" M deploy/main/index.html", False, "step-2 render"),
    (" M deploy/share/database.html", False, "step-2 render"),
    (" M deploy/main/record/VALIDATION.txt", False, "derived, already excluded"),
    (" M deploy/main/record/hunter-knotts.ged", False, "derived"),

    (" M record/priorities.json", True, "REAL INPUT DIRT - the same basename as "
                                       "a synced copy, and it must still abort"),
    (" M record/persons.json", True, "real record dirt"),
    ("?? record/_stray.json", True, "untracked record file"),
    (" M publish.py", True, "root script"),
    (" M tools/route.py", True, "tools/"),
    ("?? deploy/main/media/999_new_capture.jpg", True,
     "a NEW CAPTURE is payload, not output - must still abort"),
    ("?? deploy/main/mediacat/999_t.jpg", True, "thumbnail payload"),
]

fails = 0
for line, must_block, why in CASES:
    got = blocks(line)
    ok = (got == must_block)
    if not ok:
        fails += 1
    print(f"  {'PASS' if ok else 'FAIL'} | blocks={str(got):5s} want={str(must_block):5s} "
          f"| {line[3:]:42s} {why}")

print()
print("ALL PASS" if not fails else f"{fails} FAILURE(S)")
print("\nThe load-bearing case is record/priorities.json vs "
      "deploy/*/record/priorities.json:")
print("  same basename, opposite verdicts -> basename matching could not have "
      "done this, which is why the fix is by path prefix.")
