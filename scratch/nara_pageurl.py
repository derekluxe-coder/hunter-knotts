import sys, json, time
sys.path.insert(0, 'tools')
import browser_worker as bw

pages = [19, 13]
for p in pages:
    url = f"https://catalog.archives.gov/id/54133232?objectPage={p}"
    bw.navigate(url, wait=6)
    time.sleep(5)
    js = """
    (() => {
      const urls = performance.getEntriesByType('resource').map(e => e.name)
        .filter(n => n.includes('medialive') || (/4154285_\d{5}/.test(n) && /full\/\d/.test(n) === false));
      const med = [...document.documentElement.innerHTML.matchAll(/4154285_(\d{5})\.jpg/g)].map(m => m[1]);
      return JSON.stringify({perf: urls.slice(-6), allnums: [...new Set(med)].sort()});
    })()
    """
    r = bw.evaluate_await(js)
    print(f"objectPage {p}:", str(r)[:800]); print()
