import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw
bw.navigate("https://www.familysearch.org/ark:/61903/1:1:MKP9-S2S?lang=en", wait=9)
time.sleep(6)
txt = str(bw.read_text("body", limit=5000))
print(txt[:100].replace('\n',' ')[-80:])
i = txt.find('Event Type')
print(txt[max(0,i-400):i+200].replace('\n',' ')[:600])
j = txt.find('Children')
print('=== children ===')
print(txt[j:j+900])
