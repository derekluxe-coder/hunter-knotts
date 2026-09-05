import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def mouse(typ, x, y, extra=None):
    p = {"type": typ, "x": x, "y": y, "button": "left"}
    if extra: p.update(extra)
    bw._call("Input.dispatchMouseEvent", p)

def zoom(n=3):
    for i in range(n):
        r = json.loads(bw.evaluate("JSON.stringify((function(){var b=Array.prototype.slice.call(document.querySelectorAll('button')).filter(function(x){return ((x.getAttribute('aria-label')||'')+' '+(x.innerText||'')).indexOf('Zoom in')>=0;})[0];if(!b)return null;var r=b.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};})())") or 'null')
        if not r: return
        for typ in ("mousePressed", "mouseReleased"):
            bw._call("Input.dispatchMouseEvent", {"type": typ, "x": r['x']+r['w']/2, "y": r['y']+r['h']/2, "button": "left", "clickCount": 1})
        time.sleep(1.8)

def drag(dx, dy):
    cx, cy = 700, 420
    mouse("mousePressed", cx, cy)
    steps = 10
    for i in range(1, steps + 1):
        time.sleep(0.05)
        mouse("mouseMoved", cx + dx * i / steps, cy + dy * i / steps)
    mouse("mouseReleased", cx + dx, cy + dy)
    time.sleep(1.2)

if __name__ == '__main__':
    url, base = sys.argv[1], sys.argv[2]
    bw.navigate(url, wait=8)
    time.sleep(3)
    zoom(3)
    print(bw.screenshot(base + '_mid'))
    drag(0, -330)
    print(bw.screenshot(base + '_up'))
    drag(0, 660)
    print(bw.screenshot(base + '_down'))
