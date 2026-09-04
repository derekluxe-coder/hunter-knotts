import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate("https://www.familysearch.org/ark:/61903/1:1:MM16-TMP?lang=en", wait=9)
time.sleep(7)
txt = str(bw.read_text("body", limit=6000))
i = txt.find('Children')
print('=== 1900 CHILDREN BLOCK ===')
print(txt[i:i+1400])
