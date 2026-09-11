"""Capture a FamilySearch image at NATIVE resolution by DeepZoom tiling -- the
FamilySearch equivalent of scratch/anc_capture.py. Closes engineering debt 10
("anc_capture.py has no FamilySearch equivalent; FamilySearch pages are still
screenshot captures"; media/323 came out 434 px wide and its header had to be
re-captured as media/327 by rotating the sheet 180 degrees).

The viewer fetches
  https://sg30p0.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/
      <arkid>/image_files/<level>/<col>_<row>.jpg
with the manifest at .../<arkid>/image.xml. NOTE the ark id carries NO 'ark:/61903/'
prefix in these URLs -- passing the prefixed form returns 404.

Everything is fetched IN-PAGE through the research browser so the signed-in session
cookie goes with each request (the anc_capture pattern).

  tools\venv\Scripts\python.exe scratch/rt26/fs_tiles.py <ark-id> <out.jpg> [--level N]
"""
import base64
import io
import json
import math
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw
from PIL import Image

# Use the WWW host, not sg30p0: the page runs on www.familysearch.org, so sg30p0 is
# cross-origin and fetch() dies with "Failed to fetch" (the viewer only ever loads
# those tiles as <img>, which CORS does not block but which taints a canvas).
# www serves the same deepzoom paths same-origin.
HOST = "https://www.familysearch.org"
BASE = HOST + "/service/records/storage/deepzoomcloud/dz/v1/%s"


def js_text(url, timeout=90):
    js = ("fetch(%s,{credentials:'include'}).then(function(r){"
          "if(!r.ok) return 'HTTPERR '+r.status; return r.text();})"
          ".catch(function(e){return 'ERR '+e;})" % json.dumps(url))
    return bw.evaluate_await(js, timeout=timeout)


def js_b64_many(urls, timeout=300):
    """Fetch a batch of tiles in one round trip; returns a list of data URLs."""
    js = """
    (function(){
      var us = %s;
      return Promise.all(us.map(function(u){
        return fetch(u,{credentials:'include'}).then(function(r){
          if(!r.ok) return 'HTTPERR '+r.status;
          return r.blob().then(function(b){
            return new Promise(function(res){
              var fr=new FileReader();
              fr.onloadend=function(){res(fr.result);};
              fr.readAsDataURL(b);
            });
          });
        }).catch(function(e){ return 'ERR '+e; });
      })).then(function(a){ return JSON.stringify(a); });
    })()
    """ % json.dumps(urls)
    r = bw.evaluate_await(js, timeout=timeout)
    return json.loads(r) if r else []


def main():
    arkid = sys.argv[1]
    out = sys.argv[2]
    want_level = None
    if "--level" in sys.argv:
        want_level = int(sys.argv[sys.argv.index("--level") + 1])
    if arkid.startswith("ark:/61903/"):
        arkid = arkid[len("ark:/61903/"):]

    bw.navigate("https://www.familysearch.org/ark:/61903/" + arkid, wait=6.0)
    time.sleep(4)

    xml = js_text(BASE % arkid + "/image.xml")
    if not xml or str(xml).startswith(("HTTPERR", "ERR")):
        print("MANIFEST FAILED:", str(xml)[:200])
        sys.exit(1)
    xml = str(xml)
    print("MANIFEST:", xml.strip()[:300])

    def attr(name):
        i = xml.find(name + '="')
        if i < 0:
            return None
        j = xml.find('"', i + len(name) + 2)
        return xml[i + len(name) + 2:j]

    W = int(attr("Width"))
    H = int(attr("Height"))
    TS = int(attr("TileSize"))
    OV = int(attr("Overlap") or 0)
    FMT = attr("Format") or "jpg"
    maxlevel = int(math.ceil(math.log(max(W, H), 2)))
    level = want_level if want_level is not None else maxlevel
    print("NATIVE %dx%d  tile=%d overlap=%d fmt=%s  maxlevel=%d  using level=%d"
          % (W, H, TS, OV, FMT, maxlevel, level))

    scale = 2.0 ** (maxlevel - level)
    lw, lh = int(math.ceil(W / scale)), int(math.ceil(H / scale))
    cols = int(math.ceil(lw / TS))
    rows = int(math.ceil(lh / TS))
    print("level size %dx%d -> %d cols x %d rows = %d tiles" % (lw, lh, cols, rows, cols * rows))

    canvas = Image.new("RGB", (lw, lh), "white")
    urls, coords = [], []
    for r in range(rows):
        for c in range(cols):
            urls.append((BASE % arkid) + "/image_files/%d/%d_%d.%s" % (level, c, r, FMT))
            coords.append((c, r))

    got = 0
    CH = 12
    for i in range(0, len(urls), CH):
        batch = urls[i:i + CH]
        res = js_b64_many(batch)
        for k, data in enumerate(res):
            c, r = coords[i + k]
            if not isinstance(data, str) or not data.startswith("data:"):
                print("  tile %d_%d FAILED: %s" % (c, r, str(data)[:60]))
                continue
            raw = base64.b64decode(data.split(",", 1)[1])
            im = Image.open(io.BytesIO(raw))
            x = c * TS - (OV if c > 0 else 0)
            y = r * TS - (OV if r > 0 else 0)
            canvas.paste(im, (x, y))
            got += 1
        print("  %d/%d tiles" % (got, len(urls)))

    if got == 0:
        print("NO TILES FETCHED")
        sys.exit(2)
    canvas.save(out, quality=95)
    print("WROTE %s  %dx%d  (%d of %d tiles)" % (out, canvas.size[0], canvas.size[1], got, len(urls)))


if __name__ == "__main__":
    main()
