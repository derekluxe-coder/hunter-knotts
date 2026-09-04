import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

js_opts = ("(function(){const s=document.getElementById('BrowseLevel');"
           "return JSON.stringify([...s.options].map(o=>[o.value,o.textContent]));})()")
print('L0:', str(bw.evaluate_await(js_opts))[:500])
