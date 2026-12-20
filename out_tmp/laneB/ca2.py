import urllib.request, urllib.parse, json, time
def q(qs, extra=None):
    p={'qs':qs,'fo':'json','c':'20','at':'results,pagination'}
    if extra: p.update(extra)
    u='https://www.loc.gov/collections/chronicling-america/?'+urllib.parse.urlencode(p)
    r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(r,timeout=120)), u
for lab,qs in [
 ('"Thomas Hunter" Jessamine','"Thomas Hunter" Jessamine'),
 ('"Richmond Hunter"','"Richmond Hunter"'),
 ('"Mastin Hunter"','"Mastin Hunter"'),
 ('"Atha Hunter"','"Atha Hunter"'),
 ('Hunter Rentfroe','Hunter Rentfroe'),
 ('"Samuel Hunter" Jessamine','"Samuel Hunter" Jessamine'),
]:
    try: d,u=q(qs)
    except Exception as e:
        print('%-30s ERR %s'%(lab,e)); continue
    pg=d.get('pagination') or {}
    print('\n%-30s results=%s  %s'%(lab, pg.get('of'), u))
    for it in (d.get('results') or [])[:8]:
        print('   %s | %s | %s'%(str(it.get('date'))[:10], str(it.get('title'))[:60], (it.get('id') or '')[:78]))
    time.sleep(1)
