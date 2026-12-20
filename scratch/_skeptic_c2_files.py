import hashlib, json, os
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FC = os.path.join(WS, "scratch", "flashcards")
d = json.load(open(os.path.join(FC, "deck.json"), encoding="utf-8"))
miss = badsha = misseye = misssrc = badsrc = 0
for c in d["cards"]:
    p = os.path.join(FC, c["card_file"].replace("/", os.sep))
    if not os.path.exists(p):
        miss += 1
    elif hashlib.sha1(open(p, "rb").read()).hexdigest() != c["card_sha1"]:
        badsha += 1
    if not os.path.exists(os.path.join(FC, c["eye_file"].replace("/", os.sep))):
        misseye += 1
    s = os.path.join(WS, c["source"]["recorded_path"].replace("/", os.sep))
    if not os.path.exists(s):
        misssrc += 1
    elif hashlib.sha256(open(s, "rb").read()).hexdigest() != c["source_sha256"]:
        badsrc += 1
print("cards:", len(d["cards"]))
print("card files missing:", miss, " card_sha1 mismatches:", badsha)
print("eye files missing:", misseye)
print("source files missing:", misssrc, " source_sha256 mismatches:", badsrc)
print("card jpgs on disk:", len(os.listdir(os.path.join(FC, "cards"))))
print("eye jpgs on disk :", len(os.listdir(os.path.join(FC, "eye"))))
