import sys, time, re
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.ancestry.com/search/?gsfn=William+W&gsln=Walker"
       "&msddy=1908&msdpn__ftp=Jessamine%2C+Kentucky%2C+USA")
print(bw.navigate(url, wait=14))
time.sleep(12)
txt = str(bw.read_text("body", limit=30000))
print('len:', len(txt))
for m in re.finditer(r'(Kentucky, U\.S\., Death|Walker)[^\n]{0,110}', txt):
    s = m.group(0)
    if 'Walker' in s and ('Death' in s or 'death' in s or '1908' in s):
        print('HIT:', s[:130])
i = txt.find('Death Records, 1852')
print('ctx 1852-1910:', txt[max(0,i-200):i+300] if i>=0 else 'none')
