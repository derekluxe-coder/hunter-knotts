#!/usr/bin/env python3
"""ow_reader.py -- the OPEN-WEIGHTS reader lane (DeepInfra / Qwen3-VL).

DEREK'S ORDER, 16 Sep 2026 (scratch/prep_de/QWEN_LANE_ORDER_16SEP.md), part 3,
and it is the whole reason this file has as many refusals as it has features:

    "Qwen is a FENCED YARD. It may DRAFT anything, and may take the second-vote
     seat on EASY material (American print, censuses, certificates, clear
     hands). Hard German Kurrent certification still requires cowork-fable -
     always. Qwen is never a silent substitute and never a sole certifier."

A cheap reader is a genuine asset and a genuine hazard. The hazard is not that
it reads badly -- it is that it reads PLAUSIBLY, cheaply, and at any hour, so
it is the most tempting thing in the project to quietly put in a missing seat.
Every guard below exists to make that temptation cost an explicit, logged,
refused-by-default action rather than a convenient default.

WHAT THE EVIDENCE ACTUALLY SAYS (scratch/prep_de/qwen_tryout_16sep_scorecard.md,
re-derived from its own journal by scratch/prep_de/_verify_qwen_scorecard.py):
  control cards  n=12 : 7/12 exact, 8/12 engine-agree, char-sim 0.805
  hard German bands, contaminated graders removed, n=9 : 5/9 agree, sim 0.745
Small samples. DIRECTIONAL ONLY. The tryout is evidence, not the trust gate --
the trust gate is a calibration through certify.py on control cards (order
part 5), and until that lands and Derek edits record/policy.json, this lane
CANNOT take a certification seat. That refusal is enforced in code below
(policy_sanctions_vote), not left as a sentence, because a rule that is only
prose is not a rule (RESUME rule 12).

THE HARNESS WAY (order part 4), each mirroring a defect this project has
already paid for once:
  * hardcoded prompt constants        -- the reader's instructions are part of
                                         the rig, not a caller's improvisation
  * controls-first / FINAL CONTROLS   -- reading_engine.make_prompt's protocol,
                                         so certify.py can score this lane with
                                         the SAME comparator as every other
  * provenance json beside every reply-- which model signed a reading is part
                                         of the reading's evidence (22.18(2))
  * substitution guard on the model id-- never-list #1. reader_isolation was
                                         asking for a family and TRUSTING that
                                         it got one; a fluent reply from the
                                         wrong model would have been collected
                                         as a vote. Here the API echoes the
                                         model it actually ran and we check it.
  * error bodies in the refusal set   -- a dry or erroring lane must REFUSE AND
                                         REPORT. 22.13(8): a failed dispatch
                                         once got saved as transcript.txt and
                                         would have scarred a reader for a
                                         reason that had nothing to do with its
                                         eyes.
  * journal every call, model + cost  -- scratch/ow_jobs.jsonl, append-only
  * hard daily USD cap                -- OW_DAILY_USD_CAP, default $1.00/day,
                                         same shape as tk_broker's TK_CREDIT_CAP

MEASURED COSTS (16 Sep tryout, 50 items, $0.0177 total):
  word-card read   avg $0.00008  max $0.00015
  entry-band read  avg $0.00046  max $0.00117
  largest item tested (full certificate crop)  $0.00251
Account: $10.00 prepaid balance; DeepInfra also enforces a $25/month cap on the
account. The daily cap here is a THIRD, tighter fence -- a runaway loop should
hit ours in minutes, not theirs in weeks.

usage:
    python tools/ow_reader.py selftest
    python tools/ow_reader.py probe            # one live call, SYNTHETIC image
    python tools/ow_reader.py status
    python tools/ow_reader.py read --purpose draft --mode word \\
        --image crop.jpg --out reply.txt
    python tools/ow_reader.py read --purpose calibration \\
        --prompt-file run/prompt.txt --image run/c1.jpg --image run/c2.jpg \\
        --require-regex "FINAL CONTROLS:" --out scratch/ow_reply.txt

NOTE THE --out PATH IN THAT LAST EXAMPLE, and do not "improve" it. An earlier
draft of this docstring wrote the reply to `run/transcript.txt`, and an
adversarial review showed what that costs: certify.py collect POLLS each staged
run and, the moment transcript.txt exists, shells out to `reading_engine answer
--run <id>`, which attributes the text to whichever reader the run was staged
for. A Qwen reply written there becomes COWORK-FABLE'S VOTE -- two families that
are one model, with a signature on it, and the genuine Fable read then locked
out by the one-vote rule. cmd_read now REFUSES such a path outright. The lesson
generalises: a usage example is executable documentation, and an unsafe one is
a defect, not a typo.
"""

import argparse
import base64
import datetime as _dt
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"

ROOT = Path(__file__).resolve().parent.parent
JOURNAL = ROOT / "scratch" / "ow_jobs.jsonl"
SECRETS = ROOT / "secrets.env"
POLICY = ROOT / "record" / "policy.json"
SETTINGS = Path.home() / ".claude" / "settings.json"

# --- the lane, pinned ------------------------------------------------------
# Verified working 16 Sep 2026 and named in Derek's order. Pinned as a constant
# rather than taken from a flag: "which model answered" is only meaningful as a
# check if the thing it is checked AGAINST cannot be bent by the caller.
BASE_URL = "https://api.deepinfra.com/v1/openai"
MODEL_ID = "Qwen/Qwen3-VL-235B-A22B-Instruct"

# Daily spend fence. Deliberately an environment knob with a low default, like
# TK_CREDIT_CAP: the failure mode being fenced is a loop, and a loop does not
# read documentation.
DAILY_USD_CAP = float(os.environ.get("OW_DAILY_USD_CAP", "1.00"))

# Worst case a single call may cost, for the pre-flight headroom test. The cap
# can only be enforced BEFORE a call, but a call's cost is only known AFTER it,
# so the gap is closed with a conservative ceiling: 4x the largest item ever
# measured ($0.00251). If a call somehow costs more than this the cap can be
# overshot by at most this much, once -- and the journal will show it.
MAX_ITEM_USD = 0.01

TIMEOUT_S = 300

# --- prompt constants (order part 4: "hardcoded prompt constants") ---------
# Verbatim from the tryout scorecard's VERIFIED FACTS block, which is the prose
# these numbers were actually measured under. Changing them silently would
# invalidate the calibration they are quoted beside, so they live here as
# constants and any edit is a visible diff.
PROMPT_WORD = (
    "Transcribe the handwritten word in this image exactly as written. "
    "Copy every letter precisely as drawn. Do not modernize the spelling. "
    "Do not expand or interpret abbreviations. If one letter is genuinely "
    "unresolvable from the ink, replace only that letter with [?]. "
    "Reply with the word only, no commentary."
)

PROMPT_TEXT = (
    "Transcribe the text in this image exactly as written, line by line. "
    "Rules: copy each word precisely as written; do not modernize spelling, "
    "vocabulary, or grammar; keep archaic forms and abbreviations exactly as "
    "written; preserve the capitalization as drawn; do not translate. "
    "If a word will not resolve from the ink, write [?] in its place. "
    "Output only the transcription itself."
)

