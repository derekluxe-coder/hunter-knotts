import re
G = open("record/hunter-knotts.ged", encoding="utf-8").read().split("\n")
living = ["P0001","P0002","P0003","P0005"]

# role of each living person inside every FAM record
cur=None; roles={p:[] for p in living}
for i,l in enumerate(G,1):
    m=re.match(r"^0 @(F\d+)@ FAM$",l)
    if m: cur=m.group(1); continue
    if l.startswith("0 "): cur=None; continue
    if cur:
        m2=re.match(r"^1 (HUSB|WIFE|CHIL) @(\w+)@$",l)
        if m2 and m2.group(2) in roles:
            roles[m2.group(2)].append((m2.group(1),cur,i))
print("--- structural role of each 'SEX U' person, as published in the SAME file ---")
for p in living:
    print(f"{p}: {roles[p]}")
print()
print("--- header/SUBM block, lines 1-15 ---")
for i in range(1,16): print(f"{i}: {G[i-1]}")
print()
# what the parity rule WOULD have emitted
print("--- what build.py's own parity rule yields for these ahn numbers ---")
for p,a in zip(living,[1,2,3,5]):
    s = "M" if a==1 else ("M" if a%2==0 else "F")
    print(f"  {p} ahn={a} -> parity sex {s}")
