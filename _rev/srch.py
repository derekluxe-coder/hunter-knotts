import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'C:/Users/derek/hunter-knotts/record/conflicts.json', encoding='utf-8'))
pats = [r'\b166\b', r'\b167\b', r'\b332\b', r'\b333\b', r'\b334\b', r'\b335\b', r'\b330\b', r'\b331\b',
        r'\b83\b', r'\b82\b', r'Br[üu]n+er', r'Bäu', r'Werb', r'Dispens|Disp\.', r'1813|1814|1815', r'Humprecht']
for c in d:
    t = json.dumps(c, ensure_ascii=False)
    hits = [p for p in pats if re.search(p, t)]
    if hits:
        print(c['conflict_id'], c.get('status'), '|', c.get('subject_ahn'), c.get('subject_name'), '|', hits)
