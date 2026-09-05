"""anc_capture.py — full-resolution Ancestry image capture via the JSON tile
descriptor route (proven 3 Sep 2026; recipe in NEXT_SESSION section 8).

Usage: python scratch/anc_capture.py            (viewer must ALREADY be open in
the research browser on the target image) -> writes scratch/<outname>.jpg
"""
import sys, time, json, base64, re
sys.path.insert(0, 'tools')
import browser_worker as bw

OUT = sys.argv[1] if len(sys.argv) > 1 else 'capture_full'

def perf_urls():
    return bw.evaluate("""(function(){
      var out = {json: [], tiles: []};
      performance.getEntriesByType('resource').forEach(function(e){
        var u = e.name;
        if (/\\.json/i.test(u) && /securitytoken/.test(u)) out.json.push(u);
        if (/_files\\/\\d+\\/\\d+_\\d+\\.jpg/.test(u)) out.tiles.push(u);
      });
      return out;
    })()""") or {}

def fetch_jsonp(url):
    txt = bw.evaluate_await("""fetch(arguments[0], {credentials: 'include'})
        .then(function(r){ return r.text(); })""", timeout=60) if False else bw.evaluate_await(
        "fetch(%s, {credentials:'include'}).then(function(r){return r.text();})" % json.dumps(url), timeout=60)
    return txt

def main():
    urls = perf_urls()
    desc = urls['json'][-1] if urls.get('json') else None
    if not desc:
        print('NO DESCRIPTOR — viewer not loaded?'); return
    print('descriptor:', desc[:160])
    raw = fetch_jsonp(desc)
    if not raw or not isinstance(raw, str):
        print('FETCH FAILED:', raw); return
    m = re.search(r'^\s*[a-zA-Z_$][\w$]*\s*\((.*)\)\s*;?\s*$', raw, re.S)
    payload = json.loads(m.group(1) if m else raw)
    info = {
        'tilesize': payload.get('tilesize'),
        'width': (payload.get('size') or {}).get('width'),
        'height': (payload.get('size') or {}).get('height'),
        'levels': payload.get('levels'),
        'keys': sorted(payload.keys()),
    }
    print('descriptor parsed:', json.dumps(info))
    tilesize = payload['tilesize']
    sz = payload['size']
    w, h = sz.get('width') or sz.get('w'), sz.get('height') or sz.get('h')
    # derive base/qs FIRST (from an observed tile, else the descriptor URL)
    base = None
    for t in urls.get('tiles', []):
        mm = re.match(r'(.*/media/[^/]+)_files/\d+/\d+_\d+\.jpg(\?.*)$', t)
        if mm:
            base, qs = mm.group(1), mm.group(2)
            break
    if not base:
        mm = re.match(r'(.*/media/[^/]+)\.json(\?.*)$', desc)
        base, qs = mm.group(1), mm.group(2)
    # deepest level from observed tiles + probe upward until 400
    maxlvl = 0
    for t in urls.get('tiles', []):
        mm = re.search(r'_files/(\d+)/', t)
        if mm: maxlvl = max(maxlvl, int(mm.group(1)))
    FORCE_LVL = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if FORCE_LVL:
        maxlvl = FORCE_LVL
    else:
        while True:
            probe_url = '%s_files/%d/0_0.jpg%s' % (base, maxlvl + 1, qs)
            st = bw.evaluate_await("fetch(%s,{credentials:'include'}).then(function(r){return r.status;})" % json.dumps(probe_url), timeout=30)
            if st == 200:
                maxlvl += 1
            else:
                break
    print('maxlvl observed:', maxlvl)
    # level scale: level L covers the image at 2^(L - maxlvl)? Ancestry: each level
    # halves. The deepest level must have >= image dims. Compute from dims:
    # choose the level L such that tile grid at L covers w x h exactly.
    # Ancestry scheme: level L image is (w >> (maxlvl - L)) ... simpler: try L=maxlvl.
    # Number of tiles at maxlvl:
    import math
    cols = math.ceil(w / tilesize)
    rows = math.ceil(h / tilesize)
    print('tiles at level %d: %d x %d = %d' % (maxlvl, cols, rows, cols * rows))
    # build base tile URL from an observed tile
    base = None
    for t in urls.get('tiles', []):
        mm = re.match(r'(.*/media/[^/]+)_files/\d+/\d+_\d+\.jpg(\?.*)$', t)
        if mm:
            base, qs = mm.group(1), mm.group(2)
            break
    if not base:
        # derive from descriptor URL
        mm = re.match(r'(.*/media/[^/]+)\.json(\?.*)$', desc)
        base, qs = mm.group(1), mm.group(2)
    print('tile base:', base)
    # sanity check: fetch one tile, check dims
    probe = '%s_files/%d/0_0.jpg%s' % (base, maxlvl, qs)
    ok = bw.evaluate_await("fetch(%s,{credentials:'include'}).then(function(r){return r.status;})" % json.dumps(probe))
    print('probe status:', ok)
    if ok != 200:
        print('PROBE FAILED — try one level down')
        maxlvl -= 1
        probe = '%s_files/%d/0_0.jpg%s' % (base, maxlvl, qs)
        ok = bw.evaluate_await("fetch(%s,{credentials:'include'}).then(function(r){return r.status;})" % json.dumps(probe))
        print('probe2 status:', ok, 'at level', maxlvl)
        if ok != 200:
            print('ABORT'); return
    # fetch all tiles as base64, grid of 8 per call to stay under limits
    tiles = {}
    coords = [(x, y) for y in range(rows) for x in range(cols)]
    FETCH1 = """(function(u){
      return fetch(u, {credentials:'include'}).then(function(r){
        return r.arrayBuffer().then(function(b){
          var magic = new Uint8Array(b.slice(0, 2));
          return new Promise(function(res){
            var fr = new FileReader();
            fr.onload = function(){
              res({s: r.status, jpeg: magic[0] === 255 && magic[1] === 216, d: fr.result.split(',')[1]});
            };
            fr.readAsDataURL(new Blob([b]));
          });
        });
      });
    })(%s)"""
    for i, (x, y) in enumerate(coords):
        url = '%s_files/%d/%d_%d.jpg%s' % (base, maxlvl, x, y, qs)
        item = bw.evaluate_await(FETCH1 % json.dumps(url), timeout=60)
        key = '%d_%d' % (x, y)
        if isinstance(item, dict) and item.get('jpeg'):
            tiles[key] = item['d']
        else:
            print('BAD TILE', key, '->', json.dumps(item)[:100] if isinstance(item, dict) else str(item)[:100])
        if (i + 1) % 8 == 0:
            print('  fetched %d/%d' % (i + 1, len(coords)))
    # stitch with PIL
    from PIL import Image
    canvas = Image.new('RGB', (w, h))
    import io
    for (x, y) in coords:
        b64 = tiles.get('%d_%d' % (x, y))
        if not b64:
            print('MISSING TILE', x, y); continue
        im = Image.open(io.BytesIO(base64.b64decode(b64)))
        canvas.paste(im, (x * tilesize, y * tilesize))
    path = 'scratch/%s.jpg' % OUT
    canvas.save(path, quality=92)
    print('SAVED', path, canvas.size)

if __name__ == '__main__':
    main()
