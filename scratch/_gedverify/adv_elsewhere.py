import json, html
srcs = json.load(open('record/sources.json', encoding='utf-8'))
w = html.unescape([s for s in srcs if s['id'].startswith('media/381_1880_census_Union')][0]['caption'])
probe = "at dwelling 35, family 36"   # text from the DISCARDED tail
import io
for f in ['deploy/main/index.html','deploy/main/database.html','record/hunter-knotts.ged']:
    try: t = open(f, encoding='utf-8', errors='replace').read()
    except Exception as e: print(f, "ERR", e); continue
    print(f"{f:36s} contains discarded tail: {probe.lower() in t.lower()}")
# is sources.json itself shipped in the deploy?
import os
for f in ['deploy/main/record/sources.json','deploy/share/record/sources.json']:
    print(f, "exists:", os.path.exists(f))
