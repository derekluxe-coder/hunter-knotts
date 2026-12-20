import urllib.request, urllib.parse, json, time
qs = [
 'mediatype:texts AND (title:("Madison County") AND (title:Kentucky OR description:Kentucky))',
 'mediatype:texts AND title:(Kentucky) AND title:(wills OR marriages OR "court order" OR abstracts OR records)',
 'mediatype:texts AND (title:(Renfro OR Renfroe OR Rentfro OR Rentfroe))',
 'mediatype:texts AND title:(Hunter) AND (title:(family OR genealogy OR ancestry))',
 'mediatype:texts AND title:("Kentucky") AND title:(pioneer OR settlers OR "county archives" OR inventory)',
 'mediatype:texts AND title:(Boonesborough OR Boonesboro)',
 'mediatype:texts AND title:("Register of the Kentucky")',
 'mediatype:texts AND title:(Nicholasville OR "Hickman creek")',
]
seen={}
for q in qs:
    u=('https://archive.org/advancedsearch.php?q='+urllib.parse.quote(q)
       +'&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=year&fl%5B%5D=creator&rows=120&page=1&output=json')
    req=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    try:
        d=json.load(urllib.request.urlopen(req,timeout=60))
    except Exception as e:
        print('ERR',q,e); continue
    docs=d['response']['docs']
    print('%-4d found for %s'%(d['response']['numFound'], q[:70]))
    for x in docs:
        seen[x['identifier']]=(str(x.get('title'))[:110], x.get('year'), str(x.get('creator'))[:45])
    time.sleep(1)
json.dump(seen, open('cand.json','w'), indent=1)
print('unique candidates:', len(seen))
