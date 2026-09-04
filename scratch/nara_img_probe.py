import sys, json, time
sys.path.insert(0, 'tools')
import browser_worker as bw

print(bw.status())
print(bw.navigate("https://catalog.archives.gov/id/54133232?objectPage=33", wait=8))
time.sleep(6)
js = """
(() => {
  const out = {imgs: [], canvases: 0, osd: false};
  document.querySelectorAll('img').forEach(im => {
    if (im.src && (im.naturalWidth > 400 || im.width > 400))
      out.imgs.push({src: im.src.slice(0,300), w: im.naturalWidth, h: im.naturalHeight});
  });
  out.canvases = document.querySelectorAll('canvas').length;
  out.osd = !!document.querySelector('.openseadragon-container, [class*="dragon"]');
  out.title = document.title;
  return JSON.stringify(out);
})()
"""
r = bw.evaluate_await(js)
print(str(r)[:2000])
