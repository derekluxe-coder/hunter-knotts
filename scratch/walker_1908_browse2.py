import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def setselect(sel, val):
    js = """
    (function(){
      const s = document.getElementById(arguments[0]);
      s.value = arguments[1];
      s.dispatchEvent(new Event('change', {bubbles: true}));
      return s.value;
    })()
    """
    return str(bw.evaluate_await(js, ) if False else bw.evaluate(
        "(function(){const s=document.getElementById('%s');s.value='%s';s.dispatchEvent(new Event('change',{bubbles:true}));return s.value;})()" % (sel, val)))

# pick "Death Records, 1852-1910" — find its value first
vals = str(bw.evaluate("(function(){const s=document.getElementById('BrowseLevel');return JSON.stringify([...s.options].map(o=>[o.value,o.textContent]));})()"))
print('BrowseLevel options:', vals[:400])
