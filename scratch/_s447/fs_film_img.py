"""Open a FamilySearch film image (human-paced) and return the image ark id the viewer loads.
usage: fs_film_img.py <dgs9> <i> [<i> ...]   (i is the viewer's own 'i=' index)"""
import sys, time, json, re
sys.path.insert(0, "tools")
import browser_worker as bw

def ark_for(dgs, i):
    bw.navigate("https://www.familysearch.org/search/film/%s?i=%s&cat=71057" % (dgs, i), wait=8)
    ids = []
    for _ in range(12):
        time.sleep(2)
        res = bw.evaluate("""(function(){var o=[];performance.getEntriesByType('resource').forEach(function(e){
            var m=e.name.match(/dz\/v1\/([^\/]+)\/image/); if(m)o.push(m[1]);});return o;})()""") or []
        ids = list(dict.fromkeys(res))
        if ids:
            break
    lab = bw.evaluate("""(function(){var e=document.querySelector('input[type=number],input[aria-label*=mage]');return e?e.value:'';})()""")
    return ids, lab

if __name__ == "__main__":
    dgs = sys.argv[1]
    for i in sys.argv[2:]:
        ids, lab = ark_for(dgs, i)
        print("i=%s viewer-box=%r image-ids=%s" % (i, lab, ids))
        time.sleep(2)
