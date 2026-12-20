import json,re,html,random
raw=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
cur=None;titl={}
for l in raw:
    m=re.match(r"^0 (@S\d+@) SOUR$",l)
    if m: cur=m.group(1);continue
    if l.startswith("0 "): cur=None;continue
    if cur and l.startswith("1 TITL "): titl[cur]=l[7:]
src=json.load(open("record/sources.json",encoding="utf-8"))
inv={f"@S{i+1}@":s for i,s in enumerate(src)}
tails={}
for p,t in titl.items():
    if not t.endswith("…"): continue
    o=html.unescape(re.sub(r"[\r\n\t]+"," ",inv[p].get("caption") or "").strip())
    tails[p]=o[len(t)-1:]
# how much of the discarded text carries genealogical substance?
KEY=r"\b(born|birth|baptis|married|marriage|died|death|buried|burial|son of|daughter of|wife of|husband|widow|aged?|age \d|heirs?|estate|will|dower|admin|census|deed|\d{4})\b"
sub=[p for p,t in tails.items() if re.search(KEY,t,re.I)]
CAPS=r"\b[A-Z][A-Z'\-]{3,}\b"
names=[p for p,t in tails.items() if re.search(CAPS,t)]
print("truncated captions                     :",len(tails))
print("discarded tail contains evidence words :",len(sub),"(%.0f%%)"%(100*len(sub)/len(tails)))
print("discarded tail contains ALLCAPS name   :",len(names),"(%.0f%%)"%(100*len(names)/len(tails)))
tot=sum(len(t) for t in tails.values())
print("total discarded                        :",tot)
print("discarded in tails w/ evidence words   :",sum(len(tails[p]) for p in sub))
print()
random.seed(7)
for p in random.sample(sorted(tails),5):
    print(p,"discards %d chars:"%len(tails[p]),repr(tails[p][:160]))
