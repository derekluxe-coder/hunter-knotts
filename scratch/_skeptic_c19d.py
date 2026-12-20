"""End-to-end: can the salt (source path + region) be recovered from the card
image alone, so the dictionary attack on the filename is real and not
hypothetical?  Uses NO expect from deck.json -- only the repo's image files.
"""
import os, glob, hashlib, re, json
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
FC = r"C:\users\derek\hunter-knotts\scratch\flashcards"
REPO = r"C:\users\derek\hunter-knotts"
TARGET = "fcb7975ca2aa"

card = Image.open(os.path.join(FC, "cards", TARGET + ".jpg")).convert("L")
# the deck's public header says deck_scale x4; undo it
native = card.resize((card.width // 4, card.height // 4), Image.LANCZOS)
t = np.asarray(native, dtype=np.float64)
th, tw = t.shape
print("card", card.size, "-> native patch", (tw, th))

# attacker's candidate pool: every jpg in the repo's scratch/snap/deploy trees
pool = []
for root in ("scratch", "snap", "deploy"):
    pool += glob.glob(os.path.join(REPO, root, "**", "*.jpg"), recursive=True)
pool = [p for p in pool if "flashcards" not in p.replace("\\", "/")]
print("candidate source images in repo:", len(pool))

t0 = t - t.mean()
tn = np.sqrt((t0 * t0).sum())
best = (None, None, -2.0)
for p in pool:
    try:
        im = Image.open(p).convert("L")
    except Exception:
        continue
    if im.width < tw or im.height < th:
        continue
    a = np.asarray(im, dtype=np.float64)
    H, W = a.shape
    # FFT normalised cross-correlation
    F = np.fft.rfft2(a, s=(H, W))
    G = np.fft.rfft2(t0[::-1, ::-1], s=(H, W))
    num = np.fft.irfft2(F * G, s=(H, W))
    ones = np.ones_like(t0)
    O = np.fft.rfft2(ones, s=(H, W))
    s1 = np.fft.irfft2(F * np.conj(np.fft.rfft2(ones[::-1, ::-1] * 0 + 1, s=(H, W))), s=(H, W))
    s1 = np.fft.irfft2(F * np.fft.rfft2(ones[::-1, ::-1], s=(H, W)), s=(H, W))
    F2 = np.fft.rfft2(a * a, s=(H, W))
    s2 = np.fft.irfft2(F2 * np.fft.rfft2(ones[::-1, ::-1], s=(H, W)), s=(H, W))
    n = tw * th
    var = s2 - (s1 * s1) / n
    var[var < 1e-6] = 1e-6
    ncc = num / (np.sqrt(var) * tn + 1e-9)
    valid = ncc[th - 1:H, tw - 1:W]
    i = int(np.argmax(valid))
    y, x = divmod(i, valid.shape[1])
    v = float(valid[y, x])
    if v > best[2]:
        best = (p, (x, y), v)

p, (x, y), v = best
rel = os.path.relpath(p, REPO).replace("\\", "/")
print("recovered source:", rel)
print("recovered region:", [x, y, tw, th], " ncc=%.4f" % v)

# now invert the filename with a repo-prose wordlist
words = set()
for pat in ("*.md", "record/*.md", "tools/*.py", ".claude/*.md"):
    for f in glob.glob(os.path.join(REPO, pat)):
        try:
            txt = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for w in re.findall(r"[A-Za-z][A-Za-z'-]{1,20}", txt):
            words.update((w, w.lower(), w.capitalize()))
pre = rel + "|" + ",".join(str(q) for q in [x, y, tw, th]) + "|"
hit = [w for w in words
       if "fc" + hashlib.sha1((pre + w).encode()).hexdigest()[:10] == TARGET]
print("wordlist:", len(words), " -> filename inverts to:", hit)
