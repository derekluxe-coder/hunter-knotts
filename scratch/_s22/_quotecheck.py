import re

raw = open('scratch/_s22/_verify_iara.html','rb').read().decode('utf-8','replace')
t = re.sub(r'(?is)<script.*?</script>',' ',raw)
t = re.sub(r'(?is)<style.*?</style>',' ',t)
t = re.sub(r'(?s)<[^>]+>',' ',t)
t = t.replace('&nbsp;',' ').replace('&amp;','&').replace('&#8217;',"'")
t = t.replace('&rsquo;',"'").replace('&lsquo;',"'").replace('&ldquo;','"').replace('&rdquo;','"')
t = t.replace('&quot;','"').replace('&#39;',"'")
t = re.sub(r'\s+',' ',t)

quotes = [
 ("Q1","The State of Indiana did not require births or deaths to be recorded until 1882, and they were not recorded by the state until 1907. For birth and death records between 1882 and 1906, researchers should contact the County Health Office where the birth or death occurred."),
 ("Q2","Birth and death records for 1907 and later are available through the State Department of Health and may be ordered online. Unofficial copies of birth certificates between 1907 and 1945 and death certificates between 1899 and 2011 may be obtained on Ancestry.com"),
 ("Q3","Before 1958, marriage data was collected at the county level only. Some of these records have been digitized and can be accessed for free at FamilySearch.org"),
 ("Q3b","This collection includes marriages from 1811 to 2007, but the data is not complete and varies by county."),
 ("Q4","There are several indexes to marriage records available. To search marriages before 1850, and between 1958 and 2017, utilize Indiana Legacy , provided by the Indiana State Library and the Vital Information Exchange."),
 ("Q5","The Indiana State Library has limited WPA birth and death indexes for about half of Indiana's 92 counties available in the Genealogy Division."),
]

for tag, q in quotes:
    qn = re.sub(r'\s+',' ',q).strip()
    if qn in t:
        print(tag, "EXACT MATCH")
    else:
        # try ignoring spaces entirely (link text injects spaces)
        squash = lambda s: re.sub(r'\s+','',s)
        if squash(qn) in squash(t):
            print(tag, "MATCH (whitespace differs only - inline link markup)")
        else:
            print(tag, "*** NO MATCH ***")
            # locate best partial
            words = qn.split()
            for n in range(len(words),3,-1):
                frag = ' '.join(words[:n])
                if frag in t:
                    print("    longest matching prefix:", repr(frag))
                    print("    first divergent word   :", repr(words[n] if n<len(words) else None))
                    break

print()
print("--- hyperlink target check: the word 'collection' ---")
m = re.search(r'This\s*<a[^>]*href="([^"]*)"[^>]*>\s*collection\s*</a>', raw, re.I|re.S)
print("href on 'collection' =", repr(m.group(1)) if m else "NOT FOUND in that shape")

print()
print("--- all familysearch / ancestry hrefs on page ---")
for h in sorted(set(re.findall(r'href="([^"]*(?:familysearch|ancestry|Ancestry|FamilySearch)[^"]*)"', raw))):
    print("  ", h)

print()
print("--- internal consistency probe: 1899 vs 1907 ---")
for m in re.finditer(r'.{110}1899.{110}', t):
    print("  ...", m.group(0), "...")
