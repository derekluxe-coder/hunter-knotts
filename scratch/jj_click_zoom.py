import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def rect_of(selector_js):
    return json.loads(bw.evaluate("JSON.stringify((function(){var b=%s;if(!b)return null;var r=b.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};})())" % selector_js))

def cdp_click(x, y):
    for typ, btn in (("mousePressed", "left"), ("mouseReleased", "left")):
        bw._call("Input.dispatchMouseEvent", {"type": typ, "x": x, "y": y, "button": btn, "clickCount": 1})

def transform():
    return bw.evaluate("(function(){var g=document.querySelector('svg g[transform]');return g?g.getAttribute('transform'):'none';})()")

if __name__ == '__main__':
    sel = "Array.prototype.slice.call(document.querySelectorAll('button')).filter(function(x){return ((x.getAttribute('aria-label')||'')+' '+(x.innerText||'')).indexOf('Zoom in')>=0;})[0]"
    for i in range(3):
        r = rect_of(sel)
        print('zoom btn rect:', r, '| t:', transform())
        if not r:
            print('BUTTON NOT FOUND'); break
        cdp_click(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2)
        time.sleep(2.2)
    print('final transform:', transform())
    print(bw.screenshot('jj_1112_zoom3'))
