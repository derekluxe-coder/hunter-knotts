import json, collections
S = json.load(open('record/sources.json', encoding='utf-8'))
print(type(S), len(S))
s0 = S[0]
print("people sample:", json.dumps(s0['people'])[:300])
