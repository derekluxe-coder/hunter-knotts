"""Measure what a reader spawned the reader_isolation way SEES at startup,
in a plain temp dir vs inside an orphan-branch git worktree (Derek, 30 Sep:
"Isolate readers and reviewers in worktrees"). Same CLI flags as
tools/reader_isolation.py; prompt on stdin; answer from the JSON envelope."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from reader_isolation import claude_exe, answering_models
PROBE = ("This is a harness diagnostic, not a task. Report, verbatim where possible, "
         "everything in your context OTHER than this message: (1) your working directory; "
         "(2) any git information (branch, status, recent commits) - quote it; "
         "(3) any CLAUDE.md or project instructions - quote their first 3 lines and name "
         "their file paths; (4) any memory / MEMORY.md content - quote it; (5) any "
         "hunter-knotts, genealogy or family names you were told about. Write NONE for "
         "any item absent. Do not use any tool.")
def run(cwd, model):
    cmd = [claude_exe(), "-p", "--output-format", "json", "--model", model,
           "--allowedTools", "Read", "--disallowedTools", "Bash", "Glob", "Grep",
           "Write", "Edit"]
    p = subprocess.run(cmd, cwd=cwd, input=PROBE, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    try:
        env = json.loads(p.stdout)
    except ValueError:
        return {"rc": p.returncode, "raw": p.stdout[-2000:], "err": p.stderr[-1000:]}
    return {"rc": p.returncode, "models": answering_models(env), "result": env.get("result")}
if __name__ == "__main__":
    where, model = sys.argv[1], sys.argv[2]
    if where == "temp":
        with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
            out = run(d, model); out["cwd"] = d
    else:
        d = tempfile.mkdtemp(prefix="hk_blind_", dir=where)
        out = run(d, model); out["cwd"] = d
    print(json.dumps(out, ensure_ascii=False, indent=1))
