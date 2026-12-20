import sys, os
sys.path.insert(0, r"C:\users\derek\hunter-knotts\scratch\flashcards")
os.chdir(r"C:\users\derek\hunter-knotts")
import build_deck as B

print("EXCLUDE_SUBSTR =", B.EXCLUDE_SUBSTR)
tests = [
    "scratch/matricula/216_folio97_1777.jpg",
    r"scratch\matricula\216_folio97_1777.jpg",
    r"C:\Users\derek\hunter-knotts\scratch\matricula\216_folio97_1777.jpg",
    "C:/Users/derek/hunter-knotts/scratch/matricula/216_folio97_1777.jpg",
    "scratch/mcp_crops/crop_20260910_170847.jpg",
    "scratch/jess_pr_FG_img644.jpg",
]
for t in tests:
    rel = B.rel_to_ws(t)
    low = "/" + (rel or "").lower()
    fired = any(x in low for x in B.EXCLUDE_SUBSTR)
    print("  excluded=%-5s  rel=%-55s  <- %s" % (fired, rel, t))