# The blind-reader system prompt. Mirrors reader_isolation's
# --append-system-prompt so a reply from this lane was produced under the same
# standing instruction as a reply from the Claude lane.
SYSTEM_PROMPT = (
    "You are a blind reader. You never receive target answers. Transcribe only "
    "what is visibly written; mark uncertainty as [?]. Do not speculate about "
    "names or dates."
)

# --- refusal sets ----------------------------------------------------------
# Reply bodies that prove the lane never read anything. Saving one of these as
# a reading is the 22.13(8) failure: a dispatch error wearing a reading's
# clothes, which the scorer would then charge to the reader's reliability.
# The first block is reader_isolation's set; the rest are this lane's own
# billing/auth/capacity wording, which is the part Derek's order calls out --
# "a dry or erroring lane must REFUSE AND REPORT".
# TWO SETS, and the split is a correctness fix, not tidiness. The first pass of
# this list mixed unambiguous API wording with ordinary English -- "billing",
# "unauthorized", "forbidden", "does not exist", "try again later" -- and
# matched them as bare substrings against the TRANSCRIPTION. On the American
# print and censuses this lane is meant to read, those words occur in the
# records themselves: a deed reciting an "unauthorized" conveyance, a pension
# file saying a claim "does not exist", any page mentioning billing. A genuine
# reading would have been thrown away and reported as a dispatch failure -- the
# 22.13(8) error running backwards, discarding evidence instead of banking
# noise. So:
#   ALWAYS_FATAL  -- phrases no transcription of a 19th-century record can
#                    contain; safe to match anywhere in the reply.
#   ERROR_CONTEXT -- real API wording that is also ordinary English; matched
#                    ONLY when the envelope already looks like an error
#                    (non-200, or a JSON `error` object in the payload).
ALWAYS_FATAL = (
    "out of usage credits",
    "rate_limit",
    "rate limit exceeded",
    "may not exist or you may not have access",
    "not logged in",
    "invalid api key",
    "authentication_error",
    "credit balance is too low",
    "insufficient balance",
    "insufficient_quota",
    "insufficient credits",
    "quota exceeded",
    "model not found",
    "server_error",
    "internal server error",
    "bad gateway",
    "service unavailable",
)

ERROR_CONTEXT = (
    "payment required",
    "billing",
    "unauthorized",
    "forbidden",
    "does not exist",
    "overloaded",
    "try again later",
)

# Scripts this lane may NEVER take a vote on, whatever the policy says. Derek's
# order is absolute on this one ("always"), so it is not delegated to a config
# file that a later session could edit without re-reading the order.
KURRENT_DENY = (
    "kurrent", "german", "deutsch", "sutterlin", "suetterlin", "fraktur",
    "parish register", "kirchenbuch", "matricula", "latin baptis", "taufen",
    "sterbefalle", "ehen", "mechenried", "humprechtshausen", "folio",
)

# The order does not say "anything that is not Kurrent" -- it names the material
# positively: "American print, censuses, certificates, clear hands". A deny-list
# alone is the wrong shape for that: it grants a seat to everything nobody
# thought to forbid, so the fence leaks by default and the leak is invisible.
# A second-vote seat therefore needs a POSITIVE match here as well as a clean
# deny scan. Unrecognised material gets no seat and says so, which is the
# fail-closed direction.
EASY_ALLOW = (
    "american", "census", "certificate", "print", "printed", "typed",
    "typescript", "english cursive", "clear hand", "clerk", "obituary",
    "newspaper", "index card", "ledger", "register of deeds",
)

PURPOSES = ("draft", "second-vote-easy", "calibration")


# --- small helpers ---------------------------------------------------------
def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def sha1_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:16]


def secret(name: str):
    """Read a key from the environment, else from the gitignored secrets.env.

    Never returned to a caller that prints it, never journalled, never echoed.
    """
    v = os.environ.get(name)
    if v:
        return v.strip()
    if SECRETS.exists():
        for line in SECRETS.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, val = line.partition("=")
            if k.strip() == name:
                return val.strip().strip('"').strip("'")
    return None


def routing_is_zai() -> bool:
    """Never-list #1. This lane does not USE Anthropic routing, but a vote it
    produces could reach the record, and a Z.ai-routed session may not register
    a reading at all. Checked for vote-grade purposes only."""
    if "z.ai" in os.environ.get("ANTHROPIC_BASE_URL", ""):
        return True
    try:
        env = json.loads(SETTINGS.read_text(encoding="utf-8")).get("env", {})
        return "z.ai" in str(env.get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        return False


def _policy_readers() -> dict:
    try:
        return json.loads(POLICY.read_text(encoding="utf-8")).get("readers") or {}
    except (OSError, ValueError):
        return {}


def offsite_upload_allowed(readers: dict | None = None) -> bool:
    """record/policy.json readers.offsite_upload_ok.

    THE GATE THAT GOVERNS THIS WHOLE LANE, and it is not one this tool invented:
    it already exists for the zcode-glm courier reader, and its own comment in
    policy.json says it is "Derek's decision, not a session's: may a crop of a
    record image be uploaded to a third-party server so a reader there can see
    it? ... Set true only on Derek's word, in this file".

    Sending a crop to DeepInfra is exactly that act. reading_engine.py enforces
    this for its own readers; a new tool that did not would not be a new lane,
    it would be a hole in an existing gate. So it is enforced here too, and
    `probe` is built on a SYNTHETIC image precisely so the lane can be proven
    end to end without needing this flag flipped.

    `readers` is injectable so the selftest can prove BOTH branches against
    fixture policies instead of asserting the live file against itself.

    16 Sep 2026: the check itself now lives in tools/offsite_gate.py, because a
    gate implemented per-tool is how the 16 Sep tryout uploaded 50 crops while
    the flag was false -- it was a new tool and simply did not know the gate
    existed. One place, every caller.
    """
    try:
        from offsite_gate import allowed as _allowed
    except ImportError:          # keep the lane fail-closed, never fail-open
        r = _policy_readers() if readers is None else readers
        return r.get("offsite_upload_ok") is True
    return _allowed(readers if readers is not None
                    else (_policy_readers() or {}))


def policy_sanctions_vote(readers: dict | None = None) -> bool:
    """May this lane occupy a READING seat yet?

    Order part 5: "Before the policy trusts it: re-run calibration through the
    project's own certify machinery, control cards only... Until the policy.json
    edit lands, the standing instruction stands: if fable hits credit limits,
    report and stop - do not substitute."

    So the answer is NO until record/policy.json names this lane as a permitted
    reader. Encoded as a live read of the policy file rather than a constant, so
    the day Derek makes the edit this tool starts honouring it with no code
    change -- and not one minute before.
    """
    r = _policy_readers() if readers is None else readers
    names = set(r.get("required_readers_handwriting") or [])
    names |= set(r.get("bulk_scan_readers") or [])
    names |= set(r.get("second_vote_easy_readers") or [])
    # Matched against the LANE's own names only. Deliberately NOT a loose
    # substring scan over the whole policy file: `external_reader_candidates`
    # already holds a zcode entry that merely DESCRIBES a candidate, and a
    # description must never be mistaken for a sanction.
    return any(n in ("ow-qwen", "qwen", "ow-reader") or
               str(n).lower().startswith(("ow-qwen", "qwen/"))
               for n in (str(x).lower() for x in names))


# --- journal + cap ---------------------------------------------------------
def load_journal() -> list:
    rows = []
    if JOURNAL.exists():
        for line in JOURNAL.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass  # a torn line is skipped, never silently repaired
    return rows


def append_journal(row: dict) -> None:
    """Append-only, one line per CALL -- including refused ones.

    A refused call is the most important kind to journal: it is the evidence
    that the fence held, and if an error still cost money the ledger has to
    show it. Written with a flush so a killed process cannot lose the line that
    proves what it spent.
    """
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def spend_last_24h(rows=None) -> float:
    """Rolling 24h USD, the tk_broker shape. Unknown-cost calls are charged the
    conservative ceiling so an unpriced lane cannot spend without counting."""
    rows = load_journal() if rows is None else rows
    cutoff = _dt.datetime.now(_dt.timezone.utc) - _dt.timedelta(hours=24)
    total = 0.0
    for r in rows:
        try:
            ts = _dt.datetime.fromisoformat(str(r.get("ts", "")))
        except ValueError:
            continue
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=_dt.timezone.utc)
        if ts >= cutoff:
            c = r.get("cost_usd")
            total += float(c) if isinstance(c, (int, float)) else MAX_ITEM_USD
    return total


