import urllib.request, urllib.parse, json, time
qs = [
 'contributor:("Allen County Public Library Genealogy Center") AND (Jessamine OR "Madison County, Kentucky")',
 'mediatype:texts AND title:("Madison County") AND title:(Kentucky) AND (title:(wills OR marriages OR court OR order OR deed OR tax OR records OR abstracts))',
 'mediatype:texts AND (title:("Kentucky: a history of the state") OR title:("Kentucky a history of the state"))',
 'mediatype:texts AND title:("Biographical cyclopedia of the commonwealth of Kentucky")',
 'mediatype:texts AND creator:("Ardery") ',
 'mediatype:texts AND title:("Kentucky court and other records")',
 'mediatype:texts AND title:("history of Kentucky") AND creator:(Collins)',
 'mediatype:texts AND title:("Register of the Kentucky State Historical Society")',
 'mediatype:texts AND title:("Filson Club")',
 'mediatype:texts AND title:("Kentucky land grants") OR title:("old Kentucky entries and deeds")',
 'mediatype:texts AND title:(Kentucky) AND title:("county archives") ',
 'mediatype:texts AND title:("Kentucky marriages") OR title:("Kentucky marriage records")',
]
seen={}
for q in qs:
    u=('https://archive.org/advancedsearch.php?q='+urllib.parse.quote(q)
       +'&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=year&fl%5B%5D=creator&rows=150&page=1&output=json')
    req=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    try: d=json.load(urllib.request.urlopen(req,timeout=60))
    except Exception as e: print('ERR',q[:50],e); continue
    n=d['response']['numFound']; docs=d['response']['docs']
    print('%-5d %s'%(n,q[:78]))
    for x in docs: seen[x['identifier']]=(str(x.get('title'))[:120], x.get('year'), str(x.get('creator'))[:45])
    time.sleep(1)
json.dump(seen, open('cand2.json','w'), indent=1)
print('unique:',len(seen))
for k,v in sorted(seen.items(), key=lambda x: str(x[1][0])):
    print('  %-46s %s | %s' % (k, str(v[1]), v[0][:95]))
