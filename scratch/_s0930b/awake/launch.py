"""Launch awake_until.py fully detached (survives this shell). usage: launch.py <tag> <deadline-iso|+seconds>"""
import datetime, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PYW = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
tag, when = sys.argv[1], sys.argv[2]
if when.startswith("+"):
    when = (datetime.datetime.now() + datetime.timedelta(seconds=int(when[1:]))).isoformat(timespec="seconds")
log, pid = os.path.join(HERE, f"{tag}.log"), os.path.join(HERE, f"{tag}.pid")
flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
args = [PYW, os.path.join(HERE, "awake_until.py"), when, log, pid]
try:
    p = subprocess.Popen(args, creationflags=flags | 0x01000000, close_fds=True)  # + CREATE_BREAKAWAY_FROM_JOB
    how = "detached+breakaway"
except OSError:
    p = subprocess.Popen(args, creationflags=flags, close_fds=True)
    how = "detached"
print(f"launched pid={p.pid} ({how}) deadline={when} log={log}")
