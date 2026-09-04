import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

VIEWER = ('https://www.ancestry.com/imageviewer/collections/1222/images/'
          'KYVR_7020657-2144?pid=1181329&queryId=7fd0abfd-4700-427d-b624-761be3eaf795'
          '&usePUB=true&usePUBJs=true')
bw.navigate(VIEWER, wait=10)
time.sleep(6)
# let the viewer load tiles at default zoom
bw.evaluate('window.scrollTo(0, 400)')
time.sleep(4)

js = """(function(){
  var out = {json: [], tiles: []};
  performance.getEntriesByType('resource').forEach(function(e){
    var u = e.name;
    if (/\\.json/i.test(u) && /token|media/i.test(u)) out.json.push(u);
    if (/_files\\/\\d+\\/\\d+_\\d+/.test(u)) out.tiles.push(u);
  });
  out.json = out.json.slice(-6);
  out.tiles = out.tiles.slice(-8);
  return out;
})()"""
res = bw.evaluate(js) or {}
print('JSON descriptors:')
for u in res.get('json', []): print(' ', u[:200])
print('tile samples:')
for u in res.get('tiles', []): print(' ', u[:200])
print('TITLE:', bw.evaluate('document.title'))
