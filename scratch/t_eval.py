import sys
sys.path.insert(0, 'tools')
import browser_worker as bw
print('trivial:', str(bw.evaluate_await("1+1")))
print('doc:', str(bw.evaluate_await("document.title"))[:100])
print('sel:', str(bw.evaluate_await("(function(){const s=document.getElementById('BrowseLevel'); return s? 'FOUND':'MISSING';})()")))
