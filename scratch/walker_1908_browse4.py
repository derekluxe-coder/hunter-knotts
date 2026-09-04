import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate("https://www.ancestry.com/search/collections/1222/", wait=12)
time.sleep(8)
js = """
(function(){
  const out = {};
  for (const id of ['BrowseLevel','BrowseLevel1','BrowseLevel2','BrowseLevel3']) {
    const s = document.getElementById(id);
    if (!s) { out[id] = null; continue; }
    out[id] = [...s.options].map(o => o.value + '|' + o.textContent.trim()).slice(0, 40);
  }
  return JSON.stringify(out);
})()
"""
r = bw.evaluate_await(js)
print(str(r)[:2500])
