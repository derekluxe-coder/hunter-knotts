# Independent re-derivation of the bake-off from the CARD'S PROSE ONLY.
# Does not import dna_crosscheck_gedmatch; re-implements fold() from the report's stated
# normalisation (NFKD, drop combining marks, lowercase, delete non a-z).
import json, re, unicodedata

def fold(w):
    s = unicodedata.normalize("NFKD", str(w))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())

TOK = re.compile(r"[^A-Za-zÀ-ɏ]+")
def toks(s):
    return [w for w in TOK.split(str(s or "")) if len(w) >= 3]

ged = json.load(open('dna/gedmatch/onetomany_20260919.json', encoding='utf-8'))['data']
new = json.load(open('dna/gedmatch/NEW_vs_FTDNA_20260919.json', encoding='utf-8'))
ft  = json.load(open('dna/ftdna/matches_20260919.json', encoding='utf-8'))['records']

newkits = {x.get('kit_num') for x in new}
excluded = [x for x in ged if x.get('kit_num') not in newkits]
kept     = [x for x in ged if x.get('kit_num') in newkits]
print("excluded rows:", len(excluded), " kept:", len(kept))

def keyset(s): return frozenset(fold(w) for w in toks(s))
def firstlast(s):
    t = toks(s)
    return (fold(t[0]), fold(t[-1])) if len(t) >= 2 else None

ft_keysets  = {keyset(x.get('name')) for x in ft if toks(x.get('name'))}
ft_fl       = {firstlast(x.get('name')) for x in ft}; ft_fl.discard(None)
ft_last     = {fold(toks(x.get('lastName') or x.get('name'))[-1])
               for x in ft if toks(x.get('lastName') or x.get('name'))}

rules = {
 "1 full token-set": lambda x: bool(keyset(x.get('name'))) and keyset(x.get('name')) in ft_keysets,
 "2 first+last":     lambda x: firstlast(x.get('name')) is not None and firstlast(x.get('name')) in ft_fl,
 "3 final token":    lambda x: bool(toks(x.get('name'))) and fold(toks(x.get('name'))[-1]) in ft_last,
}
for lbl, fn in rules.items():
    tp = sum(1 for x in excluded if fn(x))
    fp = sum(1 for x in kept if fn(x))
    print("rule %-18s reproduces %d/%d, also excludes %d" % (lbl, tp, len(excluded), fp))
