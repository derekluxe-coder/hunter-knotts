import sys, time, re
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ("https://www.ancestry.com/search/collections/1222/?gsfn=William+W&gsln=Walker"
       "&msddy=1908&msdpn__ftp=Jessamine%2C+Kentucky%2C+USA&msdpn=Jessamine%2C+Kentucky%2C+USA")
print(bw.navigate(url, wait=12))
time.sleep(12)
txt = str(bw.read_text("body", limit=25000))
print('len:', len(txt))
for m in re.finditer(r'(William|Wm)[^\n]{0,10}W[^\n]{0,100}', txt):
    print('HIT:', m.group(0)[:120])
i = txt.find('record')
print('--- around "records":', txt[max(0,i-100):i+400] if i>=0 else 'none')
