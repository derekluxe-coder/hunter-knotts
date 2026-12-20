import json,hashlib,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
d['generated_utc']='NORMALISED'
print(hashlib.md5(json.dumps(d,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest())
