#!/usr/bin/env python3
"""Atomic, UTF-8, LF JSON writes for record/ and ledger files.

A killed session must never leave a half-written JSON file behind: every
write goes to a temp file in the SAME directory (same volume => os.replace
is atomic on Windows), fsync'd, then renamed over the target. A crash leaves
either the old file or the new file, never a truncated one.

Usage:
    from atomic_json import write_atomic, read_json
    write_atomic(path, obj)          # dict/list -> pretty JSON, UTF-8, LF
    write_atomic(path, text, raw=True)  # pre-serialized text

Self-test (no files harmed outside a tempdir):
    python tools/atomic_json.py --selftest
"""

import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"


def write_atomic(path, obj, raw: bool = False, indent: int = 2) -> None:
    """Atomically write `obj` (or pre-serialized `text` when raw=True) to path."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = obj if raw else json.dumps(obj, ensure_ascii=False, indent=indent)
    # mkstemp in the same directory guarantees the rename never crosses volumes
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=p.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            if not text.endswith("\n"):
                f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    except BaseException:
        # never leave temp litter; the target still holds the previous content
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def read_json(path, default=None):
    """Load JSON with a default on missing/corrupt (gate-friendly)."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def append_line(path, line: str) -> None:
    """Atomic append for JSONL ledgers (read-modify-replace, small files only)."""
    p = Path(path)
    existing = p.read_text(encoding="utf-8") if p.exists() else ""
    write_atomic(p, existing + ("" if existing.endswith("\n") or not existing
                                else "\n") + line + "\n", raw=True)


def _selftest() -> int:
    import threading
    import tempfile as tf

    d = Path(tf.mkdtemp(prefix="atomic_json_"))
    target = d / "data.json"
    write_atomic(target, {"n": 0})

    stop = threading.Event()
    results = {"ok": 0, "bad": 0}

    def writer():
        n = 0
        while not stop.is_set():
            n += 1
            try:
                write_atomic(target, {"n": n, "pad": "x" * 2000})
                results["ok"] += 1
            except OSError:
                pass

    def killer():
        # simulate the process dying: yank temp files mid-flight
        for _ in range(60):
            for tmp in d.glob("data.json.*.tmp"):
                try:
                    tmp.unlink()
                except OSError:
                    pass

    threads = [threading.Thread(target=writer) for _ in range(4)]
    threads.append(threading.Thread(target=killer))
    for t in threads[:-1]:
        t.start()
    threads[-1].start()

    import time
    time.sleep(2.0)
    stop.set()
    for t in threads:
        t.join()

    # the invariant: target parses and holds SOME complete generation
    final = read_json(target)
    parses = isinstance(final, dict) and "n" in final
    no_litter = not list(d.glob("*.tmp"))
    lf_only = "\r" not in target.read_text(encoding="utf-8")
    print(f"writes={results['ok']}  target_parses={parses}  "
          f"no_temp_litter={no_litter}  lf_only={lf_only}")
    ok = parses and no_litter and lf_only and results["ok"] > 0
    print("ATOMIC SELFTEST PASS" if ok else "ATOMIC SELFTEST FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(_selftest() if "--selftest" in sys.argv else 0)
