import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts\record"
pj = json.load(open(R+r"\persons_joined.json", encoding="utf-8"))   # the 167 build.py emits
ev = json.load(open(R+r"\events.json", encoding="utf-8"))

def given(n): return n.split(",")[0].split()[-1] if n else ""

print("=== A. which of the 167 _given values are NOT regex-safe? ===")
bad=[]
for p in pj:
    g=given(p.get("name") or "")
    if not g or re.escape(g)==g: continue
    try: re.compile(g+r"in\b"); st="compiles"
    except re.error as x: st="re.error: %s"%x
    bad.append((p.get("id","?"),p.get("name"),g,st))
for b in bad: print("   %-6s %-32r _given=%-10r %s"%b)
print("   total unsafe:",len(bad))

print()
print("=== B. THE GUARD AT build.py:330 — is line 336 REACHABLE for these? ===")
print("   330: if _given and _given not in _q: continue")
print("   -> line 336 runs ONLY for quotes where _given is a LITERAL substring.")
for pid,nm,g,st in bad:
    n=sum(1 for e in ev if g in (e.get("quote") or ""))
    print("   %-6s _given=%-10r literal hits in 340 quotes: %d  -> line 336 %s"
          %(pid,g,n,"RUNS" if n else "NEVER RUNS (dead path)"))

print()
print("=== C. prior agent's '31 quotes' recomputed WITH the guard ===")
ung=[e for e in ev if re.search(r"[James]in\b", e.get("quote") or "")]
gd =[e for e in ung if "[James]" in (e.get("quote") or "")]
print("   ignoring the guard (what last2.py measured):",len(ung))
print("   WITH build.py's actual guard              :",len(gd))
e=next((x for x in ev if "Bäumlein" in (x.get("quote") or "")),None)
print("   cited 'Bäumlein' quote is event",e and e["event_id"],
      "| contains literal '[James]'? ->", e and ("[James]" in e["quote"]))

print()
print("=== D. does ANY quote contain the crash tokens? ===")
for tok in ("Walker)","Knott(s)","[James]","[Sherry?]","Sr."):
    print("   %-10r -> %d quotes"%(tok,sum(1 for e in ev if tok in (e.get("quote") or ""))))

print()
print("=== E. the finding's own stated trigger ===")
for nm in ("Josephine Waits (née Walker)","Josephine (Walker) Waits","Josephine Waits (Walker)"):
    g=given(nm)
    try: re.compile(g+r"in\b"); st="compiles OK - NO CRASH"
    except re.error as x: st="re.error: %s"%x
    print("   %-32r -> _given=%-10r %s"%(nm,g,st))
