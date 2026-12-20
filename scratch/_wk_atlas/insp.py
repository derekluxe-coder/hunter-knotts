import re,io,sys,urllib.request
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36'}
for u in sys.argv[1:]:
    print('==========',u)
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read().decode('utf-8','replace')
    except Exception as e:
        print('  FAIL',e); continue
    links=sorted(set(re.findall(r'href=["\']([^"\']+)["\']',h)))
    t=re.sub(r'<script.*?</script>','',h,flags=re.S|re.I); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t)
    print('  TEXT:',t[:1000])
    print('  FORMS:',re.findall(r'<form[^>]*>',h)[:6])
    print('  INPUTS:',re.findall(r'<input[^>]*>',h)[:14])
    print('  LINKS:',[l for l in links if re.search(r'(search|index|pdf|csv|xls|database|chronicle|director|cemeter)',l,re.I)][:40])
