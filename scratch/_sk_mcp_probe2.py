"""What ELSE does the blind reader inherit besides MCP? Dump the init event's
context-bearing fields with and without --strict-mcp-config."""
import json, subprocess, shutil, tempfile

exe = shutil.which("claude")
BASE = ["-p", "--output-format", "stream-json", "--verbose",
        "--allowedTools", "Read",
        "--disallowedTools", "Bash", "Glob", "Grep", "Write", "Edit"]
KEYS = ("memory_paths", "skills", "plugins", "agents", "slash_commands",
        "apiKeySource", "model", "cwd", "output_style")

def probe(label, extra):
    with tempfile.TemporaryDirectory(prefix="hk_probe2_") as d:
        p = subprocess.run([exe] + BASE + extra, cwd=d,
                           input="Reply with the single word OK.",
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600)
        for line in (p.stdout or "").splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                print("=" * 70)
                print(label, "| exit", p.returncode)
                for k in KEYS:
                    v = ev.get(k)
                    if isinstance(v, list):
                        print(f"  {k}: n={len(v)} {json.dumps(v)[:600]}")
                    else:
                        print(f"  {k}: {json.dumps(v)[:300]}")
                return
        print(label, "NO init event", (p.stderr or "")[:300])

probe("B WITH --strict-mcp-config", ["--strict-mcp-config"])
