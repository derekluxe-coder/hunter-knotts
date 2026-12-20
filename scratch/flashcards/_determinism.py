"""Re-run check: card bytes and manifest must be identical across runs."""
import hashlib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(HERE))


def snap():
    d = json.load(open(os.path.join(HERE, "deck.json"), encoding="utf-8"))
    on_disk = {}
    for c in d["cards"]:
        p = os.path.join(HERE, c["card_file"].replace("/", os.sep))
        on_disk[c["card_id"]] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    manifest = {c["card_id"]: c["card_sha1"] for c in d["cards"]}
    return manifest, on_disk


m1, d1 = snap()
print("manifest sha1 == file sha1 on disk, run 1:", m1 == d1)
subprocess.run([sys.executable, os.path.join(HERE, "build_deck.py")],
               cwd=WS, stdout=subprocess.DEVNULL, check=True)
m2, d2 = snap()
print("manifest sha1 == file sha1 on disk, run 2:", m2 == d2)
print("run1 card bytes == run2 card bytes      :", d1 == d2)
print("cards compared:", len(d1))
sys.exit(0 if (m1 == d1 == m2 == d2) else 1)
