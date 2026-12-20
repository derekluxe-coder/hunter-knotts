import urllib.request, urllib.parse, json
def run(q,rows=200):
    u=('https://archive.org/advancedsearch.php?q='+urllib.parse.quote(q)
       +'&fl[]=identifier&fl[]=title&fl[]=year&rows='+str(rows)+'&page=1&output=json')
    u=u.replace('fl[]','fl%5B%5D')
    req=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    d=json.load(urllib.request.urlopen(req,timeout=60))
    return d['response']['numFound'], d['response']['docs']
for q in [
  'contributor:("Allen County Public Library Genealogy Center") AND title:(Jessamine)',
  'contributor:("Allen County Public Library Genealogy Center") AND title:("Madison County") AND title:(Kentucky)',
  'mediatype:texts AND title:("Madison County, Kentucky")',
  'mediatype:texts AND title:(Kentucky) AND title:(Hunter)',
  'mediatype:texts AND title:("Kentucky") AND title:("history of the state")',
]:
    try: n,docs=run(q)
    except Exception as e: print('ERR',e); continue
    print('\n##### '+str(n)+' found :: '+q)
    for x in docs: print('   %-48s %s | %s'%(x['identifier'], str(x.get('year')), str(x.get('title'))[:100]))
