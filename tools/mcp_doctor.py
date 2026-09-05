"""mcp_doctor — one command, the truth about MCP attachment on this machine.

The desktop host log's "mcpServerCount:0" is structurally always 0 in this
build (the desktop passes no MCP config through the protocol; the runtime
self-loads config files). The REAL evidence is in the agent-side JSONL logs:
  ~/.zcode/cli/log/zcode-<date>.jsonl   (events: mcp.startup.completed,
  mcp.server.connect..., bootstrap.app.startup.mcp.completed)

What this prints:
  1. Latest MCP startup record (server count, connected/failed, tool count)
     with its timestamp, from the newest agent log.
  2. Per-server outcomes since that startup (connected/failed + error text).
  3. Config-file audit of ~/.zcode/cli/config.json and any workspace
     .zcode/config.json: the known silent-failure pitfalls (wrong key names,
     array command, unknown keys, ${} templates, disabled, spaced unquoted
     paths in args, .agents shadowing).

Usage:  python tools/mcp_doctor.py [workspace_dir ...]
Exit 0 always — it reports, it does not judge.
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
AGENT_LOG_DIR = os.path.join(HOME, ".zcode", "cli", "log")
USER_CONFIG = os.path.join(HOME, ".zcode", "cli", "config.json")

KNOWN_KEYS = {"type", "command", "args", "cwd", "env", "enabled", "timeoutMs",
              "url", "headers"}


def latest_agent_log():
    logs = sorted(glob.glob(os.path.join(AGENT_LOG_DIR, "zcode-*.jsonl")))
    return logs[-1] if logs else None


def scan_log(path: str):
    events, per_server = [], {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"mcp' not in line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ev = rec.get("event") or rec.get("type") or ""
            data = rec.get("data") if isinstance(rec.get("data"), dict) else rec
            if "mcp.startup.completed" in ev or "startup.mcp.completed" in ev:
                events.append(("STARTUP", rec.get("ts") or rec.get("time") or "?", data))
            name = data.get("mcpServerName") or rec.get("mcpServerName")
            if name and ("connect" in ev or "server" in ev):
                per_server.setdefault(name, []).append(
                    (rec.get("ts") or "?", ev, str(data.get("error") or data.get("status") or "")))
    return events, per_server


def audit_config(path: str, scope: str):
    issues = []
    if not os.path.exists(path):
        return None
    try:
        cfg = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return [f"JSON INVALID: {e}"]
    servers = ((cfg.get("mcp") or {}).get("servers")) or {}
    for name, s in servers.items():
        if not isinstance(s, dict):
            issues.append(f"{name}: entry is not an object")
            continue
        if s.get("enabled") is False:
            issues.append(f"{name}: disabled (skipped by design)")
        if "environment" in s:
            issues.append(f"{name}: legacy 'environment' key -> desktop path expects 'env' (pitfall 13)")
        if not isinstance(s.get("command", ""), str):
            issues.append(f"{name}: command is not a string (pitfall 14)")
        unknown = set(s) - KNOWN_KEYS
        if unknown:
            issues.append(f"{name}: unknown keys {sorted(unknown)} -> server silently dropped (pitfall 5)")
        if re.search(r"\$\{[^}]*\}", json.dumps(s)):
            issues.append(f"{name}: contains ${{...}} template -> NOT expanded in config files (pitfall 3)")
        for a in s.get("args", []) or []:
            if isinstance(a, str) and " " in a and not a.startswith("/"):
                issues.append(f"{name}: arg with unquoted space: {a!r} (the proven 'C:\\Program' killer)")
        if s.get("command") == "npx":
            issues.append(f"{name}: npx launch -> needs npm registry at startup; flaky-DNS timeout risk")
    # .agents fallback shadowing (same scope)
    agents = os.path.join(os.path.dirname(path), "..", ".agents", "mcp.json")
    agents = os.path.normpath(agents)
    if servers and os.path.exists(agents):
        issues.append(f"~/.agents/mcp.json exists but is SHADOWED (this scope's .zcode defines servers)")
    return issues or ["clean"]


def main():
    print(f"== agent log dir: {AGENT_LOG_DIR}")
    log = latest_agent_log()
    if not log:
        print("NO agent logs found — nothing started yet?")
    else:
        print(f"== newest log: {os.path.basename(log)}")
        events, per_server = scan_log(log)
        if events:
            _, ts, data = events[-1]
            print(f"   last MCP STARTUP @ {ts}: {json.dumps(data)[:400]}")
        else:
            print("   no mcp.startup.completed in this log (server never finished starting,")
            print("   or the agent process predates this log — check the previous day's file)")
        for name, evs in sorted(per_server.items()):
            last = evs[-1]
            status = "FAILED" if "Failed" in last[1] or last[2][:6].lower() in ("error:", "connec") else last[1].split(".")[-1]
            print(f"   {name:28s} {last[1]}  {last[2][:120]}")
    print(f"\n== user config: {USER_CONFIG}")
    r = audit_config(USER_CONFIG, "user")
    for line in r or ["(missing)"]:
        print("   " + line)
    for ws in sys.argv[1:] or [r"C:\Users\derek\hunter-knotts", r"C:\Users\derek\Downloads\hunter-knotts-toolkit"]:
        p = os.path.join(ws, ".zcode", "config.json")
        print(f"\n== workspace config: {p}")
        r = audit_config(p, "workspace")
        for line in r or ["(none)"]:
            print("   " + line)
    print("\nVerdict rule: STARTUP shows connected>0 AND your server absent from FAILED => attached.")
    print("If config is clean but the server failed anyway: run the selftest "
          "(tools/server_selftest.py), then fully quit ZCode (check Task Manager",
          "for lingering processes) and restart — failed servers are never retried.")


if __name__ == "__main__":
    main()
