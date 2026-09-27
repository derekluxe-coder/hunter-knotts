#!/usr/bin/env python3
"""progress_gate_v2.py — Stop hook that FAILS CLOSED (replaces progress-gate.py).

Why v1 failed: it exited 0 on missing baseline, on night-owner ACTIVE, on any
internal error, and it measured progress by scorecard deltas that occupant
corrections and thin negatives could game. Completion defined by narration
meant sessions were declared "working perfectly" while nothing durable moved
(commit claimed a passing selftest that was false five minutes later).

v2 contract:
  * a session that changed record/ may stop ONLY with
      (a) a queue-ledger movement newer than its baseline (slots close only
          through validated event/negative/identity ids — never prose), or
      (b) a filed session report (.claude/session-reports/<sid>.txt), or
      (c) the visible, auditable BREAK_GLASS file with a written reason.
  * unparsable stdin, unreadable ledger, or ANY internal error BLOCKS
    (fail closed - main() wraps decide() since 14 Sep).
  * stop_hook_active is NOT a free pass and NOT a special case (14 Sep):
    the engine sets it when ANY Stop hook blocked the previous attempt, so
    the ordinary proof (report / ledger movement / BREAK_GLASS) applies on
    the retry exactly as on the first attempt.
  * BREAK_GLASS use is logged here and the note is CONSUMED by
    pin_reinject.py at the next SessionStart/UserPromptSubmit (a new prompt
    proves the granted stop happened); consuming it at Stop let a sibling
    hook's veto burn the note before the retry (one note bought zero stops).
  * a session that never touched record/ is out of scope (allowed) - this is
    decided FIRST, against the session's start snapshot. Files already
    uncommitted at the start count only if their content moved (27 Sep).
    With NO usable snapshot the scope cannot be decided, so the stop needs a
    report or BREAK_GLASS like any other (fail closed, 27 Sep).

REVERT: repoint the Stop hook in .claude/settings.json to progress-gate.py.

Self-test:  python progress_gate_v2.py --selftest
"""

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REC = PROJECT_ROOT / "record"
# derived metadata regenerable by any lane (incl. GLM infra sessions) — the
# gate exists to force RECORD sessions to close slots, not to trap tooling
DERIVED_RECORD_FILES = {
    "verification_ledger.json", "work_ledger.json", "queue_ledger.json",
    ".last_scorecard.json", ".tool_hashes.json",
    # 20 Sep 2026 — THE GATE WAS CHARGING ONE SESSION FOR ANOTHER SESSION'S
    # WRITES. read_log.jsonl is an append-only AUDIT LOG of which image files
    # were opened at what resolution. It is not record data: appending a line
    # to it states nothing about anybody's ancestry and closes no slot.
    # session_record_changes() below asks git "did anything under record/
    # move?", and git has no notion of WHICH session moved it. With two
    # sessions live, session B's image-opens landed in session A's diff and
    # blocked a read-only session that had `git status record/` clean and had
    # opened no image at all. Same family as the pgrep-matches-its-own-carrier
    # law in CLAUDE.md: a check that cannot tell whose work it is measuring.
    # Excluding the log restores the gate's actual intent - it fires on record
    # DATA moving - and a session doing real work still trips it, because real
    # work writes events/persons/negatives/readings, none of which are here.
    "read_log.jsonl",
}
STATE_DIR = PROJECT_ROOT / ".claude" / "session-state"
REPORT_DIR = PROJECT_ROOT / ".claude" / "session-reports"
BREAK = PROJECT_ROOT / ".claude" / "BREAK_GLASS"
LEDGER = REC / "queue_ledger.json"
BREAK_GLASS_TTL = 12 * 3600  # a stale BREAK_GLASS silently disables the gate


def breakglass_fresh() -> bool:
    """BREAK_GLASS exists AND is younger than the TTL (stale ones are swept
    by pin_reinject at SessionStart; this is the in-session guard)."""
    try:
        return (time.time() - BREAK.stat().st_mtime) < BREAK_GLASS_TTL
    except OSError:
        return False


def block(reason: str) -> int:
    print(json.dumps({"decision": "block", "reason": reason}))
    sys.exit(2)


def allow(why: str) -> int:
    print(f"[progress-gate-v2] allowing: {why}", file=sys.stderr)
    return 0


