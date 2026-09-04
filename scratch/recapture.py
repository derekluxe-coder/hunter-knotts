import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

def zoom(n=3):
    for i in range(n):
        bw.evaluate("(function(){var b=Array.prototype.slice.call(document.querySelectorAll('button,[role=button],[aria-label]')).filter(function(x){return /zoom in/i.test(x.getAttribute('aria-label')||'')||/zoom in/i.test(x.innerText||'');});if(b.length){b[0].click();return 1;}return 0;})()")
        time.sleep(2)

# --- Martha obit: viewer already visited; re-navigate to the article
bw.navigate('https://www.newspapers.com/image/353623701/?article=e2ec9d02-5900-428b-b834-903cc43a9d6f', wait=10)
time.sleep(4)
zoom(3)
# pan right across the article in 3 shots
for dx, name in [(0, 'martha_obit_z1'), (350, 'martha_obit_z2')]:
    if dx:
        bw.evaluate("(function(){var v=document.querySelector('.viewer-container,[class*=viewer]');if(v){v.scrollBy(%d,0);}return 1;})()" % dx)
        time.sleep(2)
    print(bw.screenshot(name))
print('URL:', bw.evaluate('location.href')[:120])
