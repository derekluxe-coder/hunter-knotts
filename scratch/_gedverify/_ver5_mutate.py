# -*- coding: utf-8 -*-
# Sandbox only: rewrite P0175's name in the COPIED tree so it falls out of the
# 'nee' tier and yields _given == 'Walker)' -- the exact precondition the
# finding says crashes the build.
import json, io
p = r"scratch/_gedverify/_ver5_tree/record/persons.json"
d = json.load(open(p, encoding="utf-8"))
n = 0
for x in d:
    if x["id"] == "P0175":
        print("before:", repr(x["name"]), "ahn=", x["ahn"])
        x["name"] = "Josephine Waits (b. Walker)"
        print("after :", repr(x["name"]),
              " _given=", repr(x["name"].split(",")[0].split()[-1]))
        n += 1
json.dump(d, io.open(p, "w", encoding="utf-8", newline="\n"),
          ensure_ascii=False, indent=1)
print("mutated", n, "person(s) in the SANDBOX copy only")
