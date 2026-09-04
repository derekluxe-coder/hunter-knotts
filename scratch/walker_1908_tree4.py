import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """
(function(){
  const sels = [...document.querySelectorAll('select')];
  const s = sels[1];
  const opt = [...s.options].find(o => o.textContent.trim() === 'All');
  s.value = opt.value;
  s.dispatchEvent(new Event('change', {bubbles: true}));
  return 'SET All';
})()
"""
print(str(bw.evaluate_await(js)))
time.sleep(8)
js2 = """
(function(){
  return JSON.stringify([...document.querySelectorAll('select')].map(s => ({
    n: s.options.length, opts: [...s.options].slice(0,140).map(o=>o.textContent.trim())
  })));
})()
"""
print(str(bw.evaluate_await(js2))[:4500])
