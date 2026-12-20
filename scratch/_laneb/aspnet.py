import re,sys,json,urllib.request,urllib.parse,html
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0 Safari/537.36'
def get(url,data=None,cookie=None):
    hdr={'User-Agent':UA,'Accept':'text/html','Content-Type':'application/x-www-form-urlencoded'}
    if cookie: hdr['Cookie']=cookie
    req=urllib.request.Request(url,data=data.encode() if data else None,headers=hdr)
    with urllib.request.urlopen(req,timeout=60) as r:
        return r.read().decode('utf-8','replace'), r.headers.get_all('Set-Cookie') or []
def hidden(h):
    d={}
    for m in re.finditer(r'(?is)<input[^>]*type="hidden"[^>]*>',h):
        tag=m.group(0)
        n=re.search(r'name="([^"]+)"',tag); v=re.search(r'value="([^"]*)"',tag)
        if n: d[n.group(1)]=html.unescape(v.group(1)) if v else ''
    return d
def tables(h):
    out=[]
    for t in re.finditer(r'(?is)<table[^>]*>(.*?)</table>',h):
        rows=[]
        for r in re.finditer(r'(?is)<tr[^>]*>(.*?)</tr>',t.group(1)):
            cs=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',c))).strip() for c in re.findall(r'(?is)<t[dh][^>]*>(.*?)</t[dh]>',r.group(1))]
            if any(cs): rows.append(cs)
        if len(rows)>1: out.append(rows)
    return out
