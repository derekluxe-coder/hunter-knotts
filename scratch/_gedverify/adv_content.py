import json, html, re
srcs = json.load(open('record/sources.json', encoding='utf-8'))
d = {s['id']: html.unescape(s.get('caption') or '') for s in srcs}
w = d['media/381_1880_census_Union_Twp_Rush_Co_Indiana_ED84_page5_dwelling35.jpg']
print("FULL LEN:", len(w))
print("--- KEPT (first 200-ish, what ships) ---")
print(repr(w[:200]))
print("--- DISCARDED, chars 200-900 ---")
print(w[200:900])
