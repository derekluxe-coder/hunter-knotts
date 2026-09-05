import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw
for ark in ['QVG3-Z4K3', 'MM16-TMP']:
    bw.navigate(f"https://www.familysearch.org/ark:/61903/1:1:{ark}?lang=en", wait=9)
    time.sleep(6)
    txt = str(bw.read_text("body", limit=4000))
    # grab the household/principal block
    i = txt.find('Name')
    print(f"== {ark}:", txt[:200].replace('\n',' | ')[-160:])
    for key in ['Levi', 'Martha', 'Children', 'Mother', 'Father']:
        j = txt.find(key)
        if j >= 0: print('   ', txt[j:j+180].replace('\n', ' | '))
    print()
