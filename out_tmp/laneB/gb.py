import urllib.request, urllib.parse, json, time, sys
qs = [
 '"Thomas Hunter" "Jessamine"',
 '"Thomas Hunter" "Jessamine County"',
 '"Hunter" "Jessamine County" "Renfro"',
 '"Rentfro" "Madison County" Kentucky Hunter',
 '"Richmond Hunter" Kentucky',
 '"Richmond Hunter" Jessamine',
 '"Samuel Hunter" "Jessamine"',
 '"Nathan Hunter" "Jessamine"',
 '"Moses Hunter" "Jessamine"',
 '"Enoch Hunter" Kentucky',
 '"Atha Hunter"',
 '"Mastin Hunter"',
 '"Jacob Hunter" "Jessamine"',
 '"Joseph Hunter" "Jessamine" 1780',
 'Jessamine County Kentucky will book abstracts',
 'Jessamine County Kentucky order book abstracts',
 'Madison County Kentucky order book abstracts 1820',
 'Madison County Kentucky marriages 1787 1851',
 '"Jessamine County" Kentucky marriages abstracts Hunter',
]
out={}
for q in qs:
    u='https://www.googleapis.com/books/v1/volumes?country=US&maxResults=20&q='+urllib.parse.quote(q)
    try:
        r=json.load(urllib.request.urlopen(u,timeout=40))
    except Exception as e:
        out[q]=['ERROR '+str(e)]; continue
    items=r.get('items',[])
    rows=[]
    for it in items:
        v=it['volumeInfo']
        rows.append({'t':v.get('title'),'st':v.get('subtitle'),'a':v.get('authors'),'y':v.get('publishedDate'),
                     'view':it.get('accessInfo',{}).get('viewability'),'pd':it.get('accessInfo',{}).get('publicDomain'),
                     'link':v.get('previewLink'),'snip':(it.get('searchInfo') or {}).get('textSnippet')})
    out[q]={'total':r.get('totalItems'),'rows':rows}
    time.sleep(1)
json.dump(out,open('gb.json','w'),indent=1)
print('done')
