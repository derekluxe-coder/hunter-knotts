#!/usr/bin/env python3
"""Dispatch a blind review package to an isolated reviewer.

WHY NOT tools/reader_isolation.py: that takes a single --image and copies it
under a neutral name. A review package is a FOLDER - prompt.txt, package.json
and several media files whose real filenames the reviewer needs in order to
follow the package's own citations - so the image-renaming isolation would break
it. What is kept is everything that makes the run blind and provable:

  * the package is COPIED to a fresh temp directory, so the reviewer cannot
    reach the sibling *_key.json that holds the planted decoy's answer, nor any
    repo file, nor git metadata whose commit subjects are a contamination
    channel;
  * the spawn refuses under Z.ai routing, because a reviewer that is the same
    model as the reader is not a second opinion;
  * the prompt goes on STDIN, never argv - argv delivery through claude.CMD
    truncates a multi-line prompt at its first line and the reply looks like a
    reader failure rather than a delivery failure (15 Sep);
  * --output-format json, because modelUsage is the only place the CLI states
    which model actually answered.

BASH IS NOT ALLOWED, and that is a real limitation rather than an oversight.
The verifier prompt tells the reviewer to cut its own crops with PIL. It cannot:
the machine's launch guard exempts only the Read tool outside the project root,
and granting Bash would let the reviewer walk back into the repository and read
the answer key, which would void the planted decoy SILENTLY - the one failure a
review cannot survive. What replaces it is scratch/_s21/tile_pack.py, which
tiles every page in the package exhaustively at native resolution so the
reviewer chooses its own crops from a complete set rather than being handed
crops someone else selected. Recorded as a weakening, not papered over.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from reader_isolation import (claude_exe, routing_is_zai,  # noqa: E402
                              family_of, reply_is_unusable, substitution_check)

REVIEW_FAMILIES = ("opus", "fable")   # the two families record/policy.json assigns reviews to


def attribute(model, payload, reply, returncode):
    """(refusal or None, answered_by) - the SAME two guards the reading path
    applies before it saves a transcript (tools/reader_isolation.py).

    27 Sep 2026: this dispatcher printed modelUsage to the console and saved
    only the reply text, so which model wrote a review existed nowhere on disk.
    RV038's model had to be recovered by hand from the CLI's own session log,
    and review_ingest.py records whatever --model-id is typed. A reading's
    reply has carried a provenance file since 15 Sep; a review now does too,
    and a reply no model can be shown to have written - or one written by a
    different family than asked - is refused rather than saved.
    """
    swap, got = substitution_check(model, payload)
    # substitution_check passes if ANY answering id is of the requested family;
    # a reply the OTHER reviewer family also wrote part of is not one family's
    # opinion (second adversarial round, 27 Sep)
    other = [g for g in got if family_of(g) in REVIEW_FAMILIES
             and family_of(g) != family_of(model)]
    mixed = (f"mixed-family reply: {got} answered for {model!r} - a review must "
             "come from one family") if other else None
    return swap or mixed or reply_is_unusable(reply, returncode, None), got


def selftest():
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  {name}"
              + ("" if good else f"\n          got {got!r}\n         want {want!r}"))

    opus = {"modelUsage": {"claude-opus-5-5": {"canonicalModel": "claude-opus-5-5"}}}
    fable = {"modelUsage": {"claude-fable-5-1": {}}}
    verdict = "...\nVERDICT E0350: AGREES - matches"
    print("dispatch_review selftest")
    check("opus asked, opus answered -> saved, model recorded",
          attribute("opus", opus, verdict, 0), (None, ["claude-opus-5-5"]))
    check("fable asked, fable answered -> saved",
          attribute("fable", fable, verdict, 0), (None, ["claude-fable-5-1"]))
    check("fable asked, OPUS answered -> REFUSED (silent family swap)",
          bool(attribute("fable", opus, verdict, 0)[0]), True)
    check("no answering model reported -> REFUSED (unattributable)",
          bool(attribute("opus", {"modelUsage": {}}, verdict, 0)[0]), True)
    check("non-JSON stdout -> REFUSED",
          bool(attribute("opus", {}, verdict, 0)[0]), True)
    check("error body -> REFUSED even with a model attributed",
          bool(attribute("opus", opus, "You're out of usage credits", 0)[0]), True)
    check("non-zero exit -> REFUSED",
          bool(attribute("opus", opus, verdict, 1)[0]), True)
    both = {"modelUsage": {"claude-opus-5-5": {}, "claude-fable-5-1": {}}}
    check("MIXED opus+fable answer -> REFUSED (not one family's opinion)",
          bool(attribute("opus", both, verdict, 0)[0]), True)
    helper = {"modelUsage": {"claude-opus-5-5": {}, "claude-haiku-4-5": {}}}
    check("opus plus a non-review helper model -> saved (only the two review families conflict)",
          attribute("opus", helper, verdict, 0)[0], None)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    pack = sys.argv[1]
    model = sys.argv[2]
    out = sys.argv[3]
    # Never overwrite, and never leave behind, an earlier reply at this path: a
    # refused dispatch would otherwise leave the PREVIOUS run's reply and
    # provenance exactly where review_ingest.py looks (adversarial review,
    # 27 Sep). A new dispatch takes a new output path.
    outs = (out, out + ".provenance.json", out + ".FAILED")
    if any(Path(o).exists() for o in outs):
        raise SystemExit("REFUSED: %s (or its .provenance.json / .FAILED evidence) already "
                         "exists - choose a new output path; nothing was dispatched" % out)
    # Proved BEFORE the model runs: a missing folder, or a name Windows cannot
    # create ("opus?.txt"), used to crash at the write AFTER the reply had been
    # paid for, leaving no reply and no evidence. Each path the run may write
    # is created exclusively and removed again here.
    for o in outs:
        try:
            with open(o, "x", encoding="utf-8"):
                pass
            os.remove(o)
        except OSError as e:
            raise SystemExit("REFUSED: cannot create %s (%s) - fix the output path; "
                             "nothing was dispatched" % (o, e))
    root = Path(__file__).resolve().parents[2]
    src = root / "out" / "_tmp" / "review" / pack
    if not src.is_dir():
        raise SystemExit("no such package folder: %s" % src)
    if routing_is_zai():
        raise SystemExit("REFUSED: routing is Z.ai - a reviewer that is the "
                         "same model as the reader is not a second opinion")
    exe = claude_exe()
    if not exe:
        raise SystemExit("REFUSED: the claude CLI did not resolve to a file")

    with tempfile.TemporaryDirectory(prefix="hk_blind_") as d:
        # the package is copied into the hk_blind_ directory ITSELF, not a
        # subfolder: the machine's launch guard exempts a blind reader by the
        # BASENAME of its working directory, so a subfolder named 'review'
        # would be denied every tool call and the reply would look like a
        # reviewer failure rather than a dispatch failure.
        dest = Path(d)
        shutil.copytree(src, dest, dirs_exist_ok=True)
        # prove the key did not travel with the package
        for p in dest.rglob("*"):
            if "key" in p.name.lower():
                raise SystemExit("REFUSED: %s reached the reviewer's folder" % p.name)
        prompt = (dest / "prompt.txt").read_text(encoding="utf-8")
        prompt += ("\n\nThe package folder is your working directory: "
                   "package.json and media/ are beside you.\n")
        cmd = [exe, "-p",
               "--allowedTools", "Read",
               "--disallowedTools", "Bash", "Glob", "Grep", "Write", "Edit",
               "WebFetch", "WebSearch", "Task",
               "--output-format", "json", "--model", model]
        p = subprocess.run(cmd, cwd=dest, input=prompt, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=1800)
        reply, payload = p.stdout, {}
        try:
            parsed = json.loads(p.stdout)
            if isinstance(parsed, dict):
                payload = parsed
                reply = parsed.get("result") or ""
        except ValueError:
            pass
        refusal, got = attribute(model, payload, reply, p.returncode)
        print("  requested model :", model)
        print("  answered by     :", ", ".join(got) or "(none reported)")
        if refusal:
            # evidence kept, never where review_ingest would pick it up
            fail = Path(out + ".FAILED")
            fail.write_text(f"# NOT A REVIEW - dispatch refused: {refusal}\n"
                            f"# exit={p.returncode} requested={model} answered_by={got}\n"
                            f"--- extracted reply ---\n{reply}\n"
                            f"--- raw stdout ---\n{p.stdout}\n"
                            f"--- stderr ---\n{p.stderr}\n", encoding="utf-8")
            raise SystemExit(f"REFUSED: not saving the review reply - {refusal}. "
                             f"Evidence in {fail} (NOT {out}).")
        Path(out).write_text(reply, encoding="utf-8")
        # which model signed the review is part of its evidence: written beside
        # the reply, and read back by tools/review_ingest.py (it no longer has
        # to trust a hand-typed --model-id). reply_sha256 is taken from the
        # bytes ON DISK, so the signature covers exactly this reply: ingest
        # refuses a reply file that was edited or swapped after dispatch.
        Path(out + ".provenance.json").write_text(json.dumps(
            {"requested_model": model, "answered_by": got, "exit": p.returncode,
             "package": pack, "source": "claude CLI modelUsage",
             "reply_sha256": hashlib.sha256(Path(out).read_bytes()).hexdigest()},
            indent=1), encoding="utf-8")
        print("exit", p.returncode, "->", out, len(reply), "chars;",
              "provenance ->", out + ".provenance.json")
        print(reply[-800:])


if __name__ == "__main__":
    main()
