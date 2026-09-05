import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

# The browse panel may need opening: try the filmstrip/dir buttons, then dump all clickable text
js = """
(function(){
  const out = {buttons: [], selects: [], links: []};
  document.querySelectorAll('button, [role=button]').forEach(b => {
    const t = (b.textContent||'').trim(); if (t && t.length < 60 && b.offsetParent) out.buttons.push(t);
  });
  document.querySelectorAll('select').forEach(s => out.selects.push({id: s.id, n: s.options.length,
    opts: [...s.options].slice(0,50).map(o=>o.textContent.trim())}));
  return JSON.stringify(out);
})()
"""
r = str(bw.evaluate_await(js))
print(r[:3000])
