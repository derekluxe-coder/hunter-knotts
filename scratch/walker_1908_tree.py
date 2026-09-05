import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def tree_items():
    js = """
    (function(){
      const nodes = [...document.querySelectorAll('[role="treeitem"], .browseItem, [data-marker*="browse"]')];
      return JSON.stringify(nodes.slice(0,80).map(n => ({
        t: (n.textContent||'').trim().slice(0,60), vis: n.offsetParent !== null
      })).filter(x => x.t));
    })()
    """
    return str(bw.evaluate_await(js))

print("TREE NOW:", tree_items()[:1500])
