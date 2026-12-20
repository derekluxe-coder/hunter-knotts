# The finding's central claim: "the file preserves no trace of which is which".
# Test it: can a downstream importer separate parity-derived from document-derived
# SEX using ONLY the bytes of the .ged (no build.py, no JSON)?
import collections
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
sex={}; role=collections.defaultdict(set); cur=None; kind=None
for l in G:
    if l.startswith('0 @'):
        cur=l.split('@')[1]; kind=l.rsplit(' ',1)[1]
    elif l.startswith('0 '): cur=None; kind=None
    elif kind=='INDI' and l.startswith('1 SEX'): sex[cur]=l.split()[2]
    elif kind=='FAM' and l[:8] in ('1 HUSB @','1 WIFE @'): role[l.split('@')[1]].add(l[2:6])
# classifier that uses ONLY the ged
pred={i:('chart-role (HUSB/WIFE) derived' if role.get(i) else 'not derivable from family role') for i in sex}
import json
truth=json.load(open('scratch/_gedverify/_rebut_tiers.json'))
tab=collections.Counter((pred[i], truth[i][0]) for i in sex)
for k in sorted(tab): print(f"  {k[0]:34s} <- true tier {k[1]:16s} {tab[k]}")
n_ok=sum(v for k,v in tab.items() if (k[0].startswith('chart-role'))==(k[1] or '').startswith('1-parity') or k[1]=='living')
print(f"  ged-only classifier separates parity(123) from documentary(23): "
      f"{tab[('chart-role (HUSB/WIFE) derived','1-parity')]} / "
      f"{sum(v for k,v in tab.items() if k[1] in ('2-parentage','3-nee','4-register') and k[0].startswith('not derivable'))}"
      f"  errors={sum(v for k,v in tab.items() if k[1] in ('2-parentage','3-nee','4-register') and k[0].startswith('chart-role'))}")
