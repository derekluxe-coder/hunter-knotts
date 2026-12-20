import os, re, sys, json, io, contextlib
ROOT = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import dna_crosscheck as D

rows, meta = D.load_matches()
top = sorted(rows, key=lambda r: -r["cM"])
SN = top[0]["_lastname_raw"]

blob = D.build()                      # did NOT raise -> gate passed
s = json.dumps(blob, ensure_ascii=False)
print("[1] build() completed, gate did not trip")
print("[2] top-row surname present in JSON output (word-boundary)?",
      bool(re.search(r"\b" + re.escape(SN) + r"\b", s)))
print("[3] case-insensitive substring anywhere in JSON output?", SN.lower() in s.lower())

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    D.print_report(blob, limit=999)
t = buf.getvalue()
print("[4] surname anywhere in printed human report?", SN.lower() in t.lower(), "(report chars:", len(t), ")")

# [5] prove the gate CAN fail: inject the surname into a scoped field
bad = json.loads(s)
bad["conflicts"][0]["gap"] = bad["conflicts"][0]["gap"] + " " + SN + " "
try:
    D.assert_privacy(bad, must_not_appear={SN})
    print("[5] GATE DID NOT FIRE on an injected leak  <-- check cannot fail")
except SystemExit as e:
    print("[5] gate fired on injected leak:", e)

# [6] is it in the SOURCE of the tool itself?
src = open(os.path.join(ROOT, "tools", "dna_crosscheck.py"), encoding="utf-8").read()
hits = [(i + 1, ln) for i, ln in enumerate(src.splitlines()) if re.search(SN, ln, re.I)]
print("[6] occurrences of the living top-match surname in tools/dna_crosscheck.py:",
      [h[0] for h in hits])

# [7] multi-token latent hole
print("[7] top lastName token count:", len(SN.split()),
      "| gate searches the WHOLE string only:", repr("<" + str(len(SN)) + " chars>"))
