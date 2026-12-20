"""Measure whether --strict-mcp-config actually removes MCP servers from a
blind reader's context. Reads the CLI's own init event (stream-json), which
lists mcp_servers and tools as the session really has them."""
import json, subprocess, sys, tempfile, shutil, os

exe = shutil.which("claude")
print("exe:", exe)

BASE = ["-p", "--output-format", "stream-json", "--verbose",
        "--allowedTools", "Read",
        "--disallowedTools", "Bash", "Glob", "Grep", "Write", "Edit"]

def probe(label, extra):
    with tempfile.TemporaryDirectory(prefix="hk_probe_") as d:
        cmd = [exe] + BASE + extra
        p = subprocess.run(cmd, cwd=d, input="Reply with the single word OK.",
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600)
        init = None
        for line in (p.stdout or "").splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                init = ev
                break
        print("=" * 70)
        print(label, "| exit", p.returncode)
        if init is None:
            print("  NO init event. stdout head:", (p.stdout or "")[:400])
            print("  stderr head:", (p.stderr or "")[:400])
            return
        srv = init.get("mcp_servers") or []
        print("  mcp_servers count:", len(srv))
        for s in srv:
            print("   -", s.get("name"), s.get("status"))
        tools = init.get("tools") or []
        mcp_tools = [t for t in tools if str(t).startswith("mcp__")]
        print("  tool count:", len(tools), "| mcp__ tools:", len(mcp_tools))
        print("  sample mcp tools:", mcp_tools[:5])
        print("  slash/agents keys present:", sorted(k for k in init if k not in ("type","subtype")))

probe("A BASELINE (today's reader flag shape)", [])
probe("B WITH --strict-mcp-config", ["--strict-mcp-config"])
