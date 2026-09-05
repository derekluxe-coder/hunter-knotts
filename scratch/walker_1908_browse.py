import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate("https://www.ancestry.com/search/collections/1222/", wait=10)
time.sleep(6)
js = """
(() => {
  const sels = [...document.querySelectorAll('select')].map(s => ({
    id: s.id || s.name, n: s.options.length,
    first: [...s.options].slice(0,6).map(o => o.textContent.trim()),
    jess: [...s.options].findIndex(o => /jessamine/i.test(o.textContent))
  }));
  return JSON.stringify(sels);
})()
"""
print(str(bw.evaluate_await(js))[:1500])
