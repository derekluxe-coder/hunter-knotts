import importlib.util, os, sys, time, tempfile, json, pathlib
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
R = r"C:\users\derek\hunter-knotts"
ck = load("ck", R + r"\.claude\hooks\checkpoint.py")
cg = load("cg", R + r"\.claude\hooks\corrections-gate.py")

print("=== A. is PIN.md durable at all? ===")
print("durable({'.claude/PIN.md'}) ->", ck.durable({".claude/PIN.md"}))
print("durable({'NEXT_SESSION.md','CLAUDE.md'}) ->", ck.durable({"NEXT_SESSION.md","CLAUDE.md"}))

print("\n=== B. reasoned_hold under CWD != project root ===")
os.chdir(tempfile.mkdtemp())
print("cwd:", os.getcwd())
print("reasoned_hold('NEXT_SESSION.md') ->", ck.reasoned_hold("NEXT_SESSION.md"), "(file mtime is 0 min old in repo)")
print("reasoned_hold('CLAUDE.md')       ->", ck.reasoned_hold("CLAUDE.md"))
print("reasoned_hold('.claude/PIN.md')  ->", ck.reasoned_hold(".claude/PIN.md"))
os.chdir(R)
print("cwd:", os.getcwd())
print("reasoned_hold('NEXT_SESSION.md') ->", ck.reasoned_hold("NEXT_SESSION.md"))

print("\n=== C. REASONED prefix matching ===")
tmp = pathlib.Path(tempfile.mkdtemp()); os.chdir(tmp)
for n in ("CLAUDE.md.bak","CLAUDE.md.orig","NEXT_SESSION.md.tmp"):
    (tmp/n).write_text("x")
    print(f"reasoned_hold({n!r}) -> {ck.reasoned_hold(n)}   durable -> {ck.durable({n})}")
(tmp/"tools").mkdir(); (tmp/"tools"/"CLAUDE.md").write_text("x")
print("reasoned_hold('tools/CLAUDE.md') ->", ck.reasoned_hold("tools/CLAUDE.md"), " durable ->", ck.durable({"tools/CLAUDE.md"}))
os.chdir(R)

print("\n=== D. is_corrective on real Derek-shaped messages ===")
cases = [
 "No.",
 "no",
 "Stop.",
 "Wait.",
 "Why are you still using the wrong county?",
 "The cert says Wayne County, not Randolph. Did you even read band 3? Fix E0332 and re-run the gate.",
 "You registered the disputed death date anyway. Why? Pull it out of E0332 and log the dispute instead.",
 "Where did we leave off?",
 "ahn 99's maiden surname is the father's surname - that is not established. Are you claiming it is?",
 "Go.",
 "Never register a reading while routing is Z.ai. Do you understand?",
 "that's wrong",
]
for c in cases:
    print(f"  corrective={cg.is_corrective(c)!s:<5} len={len(c):<4} {c!r}")
