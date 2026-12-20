import json, re, collections
IDMAP = json.load(open('record/idmap.json', encoding='utf-8'))
print("idmap type:", type(IDMAP), "keys sample:", list(IDMAP)[:6] if isinstance(IDMAP,dict) else IDMAP[:3])
