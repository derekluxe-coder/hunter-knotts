import re, os, json, collections
G = r"record/hunter-knotts.ged"
L = open(G, encoding="utf-8").read().split("\n")[:-1]

print("[A] embedded OBJE structures:", sum(1 for x in L if x == "1 OBJE"),
      "| level-2 FORM lines:", sum(1 for x in L if x.startswith("2 FORM ")),
      "| MEDI lines:", sum(1 for x in L if " MEDI " in x))
print("[B] DATE lines whose value is not a legal DATE_VALUE:",
      [(i, L[i-1]) for i, x in enumerate(L, 1) if x.startswith("2 DATE /")])
print("[C] INDI NAME lines with a slash count != 2:",
      [(i, x) for i, x in enumerate(L, 1) if x.startswith("1 NAME ") and x.count("/") != 2 and i != 11])
bad = [(i, x) for i, x in enumerate(L, 1)
       if x.startswith("1 NAME ") and i != 11 and re.search(r"[,()\[\]0-9]", x[7:])]
print("[D] INDI NAME values violating NAME_TEXT (commas/numbers/special chars):", len(bad))
print("[E] PLAC values longer than 120 chars:",
      [(i, len(x) - 7) for i, x in enumerate(L, 1) if x.startswith("2 PLAC ") and len(x) - 7 > 120])
fl = [(i, x[7:]) for i, x in enumerate(L, 1) if x.startswith("2 FILE ")]
print("[F] FILE values longer than 30 chars:", sum(1 for i, v in fl if len(v) > 30),
      "of", len(fl), "| longest:", max(len(v) for i, v in fl))
nonfile = [(i, v) for i, v in fl if not v.startswith("media/")]
missing = [(i, v) for i, v in fl if v.startswith("media/")
           and not os.path.exists(os.path.join("deploy/main", v))]
print("[G] FILE values that are not file paths:", len(nonfile), "| e.g.", nonfile[:3])
print("    media/ paths with no file anywhere:", len(missing), "| ", [v for i, v in missing])
print("    record/media exists:", os.path.exists("record/media"),
      "| deploy/main/record/media exists:", os.path.exists("deploy/main/record/media"))
d = set(re.findall(r"^0 (@S\d+@) SOUR$", "\n".join(L), re.M))
u = set(x[7:] for x in L if x.startswith("2 SOUR "))
print("[H] SOUR records:", len(d), "| cited:", len(d & u), "| never cited:", len(d - u))
