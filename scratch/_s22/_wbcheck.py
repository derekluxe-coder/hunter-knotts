import re
raw = open('scratch/_s22/_wb_20260410.html','rb').read().decode('utf-8','replace')
t = re.sub(r'(?is)<script.*?</script>',' ',raw)
t = re.sub(r'(?is)<style.*?</style>',' ',t)
t = re.sub(r'(?s)<[^>]+>',' ',t)
t = t.replace('&nbsp;',' ').replace('&amp;','&').replace('&#8217;',"'").replace('&rsquo;',"'")
t = re.sub(r'\s+',' ',t)

q1 = "The State of Indiana did not require births or deaths to be recorded until 1882, and they were not recorded by the state until 1907. For birth and death records between 1882 and 1906, researchers should contact the County Health Office where the birth or death occurred."
q5 = "The Indiana State Library has limited WPA birth and death indexes for about half of Indiana's 92 counties available in the Genealogy Division."
q2 = "death certificates between 1899 and 2011 may be obtained on"

for tag, q in [("Q1",q1),("Q5",q5),("Q2-frag",q2)]:
    print(tag, "PRESENT in 2026-04-10 archived snapshot" if q in t else "*** ABSENT from archived snapshot ***")