def audit_breakglass(payload: dict) -> None:
    """BREAK_GLASS use is LOGGED here; the note is consumed (unlinked) by
    pin_reinject.py at the next SessionStart/UserPromptSubmit. (12 Sep: a
    3.8-hour-old note let a later session ride along - single-use closes
    that; 14 Sep: consuming at Stop let a sibling hook's veto burn the note
    before the retry, so consumption moved to the next prompt.)"""
    try:
        log = STATE_DIR / "breakglass_log.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        reason = BREAK.read_text(encoding="utf-8", errors="replace").strip()[:300]
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "session": payload.get("session_id", "?"),
                "reason": reason or "(none written)",
                "used": True,
            }) + "\n")
        print("[progress-gate-v2] BREAK_GLASS used (logged); it is consumed at "
              "the next prompt/session start", file=sys.stderr)
    except OSError:
        pass


def file_sha256(path: Path):
    """Content fingerprint of a working-tree file, None if absent/unreadable.
    MUST stay identical to session-baseline.file_sha256: the two are compared."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _unquote(p: str) -> str:
    """A path as git's (non -z) porcelain prints it -> the real path. git quotes
    names holding non-ASCII or special bytes and escapes them in octal
    ("record/\303\251.json"); read literally, such a path names no file."""
    p = p.strip()
    if len(p) >= 2 and p[0] == '"' and p[-1] == '"':
        try:
            return (p[1:-1].encode("latin-1", "backslashreplace")
                    .decode("unicode_escape").encode("latin-1").decode("utf-8"))
        except (UnicodeError, ValueError):
            return p[1:-1]
    return p


def porcelain_entries(text: str) -> dict:
    """{path: XY status code} from a stored (non -z) `git status --porcelain`."""
    out = {}
    for line in (text or "").splitlines():
        if len(line) > 3:
            code, entry = line[:2], line[3:]
            if " -> " in entry:
                # a rename: the OLD side was gone at the start (a deletion); the
                # NEW side existed. Giving both the "R" code (third review round)
                # let a session delete the renamed-to file unnoticed.
                old, new = entry.split(" -> ", 1)
                out[_unquote(old).replace("\\", "/")] = "D "
                out[_unquote(new).replace("\\", "/")] = code
            elif entry.strip():
                out[_unquote(entry).replace("\\", "/")] = code
    return out


def porcelain_names(text: str) -> set:
    return set(porcelain_entries(text))


def baseline_epoch(baseline: dict) -> float:
    return float(baseline.get("ts_epoch", 0) or
                 (time.mktime(time.strptime(str(baseline.get("ts", "")),
                                            "%Y-%m-%dT%H:%M:%S"))
                  if baseline.get("ts") else 0))


def _git(root: Path, *args) -> str:
    """git with UNQUOTED paths; a failure RAISES (main() turns that into a
    block). The old helper discarded the exit code, so a git that failed
    printed nothing and read as "no record/ changes" - fail OPEN, against this
    file's own contract that any internal error blocks (review, 27 Sep)."""
    import subprocess
    p = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=str(root),
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    if p.returncode != 0:
        raise RuntimeError("git %s failed (exit %s): %s"
                           % (" ".join(args[:2]), p.returncode, (p.stderr or "").strip()[:200]))
    return p.stdout


