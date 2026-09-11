"""Capture a FamilySearch image at NATIVE resolution by its ark, through the
research browser so the signed-in session cookie goes with the request.

Engineering debt 10 has stood since 5 Sep: "anc_capture.py has no FamilySearch
equivalent; FamilySearch pages are still screenshot captures (media/323 is 434 px
wide)". A 434-px page cannot carry a blind read. This is the equivalent.

FamilySearch serves the whole page JPEG from its deepzoom storage service at
  /service/records/storage/deepzoomcloud/dz/v1/<ark>/$dist
so no tiling or stitching is needed. The bytes are fetched IN-PAGE (the anc_capture
pattern), base64'd, and returned over CDP.

  tools\venv\Scripts\python.exe scratch/rt26/fs_capture.py <ark-id> <out.jpg>
     ark-id like 3:1:S3HY-6FMQ-PQR   (with or without the ark:/61903/ prefix)
"""
import base64
import json
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

DIST = ("https://www.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/"
        "ark:/61903/%s/$dist")


def fetch_b64(url, timeout=180):
    js = """
    (function(){
      return fetch(%s,{credentials:'include'})
        .then(function(r){ if(!r.ok) return 'HTTPERR '+r.status;
                           return r.blob(); })
        .then(function(b){
           if(typeof b === 'string') return b;
           return new Promise(function(res){
             var fr=new FileReader();
             fr.onloadend=function(){ res('OK '+b.type+' '+b.size+' '+fr.result); };
             fr.readAsDataURL(b);
           });
        })
        .catch(function(e){ return 'ERR '+e; });
    })()
    """ % json.dumps(url)
    return bw.evaluate_await(js, timeout=timeout)


def main():
    arkid = sys.argv[1]
    out = sys.argv[2]
    if arkid.startswith("ark:/61903/"):
        arkid = arkid[len("ark:/61903/"):]

    # land on the viewer first so the app's auth/session context is established
    bw.navigate("https://www.familysearch.org/ark:/61903/" + arkid, wait=6.0)
    time.sleep(4)

    url = DIST % arkid
    print("FETCH:", url)
    r = fetch_b64(url)
    if not r:
        print("NO RESPONSE")
        sys.exit(1)
    r = str(r)
    if not r.startswith("OK "):
        print("FAILED:", r[:300])
        sys.exit(2)
    head, b64 = r.split(",", 1)
    parts = head.split(" ", 3)
    print("content-type:", parts[1], " bytes reported:", parts[2])
    data = base64.b64decode(b64)
    with open(out, "wb") as fh:
        fh.write(data)
    print("WROTE %s  %d bytes" % (out, len(data)))
    try:
        from PIL import Image
        im = Image.open(out)
        print("DIMENSIONS: %dx%d  mode=%s" % (im.size[0], im.size[1], im.mode))
    except Exception as e:
        print("(PIL could not open it: %s)" % e)


if __name__ == "__main__":
    main()
