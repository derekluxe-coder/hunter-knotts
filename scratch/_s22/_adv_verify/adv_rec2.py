import json
sp = r"C:\users\derek\hunter-knotts\record\sources.json"
d = json.load(open(sp, encoding="utf8"))
for s in d:
    if isinstance(s, dict) and "346_Jessamine" in s.get("id", ""):
        t = s.get("transcription") or ""
        i = t.find("HUNTER, HENRY")
        print("--- GENERAL INDEX 346 transcription, Hunter band ---")
        print(t[max(0, i - 400): i + 500])
        break

pp = r"C:\users\derek\hunter-knotts\record\persons.json"
pd = json.load(open(pp, encoding="utf8"))
plist = pd if isinstance(pd, list) else (pd.get("persons") or list(pd.values()))
for p in plist:
    if isinstance(p, dict) and p.get("id") == "P0056":
        print("\n--- P0056 ---")
        print(json.dumps(p, ensure_ascii=False, indent=1)[:1800])

print("\n--- any source already citing the archive.org typescript? ---")
for s in d:
    if isinstance(s, dict):
        b = json.dumps(s, ensure_ascii=False)
        if "jessaminecountyk" in b or "archive.org" in b.lower():
            print(s.get("id"), "|", (s.get("caption") or "")[:160])
