"""Report a helper's state from the live system: pidfile, process by PID (never by pattern), log."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
log, pidf = os.path.join(HERE, f"{tag}.log"), os.path.join(HERE, f"{tag}.pid")
pid = open(pidf).read().strip() if os.path.exists(pidf) else None
alive = None
if pid:
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    alive = f'"{pid}"' in out
    print("pidfile", pid, "| process", "ALIVE: " + out.strip() if alive else "NOT RUNNING")
else:
    print("no pidfile")
print(open(log, encoding="utf-8").read() if os.path.exists(log) else "no log")