# --- guards ----------------------------------------------------------------
def question_leaks(text: str):
    """Rule 26a, word-boundary aware (engineering debt 24 was the substring
    version). A question may never carry its own answer."""
    return re.findall(r"\b(expected|should read|probably reads|we think|"
                      r"the name is)\b", text or "", re.I)


def model_check(payload: dict):
    """Refuse a reply that a DIFFERENT MODEL produced -- 22.18(2)'s principle.

    reader_isolation learned this the expensive way: it asked for a family and
    then trusted that it got one, and a fluent reply from something that was
    NOT Fable would have been written into transcript.txt and collected as
    Fable's vote. Two reader families would have been one model, with a
    signature on it.

    An OpenAI-compatible response echoes the model it actually ran in `model`.
    Three outcomes and only one of them saves anything:
      * no `model` field      -> unattributable -> REFUSE (fail closed)
      * a different model id  -> silent substitution -> REFUSE
      * the pinned id         -> accept, and write it into the provenance
    A different Qwen VARIANT is still a substitution: a silent downgrade to a
    smaller model is precisely the "adjacent thing described as the thing you
    asked for" that the standing instructions forbid.
    """
    got = payload.get("model")
    if not got:
        return ("the API reported NO model on the response, so which model "
                "signed this reply cannot be established. Fail closed: an "
                "unattributable reply is never a reading"), None
    if str(got).strip().casefold() != MODEL_ID.casefold():
        return (f"SILENT MODEL SUBSTITUTION: asked for {MODEL_ID!r} but "
                f"{str(got)!r} answered"), str(got)
    return None, str(got)


def reply_is_unusable(reply: str, http_status: int, require: str | None,
                      finish_reason: str | None = None,
                      payload: dict | None = None):
    """A refusal reason, or None if the reply may be saved."""
    if http_status != 200:
        return f"HTTP {http_status} -- the lane errored, this is not a reading"
    if not (reply or "").strip():
        return "the lane returned an empty reply"
    if finish_reason == "length":
        # A TRUNCATED TRANSCRIPTION IS THE WORST KIND OF BAD READING: it is
        # fluent, it is correct as far as it goes, and it silently drops the
        # end of the band -- which on an entry band is where the parents and
        # the godparents live. It also cannot carry the FINAL CONTROLS line,
        # because that line is last. Refuse it as a dispatch failure rather
        # than bank a partial band as a complete one.
        return ("the reply hit the token ceiling (finish_reason='length') and "
                "is TRUNCATED -- a partial transcription is not a reading")
    low = reply.lower()
    for sig in ALWAYS_FATAL:
        if sig in low:
            return f"reply is an error body, not a reading ({sig!r})"
    # The ambiguous ones only count when the envelope already looks wrong --
    # otherwise an American deed reciting an "unauthorized" conveyance would be
    # discarded as a billing error.
    envelope_bad = bool(http_status != 200
                        or (isinstance(payload, dict) and payload.get("error")))
    if envelope_bad:
        for sig in ERROR_CONTEXT:
            if sig in low:
                return (f"reply is an error body, not a reading ({sig!r}, in an "
                        f"error envelope)")
    if require and not re.search(require, reply):
        return (f"reply does not match the protocol the caller requires "
                f"(--require-regex {require!r}) -- it did not answer the ask")
    return None


def protocol_check(prompt: str, image_names: list):
    """If the prompt uses the engine's controls-first protocol, every control
    it names must actually be attached.

    22.14(9) is the reason: certify.py once staged a blind read carrying ONE
    control while its status line claimed two, because it counted names instead
    of the controls that really attach. Half the calibration, silently. The
    same arithmetic error is available here, so the same check is made here.
    """
    if "FINAL CONTROLS:" not in prompt:
        return None
    named = set(re.findall(r"\b(c\d+)=", prompt))
    stems = {Path(n).stem.lower() for n in image_names}
    missing = sorted(n for n in named if n.lower() not in stems)
    if missing:
        return (f"the prompt's FINAL CONTROLS line names {missing} but no such "
                f"image was attached (attached: {sorted(stems)}). A run that "
                f"scores a control it never showed is half a calibration")
    return None


