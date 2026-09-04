import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw
import obit_flow

def capture(record_href, shot_name, zooms=3):
    bw.navigate('https://www.ancestry.com' + record_href, wait=8)
    time.sleep(2)
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    grab = False
    details = []
    for l in lines:
        if l == 'Detail' or 'How to evaluate details' in l:
            grab = True
            continue
        if grab:
            if 'These facts' in l or l == 'Source':
                break
            details.append(l[:120])
    npurl = None
    for pat in ["newspapers.com/image/"]:
        npurl = bw.evaluate("""(function(){
          var as = Array.prototype.slice.call(document.querySelectorAll('a'));
          for (var i = 0; i < as.length; i++) {
            var h = as[i].getAttribute('href') || '';
            if (h.indexOf('%s') >= 0) return h;
          }
          return null;})()""" % pat)
        if npurl: break
    print('NEWSPAPERS URL:', npurl)
    for d in details:
        print(' ', d)
    if npurl:
        bw.navigate(npurl, wait=10)
        time.sleep(4)
        for i in range(zooms):
            bw.evaluate("(function(){var bs=Array.prototype.slice.call(document.querySelectorAll('button'));for(var j=0;j<bs.length;j++){var t=((bs[j].getAttribute('aria-label')||'')+' '+(bs[j].title||'')+' '+(bs[j].innerText||''));if(t.indexOf('Zoom in')>=0){bs[j].click();return 1;}}return 0;})()")
            time.sleep(2)
        print(bw.screenshot(shot_name))

if __name__ == '__main__':
    capture(sys.argv[1], sys.argv[2])
