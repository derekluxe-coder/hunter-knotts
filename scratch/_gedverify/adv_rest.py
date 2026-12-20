import json,collections,re
src=json.load(open('record/sources.json',encoding='utf-8'))
reps=collections.Counter(s['repository'] for s in src if isinstance(s.get('repository'),str) and s['repository'].strip())
print("top repository strings by use:")
for r,n in reps.most_common(3): print(f"  used by {n}: {r[:140]}")
NARA=[r for r in reps if 'W.8184' in r or 'NAID 54133232' in r]
for r in NARA: print(f"  NARA-match used by {reps[r]}: {r}")
# the quoted citation example
hit=[s for s in src if isinstance(s.get('citation'),str) and 'jessaminecountyk17991826slsn' in s['citation']]
print("\ncitation example present:",len(hit))
for s in hit[:1]: print("  ",s['id'],"\n   ",s['citation'][:260])
