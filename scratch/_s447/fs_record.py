"""Open FamilySearch index records (human-paced) and report their fields and image link."""
import sys, time, json
sys.path.insert(0, "tools")
import browser_worker as bw

def record(ark):
    bw.navigate("https://www.familysearch.org/ark:/61903/%s?lang=en" % ark, wait=7)
    time.sleep(2)
    t = bw.read_text("body", limit=12000)["text"]
    i = t.find("Cite This Record"); j = t.find("Attached in Tree")
    j = j if j > 0 else t.find("Still Looking")
    body = t[i:j] if i >= 0 else t[:3000]
    links = bw.evaluate("""(function(){var o=[];document.querySelectorAll('a,button').forEach(function(e){
        var h=e.href||'';var tx=(e.innerText||'').trim();
        if(/3:1:|\/film\/|image|ORIGINAL/i.test(h+' '+tx)) o.push(tx.slice(0,40)+' => '+h);});return o;})()""")
    return body, links

if __name__ == "__main__":
    for ark in sys.argv[1:]:
        body, links = record(ark)
        print("=" * 30, ark)
        print(" ".join(body.split())[:1500])
        print("LINKS:", links)
        time.sleep(2)
