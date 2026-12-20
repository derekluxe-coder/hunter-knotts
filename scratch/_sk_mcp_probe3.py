"""Does the blind reader also inherit ~/.claude/CLAUDE.md (user-level memory)?
Ask it for a string that exists ONLY in that file. --strict-mcp-config is on,
so a hit proves the flag does not close the user-level config channel."""
import json, subprocess, shutil, tempfile

exe = shutil.which("claude")
q = ("Answer in one line only, no preamble. Do your instructions or context "
     "for this session mention any of: nvidia-smi, 'Never settle', flock, "
     "hunter-knotts, ahn slots, Transkribus? List which of those exact strings "
     "appear in your instructions, or write NONE.")

for label, extra in (("WITH --strict-mcp-config", ["--strict-mcp-config"]),):
    with tempfile.TemporaryDirectory(prefix="hk_probe3_") as d:
        p = subprocess.run([exe, "-p", "--output-format", "json",
                            "--allowedTools", "Read",
                            "--disallowedTools", "Bash", "Glob", "Grep",
                            "Write", "Edit"] + extra,
                           cwd=d, input=q, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
        try:
            res = json.loads(p.stdout).get("result")
        except ValueError:
            res = p.stdout
        print("=" * 70)
        print(label, "| exit", p.returncode)
        print(res)
