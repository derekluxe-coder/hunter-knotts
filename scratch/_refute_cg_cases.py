import importlib.util
s=importlib.util.spec_from_file_location('cg',r'C:\users\derek\hunter-knotts\.claude\hooks\corrections-gate.py')
cg=importlib.util.module_from_spec(s); s.loader.exec_module(cg)
cases=[
 "Why are you still using Randolph County when the certificate says Wayne? Fix E0332.",
 "The cert says Wayne County, not Randolph. Did you even read band 3? Fix E0332 and re-run the gate.",
 "ahn 99's maiden surname is the father's surname - that is not established. Are you claiming it is?",
 "Never register a reading while routing is Z.ai. Do you understand?",
 "You registered the disputed death date anyway. Why? Pull it out of E0332 and log the dispute instead.",
 "No.",
 "Stop.",
 "Wait.",
 "that's wrong",
 # same content, no question mark
 "The cert says Wayne County, not Randolph. Fix E0332 and re-run the gate.",
 "Fix E0332. The county is Wayne.",
]
for c in cases:
    print(f"corrective={cg.is_corrective(c)!s:<5} len={len(c):<4} {c!r}")