def record_changes(baseline: dict, root: Path = PROJECT_ROOT) -> list:
    """record/ data files THIS session changed (committed or working tree).

    27 Sep 2026 - TWO FAULTS, OPPOSITE DIRECTIONS, ONE CAUSE: the old version
    judged "was this file already dirty at session start?" by NAME alone.
      * FALSE BLAME: it unioned `git diff <baseline head> HEAD` without
        subtracting files already uncommitted at the start. Ten record/ files
        edited 25-26 Sep sat uncommitted when session c08e4bc1 began; the
        checkpoint hook committed them on that session's first Bash call, the
        diff charged all ten to it, and it was blocked at stop for work it had
        not done.
      * FALSE PASS: it subtracted the baseline porcelain from the current one,
        so a session that edited an ALREADY-dirty file further (or reverted
        it), and did not commit, escaped the gate entirely. Excluding pre-dirty
        files outright (the obvious fix for the first fault) would widen this
        second one: the same session DID edit a pre-dirty file for real.
    A pre-dirty file therefore counts only if its CONTENT moved since the
    snapshot: session-baseline.py records a sha256 for every file under
    record/ that was uncommitted at the start (-uall, so every file inside an
    untracked folder is listed by name) and that list is AUTHORITATIVE - a file
    not in it was not dirty at the start. Every fingerprinted file is
    re-examined even if it looks clean now (a revert is a change).
    Baselines written before the fingerprints existed fall back to "modified
    after the snapshot time", erring toward counting (fails closed), except a
    file that was already deleted at the start and is still deleted.
    Paths come from git with -z and core.quotepath=false (non-ASCII names were
    otherwise escaped into paths that name no file) and --no-renames (rename
    detection hid a record/ file moved OUT of record/ once it was committed).
    A git failure raises; it is never read as "no changes".
    """
    prints = baseline.get("record_dirty_sha256")
    fingerprinted = isinstance(prints, dict)
    legacy = porcelain_entries(baseline.get("porcelain", ""))
    status = _git(root, "status", "--porcelain=v1", "-z", "-uall", "--no-renames", "--", "record")
    candidates = {e[3:] for e in status.split("\0") if len(e) > 3}
    if fingerprinted:
        candidates |= set(prints)
    else:
        candidates |= {n for n in legacy if (root / n).is_file()}
    head_at_start = baseline.get("head", "")
    if head_at_start:
        diff = _git(root, "diff", "--name-only", "-z", "--no-renames", head_at_start, "HEAD")
        candidates |= {n for n in diff.split("\0") if n}
    since = baseline_epoch(baseline)
    changed = []
    for n in sorted({c.replace("\\", "/") for c in candidates}):
        if not n.startswith("record/") or Path(n).name in DERIVED_RECORD_FILES:
            continue
        if fingerprinted:
            if n not in prints or file_sha256(root / n) != prints[n]:
                changed.append(n)
            continue
        # LEGACY baseline (no fingerprints): names and times only
        if not (n in legacy or any(d.endswith("/") and n.startswith(d) for d in legacy)):
            changed.append(n)
            continue
        try:
            st = (root / n).stat()
            # ctime too: a file COPIED in with its old mtime preserved has a new
            # creation (Windows) / inode-change (POSIX) time (second review round)
            moved_after = max(st.st_mtime, st.st_ctime) > since + 1  # ts is whole seconds
        except OSError:
            # absent now: a change, unless it was already gone at the start - a
            # deletion, or the OLD side of a rename (recorded as "D" above)
            moved_after = "D" not in legacy.get(n, "")
        if moved_after or not since:
            changed.append(n)
    return changed


def session_record_changes(baseline: dict, root: Path = PROJECT_ROOT) -> bool:
    return bool(record_changes(baseline, root))


# 18 Sep 2026: a REOPENED movement is the UNDOING of a closure, so it must
# never satisfy this gate. tools/queue_ledger.py gained a `reopen` subcommand
# today; before that the only producible actions were the four closures, and an
# adversarial check correctly found this filter unreachable-and-therefore-moot.
# Adding reopen is exactly what makes it reachable: without this line a session
# could change record/, close nothing, reopen a slot, and stop clean — with the
# gate reporting the retraction as "1 ledger movement(s) this session". The
# filter lands in the same change as the subcommand that makes it necessary.
PROGRESS_ACTIONS = ("FILLED", "CLOSED", "CONCLUDED", "BLOCKED")