def _fold(s: str) -> str:
    """Accent-folded, lowercased. Without this 'Sutterlin' is denied and
    'Sütterlin' sails straight through the fence -- the deny list is ASCII and
    the real spelling is not."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", (s or "").lower())
                   if not unicodedata.combining(c))


def fenced_yard_check(purpose: str, script: str | None,
                      readers: dict | None = None, material: str = "",
                      zai: bool | None = None):
    """Derek's part-3 rule, enforced rather than described.

    16 Sep 2026, after review: the first version drew this fence around
    --script ALONE -- a free-text label the caller types -- and never looked at
    the prompt or the image paths actually transmitted. So the one rule Derek
    made absolute ("hard German Kurrent certification requires cowork-fable,
    ALWAYS") was enforced against a LABEL rather than against the material, and
    calling the hand "old script" would have bought a Kurrent second-vote seat.
    `material` now carries the resolved prompt text and image paths, and the
    scan is accent-folded. A fence you can walk around by renaming the thing
    outside it is not a fence.
    """
    if purpose not in PURPOSES:
        return f"--purpose must be one of {list(PURPOSES)}"
    if purpose != "second-vote-easy":
        return None
    if not (script or "").strip():
        return ("--script is required for a second-vote seat: the fence is "
                "drawn around the HAND, so the hand has to be named")
    # Everything that will actually reach the model, not just the label.
    hay = _fold(f"{script} {material}")
    for bad in KURRENT_DENY:
        if bad in hay:
            return (f"the fenced-yard rule bars this -- the material names "
                    f"{bad!r}. Derek's order of 16 Sep is absolute -- hard "
                    f"German Kurrent certification requires cowork-fable, "
                    f"ALWAYS. This lane may draft that material, never "
                    f"certify it")
    if not any(good in _fold(script) for good in EASY_ALLOW):
        return (f"--script {script!r} does not positively match the EASY "
                f"material the order sanctions for a second-vote seat "
                f"(American print, censuses, certificates, clear hands). "
                f"Unrecognised material gets no seat: the fence fails closed "
                f"rather than granting everything nobody thought to forbid")
    if not policy_sanctions_vote(readers):
        return ("record/policy.json does not name this lane as a "
                "permitted reader, so it has no reading seat to sit in. Order "
                "part 5: the tryout is evidence, not the trust gate -- a "
                "certify.py calibration comes first, then Derek's policy edit. "
                "Until then the standing instruction stands: if fable hits "
                "credit limits, report and stop, do not substitute")
    if routing_is_zai() if zai is None else zai:
        return ("model routing is Z.ai, and never-list #1 forbids "
                "registering a reading from such a session")
    return None


# --- the call --------------------------------------------------------------
NEUTRAL_STEM = re.compile(r"^(c\d+|t\d+|item\d*)$", re.I)


def image_label(p, index: int) -> str:
    """The label spoken to the reader before an image.

    16 Sep 2026, after review: the first version sent `Path(p).stem` for EVERY
    image. That is engineering debt 23 reintroduced -- reader_isolation renames
    crops to a neutral `item.jpg` precisely because a filename is injected
    context, and a folder named rt23-line72-elmer leaks a given name straight
    into a blind read. The engine's own stems (c1/c2/t1) are neutral by design
    and are the only case the labelling argument actually needs, so those pass
    through and everything else becomes positional.
    """
    stem = Path(p).stem
    return stem if NEUTRAL_STEM.match(stem) else f"image {index}"


def _mime(p: Path) -> str:
    return {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".gif": "image/gif"}.get(
                p.suffix.lower(), "image/jpeg")


def build_request(prompt: str, images: list) -> dict:
    """OpenAI-compatible multimodal chat body. Images are inlined as data URLs,
    in the order given -- controls first, exactly as the engine's protocol
    requires, because the reader is told to calibrate before it reads.

    EACH IMAGE IS LABELLED IN A TEXT PART IMMEDIATELY BEFORE
    IT, and that is not cosmetic -- it is what makes the engine's protocol
    possible over this API at all. reading_engine's prompt says "read the
    CONTROL images (c1, c2)" and demands the reply end
    "FINAL CONTROLS: c1=<word> c2=<word> | TARGET: ...", and parse_final reads
    those labels straight back out. A Claude reader in a blind folder learns
    the mapping from the FILENAMES it passes to Read. Over an HTTP API there
    are no filenames: the model would receive three anonymous images and would
    have to GUESS which was c1. Its labels would then be assigned by luck and
    the control check would be scoring a coin flip -- the exact "reader
    identity coin flip" failure 22.14(1)(b) warns about, but silent.
    The stems (c1/c2/t1) are already neutral by the engine's own design, so
    naming THOSE leaks nothing -- see image_label, which refuses to speak any
    other filename to the reader.
    """
    content = []
    for i, p in enumerate(images, 1):
        raw = Path(p).read_bytes()
        content.append({"type": "text", "text": image_label(p, i) + ":"})
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{_mime(Path(p))};base64,"
                                 + base64.b64encode(raw).decode("ascii")},
        })
    content.append({"type": "text", "text": prompt})
    return {
        "model": MODEL_ID,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        # Deterministic-as-possible: a reading is not a creative task, and a
        # re-read that differs only by sampling noise is not new evidence.
        "temperature": 0,
        "max_tokens": 1500,
    }


def call_api(body: dict, key: str):
    """One request. Returns (http_status, payload_or_None, raw_text)."""
    req = urllib.request.Request(
        BASE_URL + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json",
                 "User-Agent": "hunter-knotts ow_reader"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        status = e.code
    except (urllib.error.URLError, OSError) as e:
        return 0, None, f"transport failure: {e}"
    try:
        return status, json.loads(raw), raw
    except ValueError:
        return status, None, raw


def extract(payload: dict):
    """(reply_text, usage_dict, finish_reason) from an OpenAI-shaped payload."""
    if not isinstance(payload, dict):
        return "", {}, None
    ch = (payload.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    txt = msg.get("content")
    if isinstance(txt, list):  # some servers return content parts
        txt = "".join(part.get("text", "") for part in txt
                      if isinstance(part, dict))
    return (txt or ""), (payload.get("usage") or {}), ch.get("finish_reason")


def cost_of(usage: dict):
    """(cost_usd, source). The API's own estimate is authoritative when present.

    When it is absent the cost is NOT invented from a guessed price table --
    this project has been bitten by numbers that looked measured and were not.
    It is recorded as unknown, and the cap charges the conservative ceiling.
    """
    for k in ("estimated_cost", "cost", "total_cost"):
        v = usage.get(k)
        if isinstance(v, (int, float)):
            return float(v), f"api.{k}"
    return None, "unknown (cap charged the conservative ceiling)"


# --- commands --------------------------------------------------------------
def cmd_read(a) -> int:
    images = [Path(p) for p in (a.image or [])]
    if not images:
        print("REFUSE: --image is required")
        return 2
    for p in images:
        if not p.exists():
            print(f"REFUSE: no image at {p}")
            return 2

    # 1. the destination, BEFORE anything is spent. THIS IS THE GUARD THAT
    #    STOPS THIS LANE BECOMING A SILENT SUBSTITUTE, and it was missing from
    #    the first version of this file -- which is exactly the hole Derek's
    #    order part 3 exists to prevent, built by the tool meant to prevent it.
    #    An adversarial review found it: certify.py collect POLLS each staged
    #    run and, whenever <run>/transcript.txt merely EXISTS, shells out to
    #    reading_engine.py answer --run <id>; answer attributes the text to
    #    pend["reader"], i.e. to whoever the run was staged for. So writing a
    #    Qwen reply to r0485's transcript.txt would have banked it as
    #    COWORK-FABLE'S vote -- family "claude", two families that are one
    #    model, with a signature on it. The provenance sidecar does not save us:
    #    NOTHING in the repo reads it (grep: written in two places, read in
    #    none). And the engine's one-vote rule would then have locked out the
    #    REAL fable read without --new-evidence.
    if a.out:
        out_res = Path(a.out).resolve()
        eng_dir = (ROOT / "scratch" / "vision_test" / "engine").resolve()
        in_engine = eng_dir in out_res.parents
        if in_engine and not (a.purpose == "calibration"
                             and policy_sanctions_vote()):
            print("REFUSE: --out points inside the engine's run tree\n"
                  f"  ({out_res})\n"
                  "  A file there is INGESTED AS THE STAGED READER'S VOTE: "
                  "certify.py collect polls for transcript.txt and "
                  "reading_engine answer attributes it to whichever reader the "
                  "run was staged for. Writing this lane's reply there would "
                  "make it a silent substitute for that reader -- the one thing "
                  "Derek's order of 16 Sep forbids outright, and never-list #1 "
                  "besides.\n"
                  "  Nothing was sent. Write the reply somewhere else "
                  "(scratch/), read it yourself, and never let this lane hand a "
                  "vote to a seat it has not earned.")
            return 2
        if out_res.name == "transcript.txt":
            print("REFUSE: --out is named transcript.txt, which is the engine's "
                  "reserved vote filename. Even outside the run tree that name "
                  "invites a later session to move it into one. Pick another "
                  "name. Nothing was sent.")
            return 2

    # 2. a bad --require-regex must be caught BEFORE the money is spent, not
    #    raised after it (re.error between call_api and append_journal would
    #    lose the spend record entirely).
    if a.require_regex:
        try:
            re.compile(a.require_regex)
        except re.error as e:
            print(f"REFUSE: --require-regex is not a valid pattern ({e}). "
                  "Nothing was sent.")
            return 2

    # 3. the prompt
    if a.prompt_file:
        pf = Path(a.prompt_file)
        if not pf.exists():
            print(f"REFUSE: no prompt file at {pf}")
            return 2
        prompt = pf.read_text(encoding="utf-8")   # verbatim: the engine wrote it
    elif a.mode == "word":
        prompt = PROMPT_WORD
    elif a.mode == "text":
        prompt = PROMPT_TEXT
    elif a.question:
        prompt = a.question
    else:
        print("REFUSE: need --prompt-file, --mode word|text, or a question")
        return 2

    # Rule 26a over EVERYTHING the reader will be told, prompt and image labels
    # alike. The labels were unchecked in the first version.
    labels = " ".join(image_label(p, i) for i, p in enumerate(images, 1))
    leak = question_leaks(prompt) or question_leaks(labels)
    if leak:
        print(f"REFUSE (rule 26a): the prompt or an image label pre-states an "
              f"answer ({leak[0]!r}). Blind means blind.")
        return 2

    bad = protocol_check(prompt, [p.name for p in images])
    if bad:
        print("REFUSE: " + bad)
        return 2

    # 4. THE FENCE, now judged on the material actually sent -- the resolved
    #    prompt and the image paths -- not on the caller's --script label alone.
    bad = fenced_yard_check(a.purpose, a.script,
                            material=prompt + " " + " ".join(str(p) for p in images))
    if bad:
        print("REFUSE: " + bad)
        return 2

    # 5. the offsite-upload gate -- Derek's decision, in policy.json
    if not offsite_upload_allowed():
        print("REFUSE: record/policy.json readers.offsite_upload_ok is false, "
              "and this lane can only read a crop by UPLOADING IT to a "
              "third-party server (DeepInfra).\n"
              "  That flag is Derek's decision, recorded in the tool ledger, "
              "not a session's to assume: 'Set true only on Derek's word, in "
              "this file.'\n"
              "  Nothing was sent. To prove the lane end to end without it, "
              "run:  python tools/ow_reader.py probe  (synthetic image, no "
              "record pixels leave the machine).")
        return 3

    key = secret("DEEPINFRA_API_KEY")
    if not key:
        print("REFUSE: no DEEPINFRA_API_KEY in the environment or secrets.env. "
              "A dry lane REFUSES AND REPORTS; it never saves an error as a "
              "reading.")
        return 2

    # 4. the daily cap, with headroom for the call about to be made
    spent = spend_last_24h()
    if spent + MAX_ITEM_USD > DAILY_USD_CAP:
        print(f"REFUSE: daily cap -- ${spent:.4f} spent in the last 24h and a "
              f"call could cost up to ${MAX_ITEM_USD:.4f}, against "
              f"OW_DAILY_USD_CAP=${DAILY_USD_CAP:.2f}. Nothing was sent.")
        return 3

    body = build_request(prompt, images)
    img_meta = [{"path": str(p), "bytes": p.stat().st_size,
                 "sha1": sha1_bytes(p.read_bytes())} for p in images]
    prompt_sha1 = sha1_bytes(prompt.encode("utf-8"))

    if a.dry_run:
        print("=== DRY RUN -- nothing sent ===")
        print(f"endpoint : {BASE_URL}/chat/completions")
        print(f"model    : {MODEL_ID}")
        print(f"purpose  : {a.purpose}   script: {a.script or '(none)'}")
        print(f"images   : {[m['path'] for m in img_meta]}")
        print(f"24h spend: ${spent:.4f} / ${DAILY_USD_CAP:.2f}")
        print("=== EXACT PROMPT ===")
        print(prompt)
        print("=== end prompt ===")
        return 0

    # THE MONEY IS SPENT ON THIS LINE. Everything after it runs inside a
    # try/finally so the ledger row is written no matter what raises: a crash
    # between the call and the journal would leave real spend uncounted, and
    # spend_last_24h is what enforces the cap.
    status, payload, raw = call_api(body, key)
    row = {"ts": _now(), "tool": "ow_reader", "purpose": a.purpose,
           "script": a.script, "requested_model": MODEL_ID, "answered_by": None,
           "endpoint": BASE_URL, "images": img_meta, "prompt_sha1": prompt_sha1,
           "http_status": status, "finish_reason": None,
           "tokens": {}, "cost_usd": None, "cost_source": "not yet parsed",
           "ok": False, "refusal": "journalled before the verdict was reached",
           "out": str(a.out) if a.out else None}
    journalled = False
    try:
        reply, usage, finish = extract(payload or {})
        cost, cost_src = cost_of(usage)
        swap, answered = model_check(payload or {})
        refusal = swap or reply_is_unusable(reply, status, a.require_regex,
                                            finish, payload)
        row.update({
            "answered_by": answered, "finish_reason": finish,
            "tokens": {"prompt": usage.get("prompt_tokens"),
                       "completion": usage.get("completion_tokens"),
                       "total": usage.get("total_tokens")},
            "cost_usd": cost, "cost_source": cost_src,
            "ok": refusal is None, "refusal": refusal,
        })
    finally:
        if not journalled:
            append_journal(row)
            journalled = True

    print(f"  requested model : {MODEL_ID}")
    print(f"  answered by     : {answered or '(none reported)'}")
    print(f"  http            : {status}   finish: {finish}")
    print(f"  cost            : "
          + (f"${cost:.5f} ({cost_src})" if cost is not None else f"UNKNOWN ({cost_src})"))
    print(f"  24h spend       : ${spend_last_24h():.4f} / ${DAILY_USD_CAP:.2f}")

    if refusal:
        print(f"REFUSE: not saving a reply -- {refusal}.")
        if a.out:
            fail = Path(str(a.out) + ".FAILED")
            fail.parent.mkdir(parents=True, exist_ok=True)
            fail.write_text(
                f"# NOT A READING -- dispatch failed: {refusal}\n"
                f"# http={status} requested={MODEL_ID} answered_by={answered}\n"
                f"--- extracted reply ---\n{reply}\n"
                f"--- raw response ---\n{raw}\n",
                encoding="utf-8")
            print(f"failure evidence saved to {fail} (NOT {a.out})")
        else:
            print(reply or raw)
        return 1

    if a.out:
        # THE LANE GOES IN THE ARTIFACT, NOT ONLY BESIDE IT. A sidecar file is
        # the right place for detail, but nothing in this repo reads a sidecar,
        # whereas reading_engine.parse_seen_by already parses a "SEEN BY:" line
        # out of a transcript and _finish_run ledgers it for ANY reader. So the
        # identity travels IN the text: if this reply is ever moved somewhere it
        # does not belong, the first line says whose it is, in the one channel
        # the engine actually looks at. parse_final/_agrees search rather than
        # anchor, so a leading line costs the protocol nothing.
        stamped = (f"SEEN BY: {MODEL_ID} via DeepInfra (OPEN-WEIGHTS LANE, "
                   f"purpose={a.purpose}); CORE: same. NOT A CERTIFIER - this "
                   f"lane is never a required reader and never a second family "
                   f"for check Q.\n{reply}")
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(stamped, encoding="utf-8")
        Path(str(a.out) + ".provenance.json").write_text(
            json.dumps({
                "requested_model": MODEL_ID,
                "answered_by": answered,
                "endpoint": BASE_URL,
                "purpose": a.purpose,
                "script": a.script,
                "images": img_meta,
                "prompt_sha1": prompt_sha1,
                "prompt_file": a.prompt_file,
                "http_status": status,
                "finish_reason": finish,
                "tokens": row["tokens"],
                "cost_usd": cost,
                "cost_source": cost_src,
                "read_at": row["ts"],
                "LANE_NOTE": (
                    "OPEN-WEIGHTS LANE (Qwen3-VL via DeepInfra). Derek's order "
                    "16 Sep 2026: may DRAFT anything and may take the "
                    "second-vote seat on EASY material only. Hard German "
                    "Kurrent certification requires cowork-fable ALWAYS. Never "
                    "a silent substitute, never a sole certifier."),
            }, indent=1), encoding="utf-8")
        print(f"reply saved to {a.out}")
        print(f"provenance    {a.out}.provenance.json")
    else:
        print("--- reply ---")
        print(reply)
    return 0


def cmd_status(_a) -> int:
    rows = load_journal()
    print("=== OPEN-WEIGHTS READER LANE ===")
    print(f"  model        : {MODEL_ID}")
    print(f"  endpoint     : {BASE_URL}")
    print(f"  key present  : {'yes' if secret('DEEPINFRA_API_KEY') else 'NO -- lane is dry'}")
    print(f"  offsite gate : readers.offsite_upload_ok = "
          f"{offsite_upload_allowed()}"
          + ("" if offsite_upload_allowed()
             else "   <-- BLOCKS every read of a record crop"))
    print(f"  vote seat    : {'SANCTIONED by policy.json' if policy_sanctions_vote() else 'NOT sanctioned (draft + calibration only)'}")
    if not rows:
        print("  journal      : empty (no calls made through this tool)")
        return 0
    spent = spend_last_24h(rows)
    ok = sum(1 for r in rows if r.get("ok"))
    # "ok", not "saved": a calibration row has out=None and was never written
    # to a file, and a DISAGREE on a control card is a successful read, not a
    # refusal. Counting those as "saved" would overstate what is on disk.
    print(f"  journal      : {len(rows)} call(s), {ok} ok, {len(rows)-ok} refused")
    print(f"  24h spend    : ${spent:.4f} / ${DAILY_USD_CAP:.2f} "
          f"(OW_DAILY_USD_CAP)")
    known = [r["cost_usd"] for r in rows if isinstance(r.get("cost_usd"), (int, float))]
    if known:
        print(f"  lifetime     : ${sum(known):.4f} over {len(known)} priced call(s)")
    unattributed = [r for r in rows if r.get("ok") and not r.get("answered_by")]
    if unattributed:
        print(f"  WARNING      : {len(unattributed)} saved call(s) with no model "
              f"attribution -- that should be impossible; investigate")
    for r in rows[-5:]:
        c = r.get("cost_usd")
        print(f"    {r.get('ts')}  {r.get('purpose','?'):<17} "
              f"http={r.get('http_status')} "
              + (f"${c:.5f}" if isinstance(c, (int, float)) else "$?")
              + ("  OK" if r.get("ok") else f"  REFUSED: {str(r.get('refusal'))[:60]}"))
    return 0


def cmd_probe(a) -> int:
    """One live call against a SYNTHETIC image of known text.

    RESUME rule 24: before any tool's output is used as evidence, that tool must
    answer a question whose answer is already known, in the same run. This is
    that check for this lane -- and it is built on a locally rendered image on
    purpose, so the lane can be proven end to end WITHOUT uploading a single
    pixel of Derek's record while readers.offsite_upload_ok is false.
    """
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("REFUSE: Pillow is not available, so the known-answer image "
              "cannot be rendered. Not probing with a record crop instead.")
        return 2
    key = secret("DEEPINFRA_API_KEY")
    if not key:
        print("REFUSE: no DEEPINFRA_API_KEY -- the lane is dry. REPORTED, not "
              "worked around.")
        return 2
    spent = spend_last_24h()
    if spent + MAX_ITEM_USD > DAILY_USD_CAP:
        print(f"REFUSE: daily cap -- ${spent:.4f} of ${DAILY_USD_CAP:.2f} "
              f"already spent in 24h. Nothing was sent.")
        return 3

    known = a.word or "Hunterknotts"
    img = Image.new("RGB", (620, 180), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 70), known, fill="black")
    # scale up so the glyphs are not 11 px tall -- the engine's own lesson
    img = img.resize((1240, 360), Image.LANCZOS)
    out = ROOT / "scratch" / "ow_probe_synthetic.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)

    # The prompt has to match the fixture. Asking for "the single word" while
    # rendering two made the probe report FAIL on a perfectly good reply that
    # returned the first word only -- the model obeyed, the test did not. A
    # known-answer control that can fail for a reason other than the thing it
    # measures is worse than none, because it trains you to ignore it.
    multi = len(known.split()) > 1
    prompt = (("Transcribe the text in this image exactly as written. "
               "Reply with the text only, no commentary.") if multi else
              ("Transcribe the single word in this image exactly as written. "
               "Reply with the word only, no commentary."))
    body = build_request(prompt, [out])
    status, payload, raw = call_api(body, key)
    reply, usage, finish = extract(payload or {})
    cost, cost_src = cost_of(usage)
    swap, answered = model_check(payload or {})
    refusal = swap or reply_is_unusable(reply, status, None, finish)

    append_journal({
        "ts": _now(), "tool": "ow_reader", "purpose": "probe",
        "requested_model": MODEL_ID, "answered_by": answered,
        "endpoint": BASE_URL,
        "images": [{"path": str(out), "bytes": out.stat().st_size,
                    "sha1": sha1_bytes(out.read_bytes()), "synthetic": True}],
        "prompt_sha1": sha1_bytes(prompt.encode("utf-8")),
        "http_status": status, "finish_reason": finish,
        "tokens": {"prompt": usage.get("prompt_tokens"),
                   "completion": usage.get("completion_tokens"),
                   "total": usage.get("total_tokens")},
        "cost_usd": cost, "cost_source": cost_src,
        "ok": refusal is None, "refusal": refusal, "out": None,
    })

    print("=== LANE PROBE (synthetic image -- no record pixels sent) ===")
    print(f"  known answer : {known}")
    print(f"  reply        : {reply.strip()[:120]!r}")
    print(f"  answered by  : {answered or '(none reported)'}")
    print(f"  http         : {status}   finish: {finish}")
    print(f"  tokens       : {usage.get('prompt_tokens')} in / "
          f"{usage.get('completion_tokens')} out")
    print(f"  cost         : "
          + (f"${cost:.6f} ({cost_src})" if cost is not None else f"UNKNOWN ({cost_src})"))
    if refusal:
        print(f"PROBE REFUSED: {refusal}")
        return 1
    # BOTH sides normalised with the same function. The first version stripped
    # punctuation from the reply only, so any --word with a space or an accent
    # could never match and a perfect read was reported FAIL -- a control that
    # cries wolf gets ignored, which is worse than no control.
    def _n(s):
        return re.sub(r"[^a-z0-9]", "", _fold(s))
    hit = _n(known) in _n(reply)
    print(f"  known-answer control: {'PASS' if hit else 'FAIL'}")
    if not hit:
        print("PROBE FAIL -- the lane answered but could not return a word it "
              "was shown. Its output is NOT evidence until this passes.")
        return 1
    print("PROBE PASS -- lane live, model attributed, cost accounted, "
          "known-answer control returned.")
    return 0


def selftest() -> int:
    """Trigger every guard deliberately. A fix that is not proven recurs."""
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  {name}"
              + ("" if good else f"\n          got {got!r}\n         want {want!r}"))

    print("ow_reader selftest (spends nothing)")

    # --- the fenced yard (Derek's part-3 rule) ---
    check("draft purpose allowed", fenced_yard_check("draft", None), None)
    check("calibration purpose allowed", fenced_yard_check("calibration", None), None)
    check("unknown purpose refused", bool(fenced_yard_check("certify", None)), True)
    check("second-vote with no --script refused",
          bool(fenced_yard_check("second-vote-easy", None)), True)
    for hand in ("18th-century German Kurrent handwriting",
                 "German parish register hand", "Sutterlin"):
        check(f"second-vote on {hand[:28]!r} refused",
              "fenced-yard rule" in (fenced_yard_check("second-vote-easy", hand) or ""),
              True)
    # Both branches proved against FIXTURE policies. Asserting the live file
    # against itself would pass no matter what the code did.
    NO_SEAT = {"required_readers_handwriting": ["cowork-opus", "cowork-fable"]}
    SEATED = {"required_readers_handwriting": ["cowork-opus", "cowork-fable"],
              "second_vote_easy_readers": ["ow-qwen"]}
    EASY = "American census clerk print, 1900"
    easy = fenced_yard_check("second-vote-easy", EASY, NO_SEAT, zai=False)
    check("second-vote on EASY material refused while policy has no seat",
          bool(easy) and "policy.json" in easy, True)
    # Routing is INJECTED on both sides. The first version wrote the 'want' as
    # the same call as the 'got', which is an identity that can never fail --
    # the only never-list-#1 assertion in the file proved nothing.
    check("...and ALLOWED once policy.json names the lane (routing clean)",
          fenced_yard_check("second-vote-easy", EASY, SEATED, zai=False), None)
    check("...but REFUSED under Z.ai routing even with a seat (never-list #1)",
          "Z.ai" in (fenced_yard_check("second-vote-easy", EASY, SEATED,
                                       zai=True) or ""), True)
    check("Kurrent still refused EVEN WITH a policy seat (the fence is "
          "absolute)",
          "fenced-yard rule" in (fenced_yard_check(
              "second-vote-easy", "German Kurrent hand", SEATED,
              zai=False) or ""), True)
    # THE FENCE MUST JUDGE THE MATERIAL, NOT THE LABEL. Review finding: the
    # first version scanned --script only, so a Kurrent band relabelled
    # "old script" bought a seat.
    check("a Kurrent PROMPT is caught even when --script lies about the hand",
          "fenced-yard rule" in (fenced_yard_check(
              "second-vote-easy", EASY, SEATED,
              material="You are reading magnified crops of 18th-century "
                       "German Kurrent handwriting.", zai=False) or ""), True)
    check("a Kurrent IMAGE PATH is caught too",
          "fenced-yard rule" in (fenced_yard_check(
              "second-vote-easy", EASY, SEATED,
              material="scratch/de/216_folio97_1777.jpg", zai=False) or ""), True)
    check("accent-folded: 'Sutterlin' with an umlaut is still denied",
          "fenced-yard rule" in (fenced_yard_check(
              "second-vote-easy", "Sütterlin hand", SEATED,
              zai=False) or ""), True)
    check("unrecognised material gets NO seat (allow-list, fails closed)",
          "does not positively match" in (fenced_yard_check(
              "second-vote-easy", "some old script", SEATED,
              zai=False) or ""), True)

    # --- never-list #1: model substitution ---
    check("pinned model accepted",
          model_check({"model": MODEL_ID})[0], None)
    check("pinned model accepted case-insensitively",
          model_check({"model": MODEL_ID.upper()})[0], None)
    check("a DIFFERENT model refused (silent swap)",
          bool(model_check({"model": "Qwen/Qwen2-VL-7B-Instruct"})[0]), True)
    check("a smaller variant of the same family still refused",
          bool(model_check({"model": "Qwen/Qwen3-VL-30B-A3B-Instruct"})[0]), True)
    check("no model reported -> refused (unattributable)",
          bool(model_check({})[0]), True)

    # --- error bodies must never be saved as readings ---
    check("non-200 refused", bool(reply_is_unusable("a plausible word", 402, None)), True)
    check("empty reply refused", bool(reply_is_unusable("  \n", 200, None)), True)
    for sig in ("Insufficient balance to make the request",
                "Rate limit exceeded, try again later",
                "Invalid API key provided",
                "model not found"):
        check(f"error body refused anywhere: {sig[:32]!r}",
              bool(reply_is_unusable(sig, 200, None)), True)
    # THE OTHER HALF OF THAT FIX, and it is the one that protects evidence:
    # ambiguous wording counts ONLY inside an error envelope. These phrases
    # occur in the American records this lane is sanctioned to read, and the
    # first version discarded any reading containing one.
    for ok_text in ("an unauthorized conveyance of the west half",
                    "the said tract does not exist of record",
                    "paid to the county for billing of costs",
                    "Forbidden to remarry within the year"):
        check(f"genuine record text KEPT at http 200: {ok_text[:30]!r}",
              reply_is_unusable(ok_text, 200, None), None)
    check("the same wording IS refused when the envelope is an error",
          bool(reply_is_unusable("payment required", 402, None)), True)
    check("...and when the payload carries an error object",
          bool(reply_is_unusable("unauthorized", 200, None, "stop",
                                 {"error": {"message": "x"}})), True)
    check("protocol mismatch refused",
          bool(reply_is_unusable("Kaspar ... prose", 200, r"FINAL CONTROLS:")), True)
    check("TRUNCATED reply refused (finish_reason='length')",
          bool(reply_is_unusable("a long and fluent partial transcription",
                                 200, None, "length")), True)
    check("a complete reply with finish_reason='stop' is accepted",
          reply_is_unusable("Ibidem", 200, None, "stop"), None)
    check("a real controls-first reading is ACCEPTED",
          reply_is_unusable("c1 reads Ibidem\nFINAL CONTROLS: c1=Ibidem "
                            "c2=Dominico | TARGET: ... | CONFIDENCE: medium",
                            200, r"FINAL CONTROLS:"), None)

    # --- the engine protocol ---
    proto = ("... End with exactly this line:\nFINAL CONTROLS: c1=<word> "
             "c2=<word> | TARGET: <x> | CONFIDENCE: <low/medium/high>")
    check("controls named but not attached -> refused",
          bool(protocol_check(proto, ["c1.jpg", "t1.jpg"])), True)
    check("all named controls attached -> accepted",
          protocol_check(proto, ["c1.jpg", "c2.jpg", "t1.jpg"]), None)
    check("a non-protocol prompt is not policed",
          protocol_check(PROMPT_WORD, ["item.jpg"]), None)

    # --- rule 26a ---
    check("answer-bearing prompt refused",
          bool(question_leaks("transcribe the word; the name is Kaspar")), True)
    check("clean prompt passes", question_leaks(PROMPT_TEXT), [])

    # --- prompt constants are the measured ones ---
    check("PROMPT_WORD carries the [?] single-letter rule",
          "[?]" in PROMPT_WORD and "unresolvable" in PROMPT_WORD, True)
    check("PROMPT_TEXT forbids modernizing and translating",
          "do not modernize" in PROMPT_TEXT.lower()
          and "do not translate" in PROMPT_TEXT.lower(), True)
    check("system prompt is the blind-reader one",
          "blind reader" in SYSTEM_PROMPT.lower() and "[?]" in SYSTEM_PROMPT, True)

    # --- cost accounting ---
    check("api estimated_cost is used when present",
          cost_of({"estimated_cost": 0.00042})[0], 0.00042)
    check("cost source is named", cost_of({"estimated_cost": 1.0})[1],
          "api.estimated_cost")
    check("absent cost is UNKNOWN, never invented",
          cost_of({"prompt_tokens": 400})[0], None)

    # --- the cap ---
    now = _dt.datetime.now(_dt.timezone.utc)
    rows = [{"ts": (now - _dt.timedelta(hours=1)).isoformat(), "cost_usd": 0.4},
            {"ts": (now - _dt.timedelta(hours=30)).isoformat(), "cost_usd": 9.0},
            {"ts": (now - _dt.timedelta(hours=2)).isoformat(), "cost_usd": None}]
    got = round(spend_last_24h(rows), 6)
    check("24h window excludes older spend, charges unknown cost the ceiling",
          got, round(0.4 + MAX_ITEM_USD, 6))
    check("cap default is $1.00/day unless OW_DAILY_USD_CAP says otherwise",
          DAILY_USD_CAP == 1.00 or "OW_DAILY_USD_CAP" in os.environ, True)
    check("a single call cannot overshoot the cap by more than the ceiling",
          MAX_ITEM_USD >= 0.00251 * 2, True)

    # --- the gates this lane must obey, proved on fixtures ---
    check("offsite gate false -> blocked", offsite_upload_allowed(
        {"offsite_upload_ok": False}), False)
    check("offsite gate true -> allowed", offsite_upload_allowed(
        {"offsite_upload_ok": True}), True)
    check("offsite gate MISSING -> treated as false (fail closed)",
          offsite_upload_allowed({}), False)
    check("a policy that merely DESCRIBES a candidate is not a sanction",
          policy_sanctions_vote({"external_reader_candidates": {
              "ow-qwen": {"what": "qwen candidate, not yet trusted"}}}), False)
    check("a real seat entry IS a sanction",
          policy_sanctions_vote({"second_vote_easy_readers": ["ow-qwen"]}), True)
    check("an unrelated reader name is not a sanction",
          policy_sanctions_vote({"required_readers_handwriting":
                                 ["cowork-opus", "cowork-fable"]}), False)

    # --- the API binding that makes the engine protocol possible at all ---
    # These four were previously wrapped in `if probe_png.exists()` and the
    # fixture is untracked, so on a fresh clone they SILENTLY SKIPPED and the
    # selftest still printed PASS. A check that can vanish is not a check.
    # A 1x1 PNG written from bytes needs no PIL and always exists.
    import tempfile
    _PNG1 = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8"
        "AAAwAB/AF+8n8AAAAASUVORK5CYII=")
    with tempfile.TemporaryDirectory() as _td:
        c1 = Path(_td) / "c1.png"
        c1.write_bytes(_PNG1)
        leaky = Path(_td) / "rt23-line72-elmer.png"
        leaky.write_bytes(_PNG1)
        body = build_request("x", [c1])
        parts = body["messages"][1]["content"]
        check("a NEUTRAL engine stem is spoken to the reader (c1 must bind)",
              parts[0]["type"] == "text" and parts[0]["text"] == "c1:"
              and parts[1]["type"] == "image_url", True)
        check("the prompt is the LAST content part (its closing instruction "
              "really is last)", parts[-1]["text"], "x")
        check("the blind-reader system prompt is actually sent",
              body["messages"][0]["content"], SYSTEM_PROMPT)
        check("the pinned model is what is REQUESTED", body["model"], MODEL_ID)
        # engineering debt 23: a descriptive filename is injected context.
        check("a DESCRIPTIVE filename is NOT spoken to the reader (debt 23)",
              build_request("x", [leaky])["messages"][1]["content"][0]["text"],
              "image 1:")
        check("image_label keeps engine stems, neutralises everything else",
              (image_label("a/c2.jpg", 2), image_label("a/t1.jpg", 3),
               image_label("a/elmer-1900-birth.jpg", 4)),
              ("c2", "t1", "image 4"))

    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")

    r = sub.add_parser("read", help="one blind read through the open-weights lane")
    r.add_argument("question", nargs="?", default=None)
    r.add_argument("--image", action="append",
                   help="repeatable; CONTROLS FIRST, then the target")
    r.add_argument("--prompt-file", default=None,
                   help="use this file's text VERBATIM (the engine's prompt.txt)")
    r.add_argument("--mode", choices=("word", "text"), default=None,
                   help="use the hardcoded PROMPT_WORD / PROMPT_TEXT constant")
    r.add_argument("--purpose", required=True, choices=PURPOSES,
                   help="draft = anything; calibration = control cards through "
                        "certify; second-vote-easy = a real reading seat, "
                        "refused until policy.json sanctions it")
    r.add_argument("--script", default=None,
                   help="names the hand (required for second-vote-easy)")
    r.add_argument("--out", default=None)
    r.add_argument("--require-regex", default=None)
    r.add_argument("--dry-run", action="store_true",
                   help="print the exact request and spend nothing")

    sub.add_parser("status", help="journal rollup, gates, and 24h spend")
    p = sub.add_parser("probe", help="one live call on a SYNTHETIC known-answer "
                                     "image (no record pixels leave the machine)")
    p.add_argument("--word", default=None)
    sub.add_parser("selftest", help="prove every guard; spends nothing")

    a = ap.parse_args()
    if a.cmd == "read":
        return cmd_read(a)
    if a.cmd == "status":
        return cmd_status(a)
    if a.cmd == "probe":
        return cmd_probe(a)
    if a.cmd == "selftest":
        return selftest()
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
