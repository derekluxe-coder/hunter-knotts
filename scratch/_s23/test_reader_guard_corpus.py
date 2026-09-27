"""Run reader_isolation's prompt/staging guard over EVERY real prompt.txt on disk (27 Sep 2026).

For each engine folder: stage what dispatch_multi.py stages (every .jpg in the
folder, with the names staged_name() gives them) -> the guard must PASS
(a refusal here is a false positive). Then stage the target alone, as the old
target-only dispatchers did -> every CONTROLLED prompt must be REFUSED and
every uncontrolled one must pass. Reads only; writes nothing.

    python scratch/_s23/test_reader_guard_corpus.py
"""
import glob, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from reader_isolation import staged_name, unstaged_prompt_refs  # noqa: E402

full_fp, n, ctrl, ctrl_refused, unc, unc_fp = [], 0, 0, 0, 0, []
for pf in sorted(glob.glob(str(ROOT / "scratch" / "**" / "prompt.txt"), recursive=True)):
    d = Path(pf).parent
    imgs = sorted(p.name for p in d.glob("*.jpg"))
    if "t1.jpg" not in imgs:
        continue                      # not an engine run folder
    n += 1
    text = open(pf, encoding="utf-8", errors="replace").read()
    staged = [staged_name(Path(i), len(imgs)) for i in imgs]
    if unstaged_prompt_refs(text, staged):
        full_fp.append((str(d.relative_to(ROOT)), unstaged_prompt_refs(text, staged), imgs))
    controlled = any(i.startswith("c") for i in imgs)
    target_only = unstaged_prompt_refs(text, [staged_name(Path("t1.jpg"), 1)])
    if controlled:
        ctrl += 1
        ctrl_refused += bool(target_only)
    else:
        unc += 1
        if target_only:
            unc_fp.append((str(d.relative_to(ROOT)), target_only))

print(f"engine run folders with a prompt: {n}")
print(f"  full image set staged -> refused (FALSE POSITIVES): {len(full_fp)}")
for x in full_fp[:10]:
    print("     ", x)
print(f"  controlled prompts, target alone staged -> refused: {ctrl_refused} of {ctrl}")
print(f"  uncontrolled prompts, target alone staged -> refused (FALSE POSITIVES): {len(unc_fp)} of {unc}")
for x in unc_fp[:10]:
    print("     ", x)
print(f"  scanned under {ROOT / 'scratch'}")
# an empty corpus proves nothing: a moved engine folder or a fresh clone
# without the run folders must FAIL, not certify a scan of nothing
floor_ok = n >= 500 and ctrl >= 400 and unc >= 100
if not floor_ok:
    print(f"  CORPUS TOO SMALL to certify anything (n={n}, controlled={ctrl}, uncontrolled={unc})")
ok = floor_ok and not full_fp and not unc_fp and ctrl_refused == ctrl
print("TEST", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