def movements_since(epoch: float, progress_only: bool = True):
    try:
        led = json.loads(LEDGER.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise RuntimeError(f"queue ledger unreadable: {e}")
    out = [m for m in led.get("movements", [])
           if float(m.get("ts_epoch", 0)) >= epoch]
    if progress_only:
        # An unrecognised action is NOT counted: a future action word has to be
        # added here deliberately before it can buy a clean stop. Fails safe.
        out = [m for m in out if m.get("action") in PROGRESS_ACTIONS]
    return out


def decide(payload: dict) -> int:
    sid = payload.get("session_id")
    sid = re.sub(r"[^A-Za-z0-9_-]", "_", sid)[:64] if isinstance(sid, str) else ""

    # SCOPE FIRST: a session that changed nothing under record/ is allowed,
    # whatever stop_hook_active says (the engine sets that flag when ANY
    # Stop hook blocked the previous attempt - corrections-gate, stop-gate).
    baseline = None
    if sid:
        snap = STATE_DIR / f"{sid}.json"
        try:
            baseline = json.loads(snap.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            baseline = None
        # keep a LIVE session's snapshot young: session-baseline.py sweeps
        # snapshots older than 7 days by mtime, and since it now keeps the
        # first snapshot of a session (never rewrites it), a long session
        # would otherwise lose it and be re-baselined, forgiving its own
        # earlier edits (second review round). Its own try: a snapshot that
        # cannot be touched (read-only) is still a good snapshot (third round).
        if baseline is not None:
            try:
                os.utime(snap, None)
            except OSError:
                pass
    # 27 Sep 2026: WITHOUT A USABLE SNAPSHOT THE SCOPE CANNOT BE DECIDED, SO IT
    # IS NOT DECIDED IN THE SESSION'S FAVOUR. The old code scoped a missing
    # baseline as {"porcelain": "", "head": ""}: with no start head it saw only
    # UNCOMMITTED record/ changes, so any change the checkpoint hook had already
    # committed was invisible and the session stopped clean (review, 27 Sep).
    # An empty or garbage snapshot ({}, no head, no time) did the same and also
    # let the whole ledger history count as "this session's" movements.
    # A git failure or a malformed snapshot time is ALSO "scope unknown" - it
    # is not allowed, but it must not bypass the report / BREAK_GLASS escapes
    # either: raised straight to main() it blocked with no way out (second
    # review round, 27 Sep; a regression the first version of this fix made).
    # ANY exception here means the same thing - scope unknown - (a third round
    # found OverflowError from a year-1 timestamp, AttributeError from a
    # non-text porcelain field and a git timeout still escaping to main()'s
    # no-escape block). SystemExit is not an Exception and still propagates.
    scope_error = None
    try:
        usable = (isinstance(baseline, dict) and bool(baseline.get("head"))
                  and bool(baseline_epoch(baseline)))
        if usable:
            charged = record_changes(baseline, PROJECT_ROOT)
            if not charged:
                return allow("this session changed nothing under record/ (out of scope)")
    except Exception as e:  # noqa: BLE001 - deliberately broad, see above
        usable, scope_error = False, e
    if not usable:
        baseline = None

    forced = bool(payload.get("stop_hook_active"))  # informational only
    if breakglass_fresh():
        audit_breakglass(payload)
        return allow("BREAK_GLASS present and fresh (use logged; consumed at the next prompt)")
    try:
        if BREAK.exists():
            print("[progress-gate-v2] BREAK_GLASS is stale (>12h) and is being "
                  "ignored; write a fresh one with a reason", file=sys.stderr)
    except OSError:
        pass

    if sid and (REPORT_DIR / f"{sid}.txt").exists():
        return allow("session report filed")

    if baseline is None:
        if not sid:
            block("progress_gate_v2: the stop payload carries no session id, so neither a "
                  "snapshot nor a session report can be matched to this session — refusing "
                  "to stop (fail closed). Only .claude/BREAK_GLASS with a reason releases it.")
        why = (f"deciding this session's scope failed ({scope_error})" if scope_error else
               f"no usable session-start snapshot (.claude/session-state/{sid}.json is missing, "
               "empty or unreadable)")
        block(f"progress_gate_v2: {why}, so which record/ changes are this session's cannot be "
              "decided — refusing to stop (fail closed). File a session report "
              f"(python tools/night_report.py > .claude/session-reports/{sid}.txt) "
              "or write .claude/BREAK_GLASS with a reason.")

    base_epoch = baseline_epoch(baseline)
    try:
        moved = movements_since(base_epoch)
    except RuntimeError as e:
        block(f"progress_gate_v2: {e} — refusing to stop (fail closed). "
              "Run tools/queue_ledger.py seed once, or BREAK_GLASS with a reason.")
    if moved:
        return allow(f"{len(moved)} ledger movement(s) this session: "
                     + "; ".join(f"slot {m['slot']} {m['action']} via {m['via']}"
                                 for m in moved[-3:]))

    block(
        ("Progress gate v2.1 (already forced to continue once): " if forced else
         "Progress gate v2: ") +
        "this session changed record/ ("
        + ", ".join(charged[:6]) + (f" and {len(charged) - 6} more" if len(charged) > 6 else "")
        + ") but closed no slot in "
        "the queue ledger and filed no report. Completion is a durable "
        "artifact, not a narration. Close a slot with a registered id:\n"
        "  python tools/queue_ledger.py close --slot N --via E03xx  (filled)\n"
        "  python tools/queue_ledger.py close --slot N --via N04x   (closed)\n"
        "  python tools/queue_ledger.py block --slot N --via ID0xx  (blocked)\n"
        "or file python tools/night_report.py > .claude/session-reports/"
        f"{sid}.txt, or (legitimate stop) write a reason into "
        ".claude/BREAK_GLASS — its use is logged and shown on the dashboard.")
    return 2  # unreachable: block() exits


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    try:
        try:
            raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
            payload = json.loads(raw) if raw.strip() else {}
            if not isinstance(payload, dict):
                raise ValueError("non-object payload")
        except ValueError:
            block("progress_gate_v2: unparsable stdin — refusing to stop (fail closed)")
        return decide(payload)
    except SystemExit:
        raise
    except Exception as e:  # ANY internal error: fail closed, as the contract says
        block(f"progress_gate_v2 internal error {e!r} — refusing to stop (fail closed)")
        return 2


def _scope_cases() -> list:
    """record_changes() against real git repos, with the snapshot taken by the
    REAL session-baseline.py (so its fingerprint and ours must agree)."""
    import importlib.util
    import subprocess
    import tempfile
    spec = importlib.util.spec_from_file_location(
        "session_baseline", Path(__file__).with_name("session-baseline.py"))
    sb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sb)

    def git(root, *a):
        return subprocess.run(["git", *a], cwd=str(root), capture_output=True,
                              text=True, encoding="utf-8", check=True).stdout

    def put(root, name, text, mtime=None):
        p = root / "record" / name
        p.write_text(text, encoding="utf-8")
        if mtime is not None:
            os.utime(p, (mtime, mtime))

    def repo():
        root = Path(tempfile.mkdtemp(prefix="pgv2_repo_"))
        git(root, "init", "-q")
        git(root, "config", "user.email", "selftest@local")
        git(root, "config", "user.name", "selftest")
        git(root, "config", "core.autocrlf", "false")
        (root / "record").mkdir()
        old = time.time() - 600
        for f in ("events.json", "readings.json", "persons.json", "read_log.jsonl"):
            put(root, f, "v1\n", old)
        git(root, "add", "--", "record")
        git(root, "commit", "-qm", "init")
        return root

    def snap(root, legacy=False):
        b = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
             "head": git(root, "rev-parse", "HEAD").strip(),
             "porcelain": git(root, "status", "--porcelain")}
        if not legacy:
            b["ts_epoch"] = time.time()
            b["record_dirty_sha256"] = sb.record_dirty_fingerprints(root)
        return b

    def checkpoint(root, *names):
        git(root, "add", "--", *["record/" + n for n in names])
        git(root, "commit", "-qm", "checkpoint")

    out = []
    later = time.time() + 30   # an edit made after the snapshot

    def case(name, legacy, before, after, want):
        root = repo()
        before(root)
        b = snap(root, legacy)
        after(root)
        got = record_changes(b, root)
        out.append((f"{name}: charged {got}", got == want))

    def pre_dirty(root):  # an EARLIER session's uncommitted edits
        put(root, "readings.json", "v2\n", time.time() - 300)
        put(root, "events.json", "v2\n", time.time() - 300)

    case("27 Sep false blame: pre-dirty files committed by checkpoint, unchanged",
         False, pre_dirty, lambda r: checkpoint(r, "readings.json", "events.json"), [])
    case("pre-dirty file edited AGAIN, not committed (old FALSE PASS)",
         False, pre_dirty, lambda r: put(r, "readings.json", "v3\n", later),
         ["record/readings.json"])
    case("pre-dirty file checkpointed, then edited and checkpointed again",
         False, pre_dirty,
         lambda r: (checkpoint(r, "readings.json", "events.json"),
                    put(r, "readings.json", "v3\n", later),
                    checkpoint(r, "readings.json")),
         ["record/readings.json"])
    case("pre-dirty file reverted to its committed text still counts",
         False, pre_dirty, lambda r: put(r, "events.json", "v1\n", later),
         ["record/events.json"])
    case("clean file edited, uncommitted", False, lambda r: None,
         lambda r: put(r, "persons.json", "v2\n", later), ["record/persons.json"])
    case("clean file edited and committed", False, lambda r: None,
         lambda r: (put(r, "persons.json", "v2\n", later), checkpoint(r, "persons.json")),
         ["record/persons.json"])
    case("new record file created by the session", False, lambda r: None,
         lambda r: put(r, "new.json", "x\n", later), ["record/new.json"])
    case("untracked file already present at start, untouched", False,
         lambda r: put(r, "stray.json", "x\n", time.time() - 300), lambda r: None, [])
    case("derived audit log only (read_log.jsonl)", False, lambda r: None,
         lambda r: put(r, "read_log.jsonl", "v2\n", later), [])
    case("nothing touched", False, lambda r: None, lambda r: None, [])
    case("LEGACY baseline: pre-dirty checkpointed, untouched -> not charged",
         True, pre_dirty, lambda r: checkpoint(r, "readings.json", "events.json"), [])
    case("LEGACY baseline: pre-dirty file touched after the snapshot -> charged",
         True, pre_dirty,
         lambda r: (checkpoint(r, "readings.json", "events.json"),
                    put(r, "readings.json", "v3\n", later)),
         ["record/readings.json"])

    # --- round two: every fault an adversarial review reproduced, 27 Sep ---
    def untracked_dir(root):
        (root / "record" / "stage").mkdir()
        put(root, "stage/a.json", "a\n", time.time() - 300)

    case("new file, OLD mtime, inside a folder untracked at start -> charged",
         False, untracked_dir, lambda r: put(r, "stage/b.json", "b\n", time.time() - 900),
         ["record/stage/b.json"])

    def move_out(root):
        (root / "elsewhere").mkdir()
        os.replace(root / "record" / "persons.json", root / "elsewhere" / "persons.json")
        git(root, "rm", "-q", "--cached", "--", "record/persons.json")
        git(root, "add", "--", "elsewhere/persons.json")
        git(root, "commit", "-qm", "checkpoint")
    case("record/ file moved OUT of record/ and committed -> charged",
         False, lambda r: None, move_out, ["record/persons.json"])

    def uni_dirty(root):
        put(root, "café.json", "v1\n", time.time() - 300)
    case("non-ASCII name dirty at start, untouched -> not charged",
         False, uni_dirty, lambda r: None, [])
    case("non-ASCII name dirty at start, edited -> charged",
         False, uni_dirty, lambda r: put(r, "café.json", "v2\n", later),
         ["record/café.json"])
    case("non-ASCII name created and committed by the session -> charged",
         False, lambda r: None,
         lambda r: (put(r, "über.json", "x\n", later), checkpoint(r, "über.json")),
         ["record/über.json"])

    def deleted_before(root):
        (root / "record" / "persons.json").unlink()
    case("LEGACY: file deleted BEFORE the session, still deleted -> not charged",
         True, deleted_before, lambda r: None, [])
    case("LEGACY: pre-dirty file deleted DURING the session -> charged",
         True, pre_dirty, lambda r: (r / "record" / "readings.json").unlink(),
         ["record/readings.json"])

    # --- round three (27 Sep, second review round) ---
    def renamed_before(root):
        git(root, "mv", "--", "record/persons.json", "record/people.json")
    case("LEGACY: rename staged BEFORE the session, then checkpointed -> not charged",
         True, renamed_before, lambda r: checkpoint(r, "people.json"), [])
    # a legacy snapshot's time is whole seconds, so a file born in the SAME
    # second as the snapshot is invisible to it by design; the copy is made
    # 1.2 s later so the case is deterministic (it was timing-dependent)
    case("LEGACY: file copied into an untracked-at-start folder with an OLD mtime -> charged",
         True, untracked_dir,
         lambda r: (time.sleep(1.2), put(r, "stage/b.json", "b\n", time.time() - 900)),
         ["record/stage/b.json"])
    case("LEGACY: the renamed-TO file (present at start) deleted in the session -> charged",
         True, renamed_before,
         lambda r: (checkpoint(r, "people.json"), (r / "record" / "people.json").unlink()),
         ["record/people.json"])

    nogit = Path(tempfile.mkdtemp(prefix="pgv2_nogit_"))
    (nogit / "record").mkdir()
    try:
        record_changes({"head": "0" * 40, "porcelain": "", "ts_epoch": 1.0}, nogit)
        out.append(("a git failure RAISES (never reads as 'no changes')", False))
    except RuntimeError:
        out.append(("a git failure RAISES (never reads as 'no changes')", True))

    # the snapshot hook must KEEP a session's first baseline on compact/resume
    import io
    root = repo()
    sb.PROJECT_ROOT, sb.REC = root, root / "record"
    sb.STATE_DIR = Path(tempfile.mkdtemp(prefix="pgv2_state_"))
    saved_stdin = sys.stdin
    snap = sb.STATE_DIR / "selftest-sid.json"
    try:
        for source in ("startup", "compact"):
            sys.stdin = io.TextIOWrapper(io.BytesIO(json.dumps(
                {"session_id": "selftest-sid", "source": source}).encode()))
            sb.main()
            if source == "startup":
                first = snap.read_text(encoding="utf-8")
                put(root, "events.json", "edited before compaction\n", later)
                os.utime(snap, (time.time() - 8 * 86400,) * 2)   # 8 days old
        kept = snap.read_text(encoding="utf-8") == first
        refreshed = snap.stat().st_mtime > time.time() - 60
    finally:
        sys.stdin = saved_stdin
    out.append(("SessionStart on compact KEEPS the first snapshot", kept))
    out.append(("...and refreshes its mtime, so the 7-day sweep cannot take it", refreshed))
    b = json.loads(first)
    out.append(("...so an edit made before the compaction is still charged",
                record_changes(b, root) == ["record/events.json"]))
    out.append(("snapshot carries ts_epoch and a fingerprint dict",
                isinstance(b.get("ts_epoch"), float) and isinstance(b.get("record_dirty_sha256"), dict)))
    return out


