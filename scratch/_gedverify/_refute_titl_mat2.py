import json, re, collections
srcs = json.load(open("record/sources.json", encoding="utf-8"))
if isinstance(srcs, dict): srcs = srcs.get("sources", srcs)
cap = {s["id"]: (s.get("caption") or s["id"]) for s in srcs}
def norm(c): return re.sub(r"[\r\n\t]+", " ", c).strip()

print("=== the two colliding pairs, FULL captions ===")
for a, b in [("media/323_1850_census_Jefferson_Twp_Henry_IN_p386_full.jpg",
              "media/324_1850_census_Jefferson_Twp_Henry_IN_lines1-25_Birkinbine_hh42_detail.jpg"),
             ("media/366_1851_final_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p328_distributees.jpg",
              "media/367_1851_settlement_Samuel_Hunter_estate_Jessamine_KY_Will_Book_H_p329_certificate.jpg")]:
    na, nb = norm(cap[a]), norm(cap[b])
    d = next((i for i in range(min(len(na), len(nb))) if na[i] != nb[i]), -1)
    print("\n--", a.split("/")[-1], "len", len(na))
    print("   ", repr(na[:260]))
    print("-- ", b.split("/")[-1], "len", len(nb))
    print("   ", repr(nb[:260]))
    print("   first divergence at char", d,
          "| would a 248-char cut (5.5.1 max) separate them?", d < 248)

print("\n=== what does a long caption LOOK like? longest 3 ===")
for s in sorted(srcs, key=lambda s: -len(norm(cap[s['id']])))[:3]:
    n = norm(cap[s["id"]])
    print("\n--", s["id"], "len", len(n))
    print("   HEAD:", repr(n[:200]))
    print("   TAIL:", repr(n[-160:]))

print("\n=== @S1@ example ===")
ged = open("scratch/_gedverify/_audited_59bd9eb.ged", encoding="utf-8").read().split("\n")
for i, L in enumerate(ged, 1):
    if L == "0 @S1@ SOUR":
        print("line", i, ":", L)
        for j in range(i, i + 4):
            print("line", j + 1 - 1 + 1 - 1, ":", ged[j]) if False else None
        print("line", i + 1, ":", ged[i])
        print("line", i + 2, ":", ged[i + 1])
        print("line", i + 3, ":", ged[i + 2])
        fid = ged[i + 2][7:]
        print("full caption:", repr(norm(cap[fid])))
        break

print("\n=== do truncated captions carry structured/citation content past the cut? ===")
# how many captions are >248 (i.e. could not fit a spec-legal TITL at all)
over248 = sum(1 for s in srcs if len(norm(cap[s["id"]])) > 248)
over200 = sum(1 for s in srcs if len(norm(cap[s["id"]])) > 200)
print("captions >200 chars:", over200, " >248 chars (5.5.1 TITL max):", over248,
      " of", len(srcs))
# how much would a 248 cut have saved
print("collisions that a 248-char cut would still produce:")
by = collections.defaultdict(list)
for s in srcs:
    n = norm(cap[s["id"]])
    t = n if len(n) <= 248 else n[:248].rsplit(" ", 1)[0] + "…"
    by[t].append(s["id"])
print("  ", sum(1 for v in by.values() if len(v) > 1), "colliding groups at 248")
