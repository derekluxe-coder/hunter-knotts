import json
p = json.load(open("record/persons.json", encoding="utf-8"))
for x in p:
    s = json.dumps(x)
    if "ontgomery" in s:
        print(json.dumps(x, indent=1)[:1500])
        print("-" * 60)
