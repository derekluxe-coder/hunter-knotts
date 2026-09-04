import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

# record links are anchors in the results; extract hrefs containing /ark:/
js = """
(function(){
  const links = [...document.querySelectorAll('a[href*="/ark:/"]')].map(a => a.href);
  return JSON.stringify(links.slice(0, 12));
})()
"""
print(str(bw.evaluate_await(js))[:1500])
