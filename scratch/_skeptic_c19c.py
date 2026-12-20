"""Is the card id actually opaque, or is it an invertible hash of a
low-entropy answer?  Threat model: someone who has the repo (so they can
recover source path + region by matching the card, which is a byte-identical
re-cut of the source) and a wordlist.  No deck.json used for the answer."""
import json, os, hashlib, re, glob

FC = r"C:\users\derek\hunter-knotts\scratch\flashcards"
REPO = r"C:\users\derek\hunter-knotts"

# ---- wordlist harvested from repo prose only (no deck.json, no expects) ----
words = set()
pats = [os.path.join(REPO, "*.md"), os.path.join(REPO, "record", "*.md"),
        os.path.join(REPO, "tools", "*.py"), os.path.join(REPO, ".claude", "*.md")]
for pat in pats:
    for f in glob.glob(pat):
        try:
            t = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for w in re.findall(r"[A-Za-z][A-Za-z'-]{1,20}", t):
            words.add(w)
            words.add(w.lower())
            words.add(w.capitalize())
# plus every 1-4 digit number and dd-dd form, for the numeric answers
for i in range(0, 2100):
    words.add(str(i))
for a in range(1, 100):
    for b in range(1, 100):
        words.add("%d-%d" % (a, b))
print("wordlist size:", len(words))

d = json.load(open(os.path.join(FC, "deck.json"), encoding="utf-8"))
cracked, uncracked = [], []
for r in d["cards"]:
    cid = r["card_id"]
    # attacker-known salt: source path + region (recoverable from the repo,
    # since the card is a byte-identical crop of a repo source image)
    pre = r["source"]["recorded_path"] + "|" + \
        ",".join(str(v) for v in r["region_native"]) + "|"
    hit = None
    for w in words:
        if "fc" + hashlib.sha1((pre + w).encode("utf-8")).hexdigest()[:10] == cid:
            hit = w
            break
    if hit is not None:
        cracked.append((cid, hit, hit == r["expect"]))
    else:
        uncracked.append(cid)

print("cards:", len(d["cards"]))
print("filenames inverted to the correct answer by dictionary attack:",
      sum(1 for c in cracked if c[2]))
print("not inverted:", len(uncracked))
print("sample of recovered answers:", [(c[0], c[1]) for c in cracked[:5]])
