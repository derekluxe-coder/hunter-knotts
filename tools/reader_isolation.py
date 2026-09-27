#!/usr/bin/env python3
"""reader_isolation.py — spawn a BLIND reader with no repo context.

Two contamination vectors, one harness (report sections 3.5/3.6):
  * context leak — Claude Code injects the last five commit subjects into
    every non-Explore subagent; commit subjects once named a target person
    and a whole route's reads were quarantined. Fix: run the reader from a
    TEMP directory (no git metadata to inherit) with --bare (no hooks, no
    CLAUDE.md, no MCP discovery).
  * fake independence — under Z.ai routing every alias maps to GLM, so the
    two reader families would be one model. Fix: refuse to spawn unless the
    routing config is Anthropic-direct (checked at spawn time, both env var
    and ~/.claude/settings.json).

    python tools/reader_isolation.py "question for the blind reader" \\
        --image C:\\...\\crop.jpg [--model opus]

The image is COPIED into the temp dir under a neutral name (run-folder names
and media filenames are injected context too — engineering debt 23).
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
SETTINGS = Path.home() / ".claude" / "settings.json"


def routing_is_zai() -> bool:
    if "z.ai" in os.environ.get("ANTHROPIC_BASE_URL", ""):
        return True
    try:
        env = json.loads(SETTINGS.read_text(encoding="utf-8")).get("env", {})
        return "z.ai" in str(env.get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        return False


def neutral_name(src: Path) -> str:
    ext = src.suffix or ".jpg"
    return "item" + ext.lower()


# The ONE lone file the reading engine ever hands a reader: its target, t1.jpg
# (reading_engine.build_blind_folder). Controls (c1.jpg ...) always travel WITH
# t1.jpg, which makes the run multi-image, so no single-image run is ever a
# control. The name is neutral - it carries no person, place or answer - and
# the engine's prompt.txt names it ("Then read t1.jpg"). Deliberately exact:
# two adversarial rounds showed wider patterns (^[ct]\d+, then c1..c99/t1..t9)
# let number-shaped names like t1942.jpg or c42.jpg keep their names, and a
# digit run can carry a year, an age or a certificate number.
ENGINE_NAME = re.compile(r"^t1\.jpg$", re.I)


def staged_name(src: Path, n_images: int) -> str:
    """The filename an image gets inside the blind temp dir.

    27 Sep 2026: a SINGLE-image run renamed the engine's t1.jpg to item.jpg
    while the engine's prompt told the reader to "read t1.jpg", so every
    uncontrolled (target-only) engine run handed the reader a prompt naming a
    file that was not there. Measured over the 86 uncontrolled runs before
    27 Sep: 77 replies name item.jpg (the file they were actually given) and
    18 say in words that no t1.jpg was there; the readers coped by reading the
    only image, which is why it went unfixed. The rename exists because DESCRIPTIVE filenames
    leak context (debt 23: a media filename carries the person's name), so on
    a single-image run it stays for every name except the engine's t1.jpg,
    which is neutral already and which the prompt depends on.
    NOT ADDRESSED, and pre-existing: a MULTI-image run keeps every name as
    given, descriptive or not. Every current caller passes only engine crops
    (c1.jpg ... t1.jpg) on that path; a caller that passes descriptive
    multi-image sets would leak them.
    """
    if n_images > 1 or ENGINE_NAME.match(src.name):
        return src.name
    return neutral_name(src)


_PROMPT_FILE_REF = re.compile(r"\b([ct]\d+\.(?:jpe?g|png|tiff?|webp|gif|bmp))\b", re.I)
# The engine names its CONTROLS without an extension (reading_engine.make_prompt:
# "First read the CONTROL images (c1, c2)" and "FINAL CONTROLS: c1=<word> ...");
# only the target carries one ("read t1.jpg").
_PROMPT_CONTROL_LIST = re.compile(r"CONTROL images?\s*\(([^)]*)\)", re.I)
_FINAL_LINE = re.compile(r"FINAL CONTROLS[^\n]*", re.I)   # the line itself, wherever it sits
_TARGET_SLOT = re.compile(r"\bTARGET\s*:", re.I)
_SERIAL = re.compile(r"\b(c\d+)\b", re.I)


def unstaged_prompt_refs(prompt: str, staged: list) -> list:
    """Images the prompt tells the reader to open that are NOT staged.

    The guard the 27 Sep defect lacked: nothing compared the files a prompt
    names against the files actually handed over, so a mismatch ran 86 times
    without a single refusal. Checked, against what is staged:
      * every engine-style FILENAME in the prompt (t1.jpg, c1.png ...), by name;
      * every CONTROL the engine's own prompt lists - bare serials in its
        "CONTROL images (c1, c2)" list and its "FINAL CONTROLS: c1=" line - by
        stem. The first version matched filenames only, and an adversarial
        review showed it therefore passed all 548 real controlled prompts with
        only t1.jpg staged: exactly the target-only dispatch that voided eight
        controlled runs on 18 Sep (scratch/_s22/dispatch_multi.py).
    """
    have = {s.lower() for s in staged}
    stems = {s.rsplit(".", 1)[0] for s in have}
    text = prompt or ""
    missing = {m.group(1) for m in _PROMPT_FILE_REF.finditer(text)
               if m.group(1).lower() not in have}
    serials = set()
    for block in (m.group(1) for m in _PROMPT_CONTROL_LIST.finditer(text)):
        serials |= {s.group(1) for s in _SERIAL.finditer(block)}
    # Second, independent source: the answer slots on the FINAL CONTROLS line.
    # Three review rounds shaped this: anchoring the line at column 0 and
    # cutting at the first "|" missed indented/quoted/bold lines and every
    # control after a stray "|"; scanning the WHOLE prompt for "cN=" then
    # dropped slots written "c1: <w>" or "c1 <w>" and falsely refused a
    # question that happened to say "c3 = age". So: every serial on the line
    # itself, wherever it sits, up to its TARGET slot.
    for m in _FINAL_LINE.finditer(text):
        slots = _TARGET_SLOT.split(m.group(0), maxsplit=1)[0]
        serials |= {s.group(1) for s in _SERIAL.finditer(slots)}
    missing |= {s for s in serials if s.lower() not in stems}
    return sorted(missing)


def claude_exe() -> str | None:
    """Resolve the CLI to a real file BEFORE spawning it.

    15 Sep 2026: every dispatch through this script died on Windows with
    "[WinError 2] The system cannot find the file specified". The reader was
    never asked and no reply was ever possible, yet the failure looked
    nothing like a reader problem. CAUSE: the npm shim on this machine is
    claude.CMD (plus an extensionless shell script), and CreateProcess --
    unlike a shell -- does NOT apply PATHEXT, so argv[0]="claude" resolves to
    nothing. shutil.which DOES apply PATHEXT and finds claude.CMD.
    Diagnosed while dispatching the step-1 second reader; without this the
    credit-blocked Fable lane and a broken spawn path are indistinguishable.
    """
    return shutil.which("claude")


# Reply bodies that prove the reader never read anything. A transcript
# carrying one of these is a dispatch failure wearing a reading's clothes --
# collect would score it as a control failure and scar the reader in
# reliability.json for a reason that has nothing to do with its eyes
# (the 13 Sep incident recorded as 22.13(8)).
FAILURE_SIGNATURES = (
    "out of usage credits",
    "rate_limit",
    "may not exist or you may not have access",
    "not logged in",
    "invalid api key",
    "authentication_error",
    "credit balance is too low",
)


FAMILIES = ("fable", "opus", "sonnet", "haiku")


def family_of(alias: str):
    """The family word inside a --model alias or a full model id."""
    low = (alias or "").casefold()
    for f in FAMILIES:
        if f in low:
            return f
    return None


def answering_models(payload: dict):
    """Every model id that actually produced tokens, per the CLI itself."""
    ids = set()
    mu = payload.get("modelUsage")
    if isinstance(mu, dict):
        for key, val in mu.items():
            ids.add(str(key))
            if isinstance(val, dict) and val.get("canonicalModel"):
                ids.add(str(val["canonicalModel"]))
    return sorted(ids)


def substitution_check(requested: str | None, payload: dict):
    """Refuse a reply that a DIFFERENT MODEL FAMILY produced.

    15 Sep 2026: this is the never-list #1 hole, found by measurement. A
    dispatch of --model fable returned exit 0 and a fluent reply; minutes
    later the byte-same flag set returned "You're out of usage credits" from
    every path tried. Whether that first reply was a last sliver of credit or
    a silent fallback to another family CANNOT be established after the fact,
    because nothing in the old capture recorded WHICH MODEL ANSWERED -- the
    script asked for a family and then trusted that it got one. An undisclosed
    family swap written into transcript.txt is fake independence with a
    signature on it: two reader families would be one model, which is exactly
    what the blind-pair design exists to prevent.

    The CLI reports the truth in modelUsage, so the truth is now checked and
    recorded rather than assumed.
    """
    if not requested:
        return None, []
    got = answering_models(payload)
    if not got:
        # 16 Sep 2026: this message used to assert ONE cause — "a hook DENIAL
        # ... stdout comes back as prose" — as if it had been measured for this
        # run. It had not. On a credit-blocked dispatch the envelope is perfectly
        # good JSON carrying api_error_status 429 and "You're out of usage
        # credits", and modelUsage is empty for the obvious reason that the API
        # never ran a model at all. The refusal was right; its stated cause sent
        # the reader of the message looking at hooks. That is the same failure
        # shape as night_owner naming the wrong file (22.13(4), 22.20(1)) and it
        # costs a session its first twenty minutes every time. So the cause is
        # now READ OFF THE ENVELOPE instead of assumed.
        why = ("the CLI reported NO answering model (modelUsage empty), so "
               "which family signed this reply cannot be established")
        status = payload.get("api_error_status")
        if payload.get("is_error") or status:
            why += (f". The envelope says the API REFUSED the call"
                    + (f" (HTTP {status})" if status else "")
                    + ": no model ran, so there is nothing to attribute — this "
                      "is a dispatch/billing failure, not a hook denial")
        elif not payload:
            why += (". The envelope was not JSON at all, which is what a hook "
                    "DENIAL during the run produces — i.e. the reader called a "
                    "tool other than Read")
        return why + ". Fail closed: an unattributable reply is never a reading", got
    want = family_of(requested)
    for gid in got:
        if want and family_of(gid) == want:
            return None, got
        if not want and requested.casefold() in gid.casefold():
            return None, got
    return (f"SILENT FAMILY SUBSTITUTION: asked for {requested!r} "
            f"(family {want or requested!r}) but {got} answered"), got


def reply_is_unusable(reply: str, returncode: int, require: str | None):
    """Return a refusal reason, or None if the reply may be saved.

    22.13(8) left this OWED: reader_isolation must refuse to write
    transcript.txt on a non-zero reader exit or on a reply that never read an
    image. Until it did, the standing mitigation was "EYE EVERY TRANSCRIPT
    BEFORE collect" -- a human step that only works while a human is looking.
    """
    if returncode != 0:
        return f"reader exited {returncode}"
    if not reply.strip():
        return "reader returned an empty reply"
    low = reply.lower()
    for sig in FAILURE_SIGNATURES:
        if sig in low:
            return f"reply is an error body, not a reading ({sig!r})"
    if require and not re.search(require, reply):
        return (f"reply does not match the protocol the caller requires "
                f"(--require-regex {require!r}) — it did not answer the ask")
    return None


def selftest() -> int:
    """Trigger both defects deliberately; a fix that is not proven recurs."""
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  {name}"
              + ("" if good else f"\n          got {got!r}\n         want {want!r}"))

    print("reader_isolation selftest")
    # 1. the spawn path: argv[0]='claude' is what WinError 2'd; resolve first.
    exe = claude_exe()
    check("claude resolves to a real file",
          bool(exe) and os.path.isfile(exe), True)
    print(f"        resolved: {exe}")
    if sys.platform == "win32" and exe:
        check("resolved name carries an executable extension (PATHEXT applied)",
              os.path.splitext(exe)[1].lower() in (".cmd", ".bat", ".exe"), True)
        # The original bug, reproduced: the bare name cannot be spawned.
        try:
            subprocess.run(["claude", "--version"], capture_output=True,
                           timeout=60)
            bare = "spawned"
        except FileNotFoundError:
            bare = "FileNotFoundError"
        print(f"        bare argv[0]='claude' -> {bare} "
              f"(the defect; harmless now that we resolve first)")
    # 2. the OWED guard from 22.13(8): these replies must never be saved.
    check("non-zero exit refused",
          bool(reply_is_unusable("a plausible looking reading", 1, None)), True)
    check("empty reply refused",
          bool(reply_is_unusable("   \n", 0, None)), True)
    check("out-of-credits body refused",
          bool(reply_is_unusable(
              "You're out of usage credits. Run /usage-credits", 0, None)), True)
    check("missing-model body refused",
          bool(reply_is_unusable(
              "model may not exist or you may not have access", 0, None)), True)
    check("protocol mismatch refused",
          bool(reply_is_unusable("Domini ... some prose", 0,
                                 r"FINAL CONTROLS:")), True)
    check("a real reading is ACCEPTED",
          reply_is_unusable(
              "c1 reads Domini\nFINAL CONTROLS: c1=Domini c2=Ibidem | "
              "TARGET: ... | CONFIDENCE: medium", 0, r"FINAL CONTROLS:"), None)
    # 3. never-list #1: a reply from the wrong family must never be saved.
    fable_ok = {"modelUsage": {"claude-fable-5-1": {"canonicalModel": "claude-fable-5-1"}}}
    opus_ans = {"modelUsage": {"claude-opus-5[1m]": {"canonicalModel": "claude-opus-5"}}}
    check("fable asked, fable answered -> ACCEPTED",
          substitution_check("fable", fable_ok)[0], None)
    check("fable asked, OPUS answered -> REFUSED (silent swap)",
          bool(substitution_check("fable", opus_ans)[0]), True)
    check("full id asked, same family answered -> ACCEPTED",
          substitution_check("claude-fable-5-1", fable_ok)[0], None)
    check("no answering model reported -> REFUSED",
          bool(substitution_check("fable", {"modelUsage": {}})[0]), True)
    check("no model requested -> nothing to check",
          substitution_check(None, opus_ans)[0], None)
    check("family_of reads the alias", family_of("fable"), "fable")
    check("family_of reads a full id", family_of("claude-opus-5[1m]"), "opus")
    # 3b. 27 Sep: a lone engine crop keeps the name its prompt uses; a
    # descriptive filename is still neutralised (it would leak context).
    check("single engine target keeps t1.jpg",
          staged_name(Path("r0610/t1.jpg"), 1), "t1.jpg")
    check("a LONE control-shaped name is renamed (the engine never sends one alone)",
          staged_name(Path("c1.jpg"), 1), "item.jpg")
    check("two-digit look-alike renamed (t7.jpg / c42.jpg can carry a day or an age)",
          [staged_name(Path("t7.jpg"), 1), staged_name(Path("c42.jpg"), 1)],
          ["item.jpg", "item.jpg"])
    check("single DESCRIPTIVE image still renamed (debt 23)",
          staged_name(Path("163_1942_Some_Person_draft_card.jpg"), 1), "item.jpg")
    check("look-alike name is not an engine serial",
          staged_name(Path("t1_Some_Person.jpg"), 1), "item.jpg")
    check("multi-image names unchanged",
          staged_name(Path("t1.jpg"), 3), "t1.jpg")
    engine_prompt = ("First read the CONTROL images (): ...\n"
                     "Then read t1.jpg — transcribe ...")
    check("the 27 Sep defect is REFUSED: prompt names t1.jpg, only item.jpg staged",
          unstaged_prompt_refs(engine_prompt, ["item.jpg"]), ["t1.jpg"])
    check("fixed staging passes the guard",
          unstaged_prompt_refs(engine_prompt, [staged_name(Path("t1.jpg"), 1)]), [])
    check("a free-text question naming no file passes",
          unstaged_prompt_refs("transcribe the surname", ["item.jpg"]), [])
    check("year-shaped name is NOT an engine serial (t1942.jpg renamed)",
          staged_name(Path("t1942.jpg"), 1), "item.jpg")
    check("number-shaped control look-alike renamed (c18629.jpg)",
          staged_name(Path("c18629.jpg"), 1), "item.jpg")
    check("non-jpg extension named in a prompt is checked too",
          unstaged_prompt_refs("Then read t1.tif", ["item.tif"]), ["t1.tif"])
    # the REAL prompt format, built by the engine itself - an invented format
    # ("read c1.jpg, c2.jpg") is what let the first version of this guard pass
    # all 548 real controlled prompts with only the target staged
    try:
        from reading_engine import make_prompt
        ents = {"c1": {"role": "control"}, "c2": {"role": "control"},
                "t1": {"role": "target"}}
        real = make_prompt(ents, "transcribe the surname", "a test hand")
        check("REAL controlled prompt, only t1.jpg staged -> REFUSED (c1, c2)",
              unstaged_prompt_refs(real, ["t1.jpg"]), ["c1", "c2"])
        check("REAL controlled prompt, one control missing -> REFUSED (c2)",
              unstaged_prompt_refs(real, ["c1.jpg", "t1.jpg"]), ["c2"])
        check("REAL controlled prompt, every crop staged -> passes",
              unstaged_prompt_refs(real, ["c1.jpg", "c2.jpg", "t1.jpg"]), [])
        check("wrapped/edited FINAL line (indented, bold) still names its controls",
              [unstaged_prompt_refs("read t1.jpg\n  FINAL CONTROLS: c1=<w> c2=<w> | TARGET: x", ["t1.jpg"]),
               unstaged_prompt_refs("read t1.jpg\n**FINAL CONTROLS:** c1=<w> | TARGET: x", ["t1.jpg"])],
              [["c1", "c2"], ["c1"]])
        check("a '|' between controls no longer hides the ones after it",
              unstaged_prompt_refs("FINAL CONTROLS: c1=<w> | c2=<w> | TARGET: x",
                                   ["c1.jpg", "t1.jpg"]), ["c2"])
        check("FINAL slots written WITHOUT '=' (c1: <w> / c1 <w>) still name their controls",
              [unstaged_prompt_refs("read t1.jpg\nFINAL CONTROLS: c1: <w>, c2: <w> | TARGET: x", ["t1.jpg"]),
               unstaged_prompt_refs("read t1.jpg\nFINAL CONTROLS: c1 <w> c2 <w> | TARGET: x", ["t1.jpg"])],
              [["c1", "c2"], ["c1", "c2"]])
        check("'c3 = age' inside the QUESTION is not a control (no false refusal)",
              unstaged_prompt_refs(make_prompt({"t1": {"role": "target"}},
                                               "read the age column (c3 = age in years)", "a hand"),
                                   ["t1.jpg"]), [])
        check("singular 'CONTROL image (c1)' list is read too",
              unstaged_prompt_refs("First read the CONTROL image (c1). Then read t1.jpg",
                                   ["t1.jpg"]), ["c1"])
        unc = make_prompt({"t1": {"role": "target"}}, "transcribe", "a test hand")
        check("REAL uncontrolled prompt, t1.jpg staged -> passes",
              unstaged_prompt_refs(unc, ["t1.jpg"]), [])
    except ImportError as e:
        check(f"reading_engine.make_prompt importable ({e})", False, True)
    # 4. the leak guard must still bite (rule 26a)
    check("answer-bearing question still refused",
          bool(re.findall(r"\b(expected|should read|probably reads|we think|"
                          r"the name is)\b", "the name is Kaspar", re.I)), True)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def delivery_test() -> int:
    """Prove a multi-line prompt ARRIVES WHOLE. Costs one tiny dispatch.

    The failure this pins was invisible for days: the reader answered, so the
    channel looked fine, and nobody asked whether the thing it answered was
    the thing that was sent. It was not — argv delivery through claude.CMD cut
    every prompt at its first newline. The reader is therefore asked to echo
    its own instructions back, and the echo is checked for a marker that sits
    on the LAST line.
    """
    exe = claude_exe()
    if not exe:
        print("REFUSE: no 'claude' on PATH")
        return 1
    probe = ("LINE1 alpha\n"
             "LINE2 beta\n"
             "LINE3 gamma\n"
             "LASTLINE omega-marker\n"
             "Repeat back the FULL text of this message verbatim, nothing else.")
    with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
        ok = True
        for label, use_stdin in (("argv (the defect)", False), ("stdin (the fix)", True)):
            cmd = [exe, "-p", "--output-format", "json", "--disallowedTools",
                   "Bash", "Glob", "Grep", "Read", "Write", "Edit"]
            if not use_stdin:
                cmd.insert(2, probe)
            p = subprocess.run(cmd, cwd=d, input=probe if use_stdin else None,
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=300)
            try:
                res = json.loads(p.stdout).get("result") or ""
            except ValueError:
                res = p.stdout
            whole = "omega-marker" in res
            print(f"  {label:20} last line arrived: {whole}")
            if use_stdin and not whole:
                ok = False
        print("DELIVERY TEST", "PASS — stdin carries the whole prompt"
              if ok else "FAIL — the reader is NOT receiving what is sent")
        return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?", default=None)
    # 13 Sep 2026: --image repeats. The certification conveyor's runs are
    # THREE images (two control words, then the target) and the engine's own
    # prompt.txt names them c1/c2/t1 and dictates the FINAL CONTROLS line the
    # answer parser reads back. A single-image reader could not carry that
    # protocol, so certify reads were being dispatched outside this harness --
    # i.e. outside the temp-dir isolation and the Z.ai refusal that are the
    # whole point of it. Engine folder names (c1/c2/t1) are already neutral,
    # so they are copied across unchanged and prompt.txt stays valid verbatim.
    # --image is required for a real dispatch, enforced below rather than by
    # argparse so --selftest can prove the guards without staging a crop.
    ap.add_argument("--image", action="append")
    ap.add_argument("--prompt-file", default=None,
                    help="use this file's text VERBATIM as the prompt (the "
                         "reading engine's prompt.txt); mutually exclusive "
                         "with a positional question")
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=None, help="save reply to this path")
    ap.add_argument("--require-regex", default=None,
                    help="refuse to save a reply that does not match this "
                         "pattern (the caller's protocol check — the engine "
                         "passes its FINAL CONTROLS line)")
    ap.add_argument("--selftest", action="store_true",
                    help="prove the spawn-path and refusal guards, spend nothing")
    ap.add_argument("--delivery-test", action="store_true",
                    help="prove a multi-line prompt reaches the reader whole "
                         "(one tiny dispatch; pins the argv-truncation defect)")
    ap.add_argument("--dry-run", action="store_true",
                    help="stage the temp dir and print the EXACT prompt and "
                         "argv, spawn nothing (what the reader really gets is "
                         "not always what the caller thinks it built)")
    a = ap.parse_args()

    if a.selftest:
        return selftest()

    if a.delivery_test:
        return delivery_test()

    if not a.image:
        print("REFUSE: --image is required")
        return 1

    if not a.question and not a.prompt_file:
        print("REFUSE: need a question or --prompt-file")
        return 1

    if routing_is_zai():
        print("REFUSE: model routing is Z.ai — every reader would be GLM and "
              "two-family independence would be fake. Reader work waits for "
              "Anthropic routing (run tools/preflight_routing.py).")
        return 1

    imgs = [Path(p) for p in a.image]
    for img in imgs:
        if not img.exists():
            print(f"REFUSE: no image at {img}")
            return 1

    if a.prompt_file:
        pf = Path(a.prompt_file)
        if not pf.exists():
            print(f"REFUSE: no prompt file at {pf}")
            return 1
        question = pf.read_text(encoding="utf-8")
    else:
        question = a.question

    # a question may not carry the answer (rule 26a, word-boundary aware —
    # engineering debt 24 was the naive substring version)
    leak = re.findall(r"\b(expected|should read|probably reads|we think|"
                      r"the name is)\b", question, re.I)
    if leak:
        print(f"REFUSE: the question pre-states an answer ({leak[0]!r}). "
              "Blind means blind.")
        return 1

    with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
        # An engine run folder ships its key OUTSIDE the folder, but copy
        # defensively: only the images named on the command line cross over.
        names = []
        for img in imgs:
            dest = Path(d) / staged_name(img, len(imgs))
            shutil.copy2(img, dest)
            names.append(dest.name)
        # A prompt that names a file the reader was not given is refused before
        # anything is spawned (27 Sep: "read t1.jpg" with only item.jpg staged).
        missing = unstaged_prompt_refs(question, names)
        if missing:
            print(f"REFUSE: the prompt tells the reader to open {missing} but the "
                  f"blind folder holds only {names}. The reader would be handed "
                  "instructions that do not match its files.")
            return 1
        # 15 Sep 2026: A READER REFUSED THE WHOLE JOB WITHOUT EVER CALLING
        # Read, and it was RIGHT to be suspicious. It tried Bash and Glob
        # first, both of which the global launch guard denies from this temp
        # dir (by design — the pinhole is Read ONLY), and the denial text says
        # "the project harness is NOT armed, and no work may happen from
        # here". A careful reader reads that as "I am in the wrong place" and
        # stops. So it reported no images and no paths and transcribed
        # nothing. Measured: the same guard ALLOWS Read in this exact folder.
        # The isolation was never broken; the briefing was. Absolute paths
        # (the temp name is random, the crop names are neutral, so neither
        # leaks context) and an explicit tool budget remove the ambiguity.
        # Nothing here states or hints at an answer — rule 26a still holds.
        abs_names = [str(Path(d) / n) for n in names]
        sandbox = (
            "HOW TO OPEN THE FILES. Use the Read tool on each of these exact "
            "paths:\n" + "\n".join(f"  {p}" for p in abs_names) + "\n"
            "They are already on disk beside you; nothing needs to be "
            "attached, downloaded or located first.\n"
            "Read is the ONLY tool available to you, and Read is enough. Do "
            "NOT call Bash, Glob, Grep, LS, Write or anything else — not even "
            "to look around first. Those calls are denied by a guard whose "
            "message claims you launched from the wrong folder and tells you "
            "to relaunch. If you see it, you triggered it by calling a tool "
            "you were told not to call; it is expected, it is not about you, "
            "and it does NOT apply to Read, which works here. Do not diagnose "
            "it, do not ask for a relaunch, and do not decline the task over "
            "it — go straight to Read on the paths above.\n"
            "You have no other context about this document; that is "
            "intentional. If after actually reading the pixels a word will "
            "not resolve, say so for that word — an honest 'unresolvable' is "
            "a valid answer, but a refusal to look is not.")
        # ORDER MATTERS, measured 15 Sep: with the briefing appended AFTER the
        # engine prompt the reader still refused, reporting "no file paths were
        # given" while the paths sat in its own prompt (proved with --dry-run).
        # It reaches for a tool early, meets the guard denial, and stops before
        # the tail of the prompt changes its mind. The briefing therefore goes
        # FIRST -- and the engine's text stays LAST so that its closing "End
        # with exactly this line" really is the last instruction, which
        # appending had also quietly broken.
        if a.prompt_file:
            # verbatim: the engine wrote this prompt and parses the reply it asks for
            prompt = f"{sandbox}\n\n{question}"
        else:
            prompt = (
                f"{sandbox}\n\n{question}\n\nTranscribe exactly what is "
                f"written. If a word is uncertain, mark it [?] — never guess.")
        # NOTE: no --bare — on claude 2.1.221 --bare skips credential loading
        # entirely ("Not logged in", measured). The temp-dir cwd alone removes
        # the repo context (no .git, no CLAUDE.md, no project hooks/settings).
        # --allowedTools Read: without it the reader cannot open the crops it
        # was spawned to read (reading_engine's own spawn path passes the same).
        if a.dry_run:
            print("=== staged temp dir ===")
            for f in sorted(os.listdir(d)):
                print(f"  {f}  ({os.path.getsize(os.path.join(d, f))} bytes)")
            print("=== EXACT PROMPT SENT ===")
            print(prompt)
            print("=== end prompt ===")
            return 0
        exe = claude_exe()
        if not exe:
            print("REFUSE: no 'claude' executable on PATH — the reader cannot "
                  "be spawned at all. This is a BROKEN SPAWN PATH, not a "
                  "reader verdict and not a credit block; do not record it as "
                  "one.")
            return 1
        # 16 Sep 2026 — THE PROMPT WAS BEING TRUNCATED AT ITS FIRST NEWLINE,
        # AND THAT IS WHY EVERY BLIND READ HAS FAILED ON THIS MACHINE.
        # Passing the prompt as an argv string goes through the claude.CMD
        # batch shim, which does not carry embedded newlines: the reader
        # received line 1 and nothing else. Measured with an echo test
        # (ask the reader to repeat its own instructions verbatim): via argv
        # it echoed only "LINE1", from a temp dir AND from the project root;
        # via stdin it echoed all six lines byte-for-byte.
        # EVERYTHING THIS EXPLAINS: readers reporting "no file paths were
        # given" were telling the TRUTH - the paths sat on lines 2-4 and never
        # arrived, and 22.18(5) wrongly blamed the guard's wording for a
        # briefing the reader never saw. Moving the briefing to the front of
        # the prompt "did not help" because only its first line was delivered.
        # It also explains the 22.18(7) json quirk: the truncated prompt left
        # the reader with nothing to do but flail at tools, and those runs came
        # back as prose with no modelUsage. Via stdin the envelope is json with
        # a modelUsage attribution every time.
        # --disallowedTools: with the paths finally delivered, Read is the only
        # tool a reader needs; removing the others means it cannot trip the
        # launch guard and be told to relaunch. Read stays allowed.
        cmd = [exe, "-p",
               "--allowedTools", "Read",
               "--disallowedTools", "Bash", "Glob", "Grep", "Write", "Edit",
               "MultiEdit", "NotebookEdit", "WebFetch", "WebSearch", "Task",
               "TodoWrite",
               "--append-system-prompt",
               "You are a blind reader. You never receive target answers. "
               "Transcribe only what is visibly written; mark uncertainty "
               "as [?]. Do not speculate about names or dates."]
        # --output-format json is not cosmetic: modelUsage is the only place
        # the CLI states which model actually answered, and without it a
        # family substitution is unprovable either way (see
        # substitution_check). The reply text is the json 'result' field and
        # is still saved verbatim.
        cmd += ["--output-format", "json"]
        if a.model:
            cmd += ["--model", a.model]
        # The prompt goes on STDIN, never argv — see the note above.
        p = subprocess.run(cmd, cwd=d, input=prompt, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=900)
        payload, reply = {}, p.stdout
        try:
            parsed = json.loads(p.stdout)
            if isinstance(parsed, dict):
                payload = parsed
                reply = parsed.get("result") or ""
        except ValueError:
            pass  # keep raw stdout; the guards below still judge it

        swap, got_models = substitution_check(a.model, payload)
        print(f"  requested model : {a.model or '(session default)'}")
        print(f"  answered by     : {', '.join(got_models) or '(none reported)'}")
        if payload.get("is_error"):
            print("  CLI reports is_error=true")

        bad = swap or reply_is_unusable(reply, p.returncode, a.require_regex)
        if bad:
            # The evidence is kept, but NEVER where a transcript belongs.
            print(f"REFUSE: not saving a reply — {bad}.")
            if a.out:
                fail = Path(str(a.out) + ".FAILED")
                # RAW stdout, not the extracted reply: diagnosing a dispatch
                # failure needs the envelope (modelUsage, is_error, exit) and
                # storing only the prose is what made the first attempt
                # ambiguous about which model answered.
                fail.write_text(
                    f"# NOT A READING — dispatch failed: {bad}\n"
                    f"# exit={p.returncode} requested={a.model or '(default)'} "
                    f"answered_by={got_models}\n"
                    f"--- extracted reply ---\n{reply}\n"
                    f"--- raw stdout ---\n{p.stdout}\n"
                    f"--- stderr ---\n{p.stderr}\n",
                    encoding="utf-8")
                print(f"failure evidence saved to {fail} (NOT {a.out})")
            else:
                print(reply)
                print(p.stderr, file=sys.stderr)
            return p.returncode or 1
        if a.out:
            Path(a.out).write_text(reply, encoding="utf-8")
            # Which family signed a reading is part of the reading's evidence,
            # so it is written down beside it, not merely printed once.
            Path(str(a.out) + ".provenance.json").write_text(
                json.dumps({"requested_model": a.model,
                            "answered_by": got_models,
                            "exit": p.returncode,
                            "images": [str(i) for i in imgs],
                            "prompt_file": a.prompt_file}, indent=1),
                encoding="utf-8")
            print(f"reply saved to {a.out}")
        else:
            print(reply)
        return p.returncode


if __name__ == "__main__":
    sys.exit(main())
