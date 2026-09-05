import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def cdp_click(x, y):
    for typ in ("mousePressed", "mouseReleased"):
        bw._call("Input.dispatchMouseEvent", {"type": typ, "x": x, "y": y, "button": "left", "clickCount": 1})

def zoom(n=3):
    for i in range(n):
        r = json.loads(bw.evaluate("JSON.stringify((function(){var b=Array.prototype.slice.call(document.querySelectorAll('button')).filter(function(x){return ((x.getAttribute('aria-label')||'')+' '+(x.innerText||'')).indexOf('Zoom in')>=0;})[0];if(!b)return null;var r=b.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};})())") or 'null')
        if not r:
            return False
        cdp_click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
        time.sleep(1.8)
    return True

# (image_id, matches_on_page, label) for the Polly window sweep
PAGES = [
    (1013063836, 2, 'd0807_p1'),
    (1013063842, 2, 'd1214_p1'),
    (1013063844, 1, 'd1214_p3'),
    (1013063847, 2, 'd1214_p6'),
    (1013063852, 2, 'd1221_p5'),
    (1013063853, 1, 'd1221_p6'),
    (1013063854, 2, 'd1228_p1'),
    (1013063859, 1, 'j0104_p2'),
    (1013063860, 3, 'j0104_p3'),
    (1013063866, 3, 'j0111_p3'),
]

done = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else set()
for img, nmatch, label in PAGES:
    for m in range(1, nmatch + 1):
        key = f'{label}_m{m}'
        if key in done:
            continue
        url = f'https://www.newspapers.com/image/{img}/?terms=Walker&match={m}'
        bw.navigate(url, wait=7)
        time.sleep(2.5)
        zoom(3)
        time.sleep(0.8)
        out = bw.screenshot('pollysw_' + key)
        print(key, out.get('bytes'))
