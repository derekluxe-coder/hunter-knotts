import urllib.request, urllib.parse, json
def run(q,rows=60):
    u=('https://archive.org/advancedsearch.php?q='+urllib.parse.quote(q)
       +'&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=year&fl%5B%5D=creator&fl%5B%5D=access-restricted-item&rows='+str(rows)+'&page=1&output=json')
    req=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    d=json.load(urllib.request.urlopen(req,timeout=60))
    return d['response']['numFound'], d['response']['docs']
for q in [
 'mediatype:texts AND title:("Kentucky court and other records")',
 'mediatype:texts AND title:("Kentucky pioneer") AND title:(records)',
 'mediatype:texts AND title:("Kentucky records")',
 'mediatype:texts AND title:("Inventory of the county archives of Kentucky")',
 'mediatype:texts AND title:("abstract of early Kentucky wills")',
 'mediatype:texts AND title:(Jessamine OR "Madison County") AND collection:(americana OR genealogy)',
 'mediatype:texts AND title:("Madison County") AND title:(marriage OR marriages OR wills OR deeds OR order)',
]:
    try: n,docs=run(q)
    except Exception as e: print('ERR',e); continue
    print('\n##### '+str(n)+' :: '+q)
    for x in docs[:40]:
        print('   %-46s %-6s restricted=%-6s %s'%(x['identifier'], str(x.get('year')), str(x.get('access-restricted-item')), str(x.get('title'))[:88]))