def _decide_cases() -> list:
    """decide() with no usable snapshot must not let a session stop clean."""
    import stat
    import subprocess
    import tempfile
    global STATE_DIR, REPORT_DIR, BREAK, PROJECT_ROOT
    saved = (STATE_DIR, REPORT_DIR, BREAK, PROJECT_ROOT)
    tmp = Path(tempfile.mkdtemp(prefix="pgv2_decide_"))
    STATE_DIR, REPORT_DIR, BREAK = tmp / "state", tmp / "reports", tmp / "BREAK_GLASS"
    # NOT the real repository: decide() scopes against PROJECT_ROOT, and these
    # cases must not run git in the project (third review round). A plain
    # folder makes every git call fail - exactly the "git failure" case.
    PROJECT_ROOT = tmp / "not_a_repo"
    PROJECT_ROOT.mkdir()
    STATE_DIR.mkdir()
    REPORT_DIR.mkdir()
    out = []

    def outcome(sid):
        import contextlib
        import io
        try:
            with contextlib.redirect_stdout(io.StringIO()), \
                 contextlib.redirect_stderr(io.StringIO()):
                return decide({"session_id": sid})
        except SystemExit as e:
            return e.code
    try:
        out.append(("NO snapshot at all -> blocked", outcome("nobase") == 2))
        (STATE_DIR / "empty.json").write_text("{}", encoding="utf-8")
        out.append(("EMPTY snapshot {} -> blocked", outcome("empty") == 2))
        (STATE_DIR / "garbage.json").write_text("not json", encoding="utf-8")
        out.append(("unreadable snapshot -> blocked", outcome("garbage") == 2))
        (REPORT_DIR / "nobase.txt").write_text("report", encoding="utf-8")
        out.append(("no snapshot but a session report filed -> allowed", outcome("nobase") == 0))
        # round three: a git failure / malformed time is "scope unknown", and the
        # escapes still work (it used to block with NO way out)
        (STATE_DIR / "gitfail.json").write_text(json.dumps(
            {"head": "0" * 40, "ts_epoch": time.time() - 60, "porcelain": ""}), encoding="utf-8")
        out.append(("git failure while scoping -> blocked", outcome("gitfail") == 2))
        (REPORT_DIR / "gitfail.txt").write_text("report", encoding="utf-8")
        out.append(("git failure while scoping, report filed -> allowed", outcome("gitfail") == 0))
        (STATE_DIR / "badts.json").write_text(json.dumps(
            {"head": "abc123", "ts": "not a time", "porcelain": ""}), encoding="utf-8")
        out.append(("malformed snapshot time -> blocked", outcome("badts") == 2))
        (REPORT_DIR / "badts.txt").write_text("report", encoding="utf-8")
        out.append(("malformed snapshot time, report filed -> allowed", outcome("badts") == 0))
        out.append(("no session id at all -> blocked", outcome(None) == 2))
        os.utime(STATE_DIR / "empty.json", (time.time() - 8 * 86400,) * 2)
        outcome("empty")
        out.append(("the gate refreshes a live session's snapshot mtime",
                    (STATE_DIR / "empty.json").stat().st_mtime > time.time() - 60))
        # third round: exceptions other than the four first caught are ALSO
        # "scope unknown", and the report escape still works for them
        (STATE_DIR / "year1.json").write_text(json.dumps(
            {"head": "abc123", "ts": "0001-01-01T00:00:00", "porcelain": ""}), encoding="utf-8")
        (REPORT_DIR / "year1.txt").write_text("report", encoding="utf-8")
        out.append(("year-1 snapshot time (OverflowError), report filed -> allowed",
                    outcome("year1") == 0))
        (STATE_DIR / "intporc.json").write_text(json.dumps(
            {"head": "abc123", "ts_epoch": time.time(), "porcelain": 5}), encoding="utf-8")
        out.append(("non-text porcelain field (AttributeError) -> blocked", outcome("intporc") == 2))
        (REPORT_DIR / "intporc.txt").write_text("report", encoding="utf-8")
        out.append(("non-text porcelain field, report filed -> allowed", outcome("intporc") == 0))
        # a READ-ONLY but valid snapshot is still a snapshot: a clean session in
        # a real (throwaway) repo must be allowed, not blocked as "missing"
        repo = tmp / "clean_repo"
        (repo / "record").mkdir(parents=True)
        (repo / "record" / "events.json").write_text("v1\n", encoding="utf-8")
        for a in (["init", "-q"], ["config", "user.email", "s@l"], ["config", "user.name", "s"],
                  ["add", "--", "record"], ["commit", "-qm", "init"]):
            subprocess.run(["git", *a], cwd=str(repo), capture_output=True, check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo), capture_output=True,
                              text=True, check=True).stdout.strip()
        PROJECT_ROOT = repo
        ro = STATE_DIR / "readonly.json"
        ro.write_text(json.dumps({"head": head, "ts_epoch": time.time(), "porcelain": "",
                                  "record_dirty_sha256": {}}), encoding="utf-8")
        os.chmod(ro, stat.S_IREAD)
        out.append(("READ-ONLY valid snapshot, nothing changed -> allowed (not 'missing')",
                    outcome("readonly") == 0))
        os.chmod(ro, stat.S_IREAD | stat.S_IWRITE)
    finally:
        STATE_DIR, REPORT_DIR, BREAK, PROJECT_ROOT = saved
    return out


