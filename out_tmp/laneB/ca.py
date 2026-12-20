import urllib.request, urllib.parse, json, time
def q(params):
    u='https://chroniclingamerica.loc.gov/search/pages/results/?'+urllib.parse.urlencode(params)+'&format=json'
    r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(r,timeout=90)), u
tests=[
 ('Thomas Hunter + Jessamine', {'andtext':'"Thomas Hunter" Jessamine','state':'Kentucky','rows':20}),
 ('Richmond Hunter KY',        {'andtext':'"Richmond Hunter"','state':'Kentucky','rows':20}),
 ('Hunter + Rentfroe',         {'andtext':'Hunter Rentfroe','rows':20}),
 ('Hunter + Renfro Madison',   {'andtext':'Hunter Renfro Madison Kentucky','rows':20}),
 ('Samuel Hunter Jessamine',   {'andtext':'"Samuel Hunter" Jessamine','rows':20}),
 ('Nathan Hunter Jessamine',   {'andtext':'"Nathan Hunter" Jessamine','rows':20}),
 ('Mastin Hunter',             {'andtext':'"Mastin Hunter"','rows':20}),
 ('Atha Hunter',               {'andtext':'"Atha Hunter"','rows':20}),
]
out={}
for lab,p in tests:
    try:
        d,u=q(p)
    except Exception as e:
        print('%-28s ERR %s'%(lab,e)); continue
    print('%-28s total=%-6s url=%s'%(lab, d.get('totalItems'), u))
    for it in d.get('items',[])[:8]:
        print('     %s | %s | %s | p.%s | https://chroniclingamerica.loc.gov%s'%(
            it.get('date'), (it.get('title') or '')[:46], it.get('state'), it.get('page'), it.get('id')))
    out[lab]=d
    time.sleep(1)
json.dump({k:{'total':v.get('totalItems')} for k,v in out.items()}, open('ca_tot.json','w'), indent=1)
