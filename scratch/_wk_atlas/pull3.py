import io,re,os,urllib.request,time,sys
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36'}
targets=[l.split() for l in io.open('targets3.txt',encoding='utf-8') if l.strip()]
def clean(h):
    t=re.sub(r'<script.*?</script>','',h,flags=re.S|re.I)
    t=re.sub(r'<style.*?</style>','',t,flags=re.S|re.I)
    t=re.sub(r'<br\s*/?>','\n',t,flags=re.I)
    t=re.sub(r'</(p|div|tr|li|h\d|td|th)>','\n',t,flags=re.I)
    t=re.sub(r'<[^>]+>','',t)
    for a,b in [('&nbsp;',' '),('&amp;','&'),('&#39;',"'"),('&quot;','"'),('&#8217;',"'"),('&#8211;','-'),('&#8220;','"'),('&#8221;','"')]: t=t.replace(a,b)
    t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n{3,}','\n\n',t)
    return t
for ts,url in targets:
    name=re.sub(r'[^a-z0-9]+','_',url.lower().split('elgin.ogs.on.ca/')[-1]).strip('_')[:80]
    fp='wb3/%s.txt'%name
    if os.path.exists(fp) and os.path.getsize(fp)>500: continue
    wb='http://web.archive.org/web/%sid_/%s'%(ts,url)
    try:
        r=urllib.request.Request(wb,headers=UA)
        h=urllib.request.urlopen(r,timeout=90).read().decode('utf-8','replace')
        t=clean(h)
        io.open(fp,'w',encoding='utf-8').write(t)
        print('OK %7d %s'%(len(t),name))
    except Exception as e:
        print('FAIL',name,e)
    time.sleep(0.7)