def selftest() -> int:
    import tempfile
    results = []

    # unparsable stdin fails closed -> but main() reads real stdin; test the
    # helper logic with fixtures instead
    tmp = Path(tempfile.mkdtemp(prefix="pgv2_"))

    # movement filtering by epoch
    led = {"movements": [
        {"slot": 128, "action": "FILLED", "via": "E0312", "ts_epoch": 100.0},
        {"slot": 96, "action": "CLOSED", "via": "N047", "ts_epoch": 200.0}]}
    (tmp / "queue_ledger.json").write_text(json.dumps(led), encoding="utf-8")
    global LEDGER
    saved = LEDGER
    LEDGER = tmp / "queue_ledger.json"
    results.append(("movements since 150", [m["via"] for m in movements_since(150.0)] == ["N047"]))
    results.append(("no movements since 300", movements_since(300.0) == []))

    # 18 Sep 2026: an undo must never buy a clean stop.
    led_r = {"movements": [
        {"slot": 98, "action": "FILLED", "via": "E0332", "ts_epoch": 100.0},
        {"slot": 98, "action": "REOPENED", "via": "E0332", "ts_epoch": 200.0}]}
    (tmp / "reopen.json").write_text(json.dumps(led_r), encoding="utf-8")
    LEDGER = tmp / "reopen.json"
    results.append(("a REOPENED movement is NOT progress",
                    movements_since(150.0) == []))
    results.append(("a closure in the same window still IS progress",
                    [m["action"] for m in movements_since(50.0)] == ["FILLED"]))
    results.append(("progress_only=False still sees the whole history",
                    len(movements_since(50.0, progress_only=False)) == 2))
    led_u = {"movements": [
        {"slot": 7, "action": "SOMETHING_NEW", "via": "X", "ts_epoch": 200.0}]}
    (tmp / "unknown.json").write_text(json.dumps(led_u), encoding="utf-8")
    LEDGER = tmp / "unknown.json"
    results.append(("an unrecognised action fails safe (not counted)",
                    movements_since(150.0) == []))
    (tmp / "bad.json").write_text("{not json", encoding="utf-8")
    LEDGER = tmp / "bad.json"
    try:
        movements_since(0)
        results.append(("unreadable ledger raises", False))
    except RuntimeError:
        results.append(("unreadable ledger raises", True))
    LEDGER = saved

    # record-change scoping, END TO END on throwaway git repos (27 Sep 2026).
    # This line used to read `("porcelain names parsed", True)  # covered
    # end-to-end below` - a hard-coded PASS for a test that did not exist.
    results.extend(_scope_cases())
    results.extend(_decide_cases())

    fails = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "|", name)
    print("V2 SELFTEST PASS" if not fails else f"V2 SELFTEST: {fails} FAILURES")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
