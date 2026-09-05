import sys, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """
(() => {
  const out = {};
  // OpenSeadragon instance often reachable via jQuery data or window
  for (const k of Object.keys(window)) {
    try {
      const v = window[k];
      if (v && v.openSeadragon && v.openSeadragon.world) { out.osdKey = k; }
    } catch(e) {}
  }
  // look for tileSource strings in page scripts/ajax
  const html = document.documentElement.innerHTML;
  const re = /https?:[^"'\s]+?(?:tile|Tile|image|IIIF|iiif|OpaAPI|media)[^"'\s]*/g;
  const found = new Set();
  let m; while ((m = re.exec(html)) && found.size < 40) found.add(m[0].slice(0,250));
  out.urls = [...found].filter(u => !/\.css|\.js|google|analytics|fonts/.test(u));
  // performance entries are the most reliable
  out.perf = performance.getEntriesByType('resource')
    .map(e => e.name).filter(n => /tile|OpaAPI|media|iiif|\.jpg|\.png/i.test(n)).slice(0, 40);
  return JSON.stringify(out);
})()
"""
r = bw.evaluate_await(js)
print(str(r)[:3500])
