"""Probe the matches/search API response shape with an in-page fetch."""
import sys, json, time
sys.path.insert(0, r'C:\Users\derek\hunter-knotts\tools')
import browser_worker as bw

bw.connect_to("familytreedna")

body = json.load(open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_posts.json"))[0]["body"]
req = json.loads(body)
req["searchRequest"]["pageSize"] = 5
req["searchRequest"]["offset"] = 0

js = """fetch('/my/familyfinder/matches/search', {
  method: 'POST',
  credentials: 'include',
  headers: {'Content-Type': 'application/json'},
  body: %s
}).then(function(r){ return r.text(); })""" % json.dumps(json.dumps(req))

txt = bw.evaluate_await(js, timeout=60)
print("status len:", len(txt) if txt else txt)
data = json.loads(txt)

def shape(o, depth=0, key=''):
    pad = '  ' * depth
    if isinstance(o, dict):
        print(pad + key + ' {' + ','.join(list(o.keys())[:25]) + '}')
        if depth < 2:
            for k, v in list(o.items())[:12]:
                shape(v, depth + 1, k)
    elif isinstance(o, list):
        print(pad + key + ' [len=' + str(len(o)) + ']')
        if o and depth < 2:
            shape(o[0], depth + 1, key + '[0]')
    else:
        s = str(o)
        print(pad + key + ' = ' + s[:80])

shape(data)
with open(r"C:\Users\derek\hunter-knotts\scratch\ftdna_probe_resp.json", "w") as f:
    f.write(txt)
