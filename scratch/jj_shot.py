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
            print('no zoom button'); return
        cdp_click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
        time.sleep(2.0)

if __name__ == '__main__':
    url, name = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    bw.navigate(url, wait=8)
    time.sleep(3)
    zoom(n)
    time.sleep(1)
    print(bw.screenshot(name))
