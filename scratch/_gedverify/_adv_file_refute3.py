import json,io,os
ROOT=r"C:\users\derek\hunter-knotts"
S=json.load(io.open(os.path.join(ROOT,"record","sources.json"),encoding="utf-8"))
opaque=[s for s in S if ":" in s["id"].split("/")[0]]
print("opaque-id sources:",len(opaque))
diff=[s for s in S if s.get("image") and s["image"]!=s["id"]]
print("sources where image != id:",len(diff))
for s in diff[:40]:
    print("  id=",s["id"],"\n     image=",s["image"],
          " exists@deploy/main:",os.path.isfile(os.path.join(ROOT,"deploy","main",s["image"].replace("/",os.sep))),
          " pending:",s.get("image_pending"), " on_server:",s.get("on_server"))
noimg=[s for s in S if not s.get("image")]
print("sources with NO image field:",[s["id"] for s in noimg])
# the 6 dead media ids
dead=["media/251_03161_fiche03_frame0015_deathindex_machine_finding_aid.jpg",
"media/252_03161_fiche03_frame0016_deathindex_machine_finding_aid.jpg",
"media/253_03161_fiche03_frame0017_deathindex_machine_finding_aid.jpg",
"media/254_03161_fiche03_frame0018_deathindex_machine_finding_aid.jpg",
"media/255_03161_fiche03_frame0022_deathindex_machine_finding_aid.jpg",
"media/census_1950_ed3442_sh24.jpg"]
for d in dead:
    r=[s for s in S if s["id"]==d]
    r=r[0] if r else None
    print("DEAD:",d,"| image_pending:",r.get("image_pending") if r else "?",
          "| on_server:",r.get("on_server") if r else "?",
          "| superseded_by:",r.get("superseded_by") if r else "?")
# opaque ids: pending status
import collections
c=collections.Counter((bool(s.get("image_pending")),bool(s.get("on_server"))) for s in opaque)
print("opaque (image_pending,on_server) ->",c)
print("opaque image field values distinct from id?", sum(1 for s in opaque if s.get("image")!=s["id"]))
for s in opaque[:6]:
    print("   ",s["id"],"| image=",s.get("image"),"| pending=",s.get("image_pending"))
