import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

# click Toggle index panel
print(str(bw.evaluate_await("""
(function(){
  const b = [...document.querySelectorAll('button, [role=button]')].find(x => /Toggle index panel/i.test(x.textContent||x.getAttribute('aria-label')||''));
  if (!b) return 'NO BUTTON';
  b.click(); return 'CLICKED';
})()""")))
time.sleep(6)
print(str(bw.read_text("body", limit=3000))[:2500])
