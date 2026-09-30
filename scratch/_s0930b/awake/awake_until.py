"""Temporary keep-awake: holds ES_CONTINUOUS|ES_SYSTEM_REQUIRED via SetThreadExecutionState
until a deadline, then clears it and exits. Changes NO power-plan setting. Reversible at any
moment by ending this process (Windows drops a thread's request when the thread exits).
Operator note to session 294d68b4, 30 Sep 2026 (not Derek's words): "Awake: temporary
SetThreadExecutionState helper until 12:15, no power-plan change."
usage: pythonw awake_until.py <YYYY-MM-DDTHH:MM:SS local deadline> <logfile> <pidfile>"""
import ctypes, datetime, os, sys, time
ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
k32 = ctypes.windll.kernel32
k32.SetThreadExecutionState.restype = ctypes.c_uint
k32.SetThreadExecutionState.argtypes = [ctypes.c_uint]
deadline = datetime.datetime.fromisoformat(sys.argv[1])
log_path, pid_path = sys.argv[2], sys.argv[3]


def log(msg):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} pid={os.getpid()} {msg}\n")


if datetime.datetime.now() >= deadline:
    log(f"REFUSED: deadline {deadline} already passed"); sys.exit(1)
if os.path.exists(pid_path):
    other = open(pid_path).read().strip()
    log(f"REFUSED: pidfile exists (pid {other}); end that helper or delete the pidfile first"); sys.exit(3)
open(pid_path, "w").write(str(os.getpid()))
prev = k32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
log(f"HOLD set ES_CONTINUOUS|ES_SYSTEM_REQUIRED until {deadline} "
    f"(SetThreadExecutionState returned 0x{prev:08x}; 0 = failure)")
try:
    if prev == 0:
        log("FAILED: SetThreadExecutionState returned 0"); sys.exit(2)
    last = time.time()
    while True:
        left = (deadline - datetime.datetime.now()).total_seconds()
        if left <= 0:
            break
        time.sleep(min(30, left))
        if time.time() - last >= 1800:
            log(f"heartbeat, {int(left)} s left"); last = time.time()
finally:
    r = k32.SetThreadExecutionState(ES_CONTINUOUS)
    log(f"RELEASED (clear returned 0x{r:08x}); exiting")
    try:
        os.remove(pid_path)
    except OSError:
        pass
