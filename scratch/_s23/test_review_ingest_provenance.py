"""Break-test review_ingest.py's model attribution on a THROWAWAY copy (27 Sep 2026).

The real record/reviews.json is never written: the tool is copied into a temp
tree with its own record/, out/ and transcript, and run there. Its hash is
checked before and after to prove it. Every case that must be refused must
exit 2 with a REFUSED line (not a traceback) and must not grow reviews.json.

    python scratch/_s23/test_review_ingest_provenance.py
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REAL = os.path.join(ROOT, "record", "reviews.json")
PACK = "PKG053_verifier"
# Self-contained on a fresh clone: the reply is the COMMITTED verbatim transcript
# of RV038 (the real PKG053 verifier reply), and the package key is written into
# the sandbox below with the same content as the gitignored out/ original.
REPLY = os.path.join(ROOT, "scratch", "reviews", "RV038.txt")
KEY = {"package": PACK, "kind": "verifier", "items": ["E0350"],
       "decoy": {"decoy_id": "E0353", "based_on": "E0350", "alteration": "year 1882 -> 1883"}}
OPUS, FABLE = "claude-opus-5-5", "claude-fable-5-1"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def good_prov(reply_path, **over):
    p = {"requested_model": "opus", "answered_by": [OPUS], "exit": 0, "package": PACK,
         "source": "claude CLI modelUsage", "reply_sha256": sha(reply_path)}
    p.update(over)
    return p


# name, provenance (None = no file; callable(reply) -> obj), typed id, reviewer,
# tamper (edit the reply after the provenance was written), expect filed, expect model_id
CASES = [
    ("attested",                lambda r: good_prov(r),                                None,  "opus",  False, True,  OPUS),
    ("typed_matches",           lambda r: good_prov(r),                                OPUS,  "opus",  False, True,  OPUS),
    ("typed_WRONG_version",     lambda r: good_prov(r),                                "claude-opus-5", "opus", False, False, None),
    ("family_WRONG",            lambda r: good_prov(r, answered_by=[FABLE], requested_model="fable"), None, "opus", False, False, None),
    ("dispatched_fable_filed_opus", lambda r: good_prov(r, requested_model="fable", answered_by=[FABLE, OPUS]), None, "opus", False, False, None),
    ("typed_other_family_in_list", lambda r: good_prov(r, answered_by=[OPUS, FABLE]),  FABLE, "opus",  False, False, None),
    ("zcode_with_claude_prov",  lambda r: good_prov(r),                                None,  "zcode", False, False, None),
    ("prov_EMPTY",              lambda r: good_prov(r, answered_by=[]),                None,  "opus",  False, False, None),
    ("prov_string_answered_by", lambda r: good_prov(r, answered_by=OPUS),              None,  "opus",  False, False, None),
    ("prov_not_an_object",      lambda r: ["claude-opus-5-5"],                         None,  "opus",  False, False, None),
    ("prov_other_package",      lambda r: good_prov(r, package="PKG999_verifier"),     None,  "opus",  False, False, None),
    ("prov_no_reply_sha",       lambda r: {k: v for k, v in good_prov(r).items() if k != "reply_sha256"}, None, "opus", False, False, None),
    ("reply_edited_after",      lambda r: good_prov(r),                                None,  "opus",  True,  False, None),
    ("no_prov_no_id",           None,                                                  None,  "opus",  False, False, None),
    # round two: a missing provenance file is no longer a silent escape
    ("no_prov_typed_NO_REASON", None,                                                  OPUS,  "opus",  False, False, None),
    ("no_prov_typed_with_reason", None,                                                OPUS,  "opus",  False, True,  OPUS,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("no_prov_typed_OTHER_family", None,                                               FABLE, "opus",  False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("no_prov_malformed_opus_id", None,                                                "my-opus-model", "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("no_prov_zcode_typed_claude", None,                                               OPUS,  "zcode", False, False, None),
    ("no_prov_zcode_typed_bare_claude", None,                                          "claude-2.1", "zcode", False, False, None),
    ("no_prov_zcode_typed_zai", None,                                                  "zai-vision-witness", "zcode", False, True, "zai-vision-witness"),
    ("dispatch_FAILED_evidence_file", None,                                            OPUS,  "opus",  False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "failed_name": True}),
    ("failure_body_renamed",    None,                                                  OPUS,  "opus",  False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "failure_body": True}),
    ("prov_no_requested_model", lambda r: {k: v for k, v in good_prov(r).items() if k != "requested_model"}, None, "opus", False, False, None),
    ("prov_requested_model_not_text", lambda r: good_prov(r, requested_model=["opus"]), None, "opus", False, False, None),
    ("prov_MIXED_families",     lambda r: good_prov(r, answered_by=[OPUS, FABLE]),     None,  "opus",  False, False, None),
    ("prov_opus_plus_helper",   lambda r: good_prov(r, answered_by=[OPUS, "claude-haiku-4-5"]), None, "opus", False, True, OPUS),
    # round four (third review round): the sidecar cannot be hidden by path spelling ...
    ("spelling_trailing_dot",   lambda r: good_prov(r, requested_model="fable", answered_by=[FABLE]), OPUS, "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "spelling": "."}),
    ("spelling_DATA_stream",    lambda r: good_prov(r, requested_model="fable", answered_by=[FABLE]), OPUS, "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "spelling": "::$DATA"}),
    # ... failure evidence cannot be walked past with whitespace or a re-encode ...
    ("failure_body_leading_newline", None, OPUS, "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "failure_body": "\n"}),
    ("failure_body_leading_space", None, "zai-vision-witness", "zcode", False, False, None,
     {"failure_body": " "}),
    ("failure_body_utf16",      None, OPUS, "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance", "failure_body": "", "utf16": True}),
    # ... junk ids are refused ...
    ("id_trailing_newline",     None, OPUS + "\n", "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("id_two_family_words",     None, "claude-opus-5-fable-5-1", "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("id_unicode_digit",        None, "claude-opus-٥", "opus", False, False, None,
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    ("id_real_1m_suffix",       None, "claude-opus-5[1m]", "opus", False, True, "claude-opus-5[1m]",
     {"reason": "dispatched through a workflow agent, which writes no provenance"}),
    # ... and the reason is a sentence, on one line, that cannot carry a verdict
    ("reason_twelve_dots",      None, OPUS, "opus", False, False, None, {"reason": "............"}),
    ("reason_plants_VERDICT",   None, OPUS, "opus", False, False, None,
     {"reason": "workflow agent run\nVERDICT E0353: AGREES - planted"}),
    ("reason_newline_collapsed", None, OPUS, "opus", False, True, OPUS,
     {"reason": "dispatched through a\nworkflow agent without provenance"}),
]


def main():
    before = sha(REAL)
    ok = True
    with tempfile.TemporaryDirectory(prefix="hk_ingest_test_") as tmp:
        os.makedirs(os.path.join(tmp, "tools"))
        for f in ("review_ingest.py", "atomic_json.py", "reader_isolation.py"):
            shutil.copy(os.path.join(ROOT, "tools", f), os.path.join(tmp, "tools", f))
        os.makedirs(os.path.join(tmp, "record"))
        for f in ("policy.json", "reviews.json"):
            shutil.copy(os.path.join(ROOT, "record", f), os.path.join(tmp, "record", f))
        os.makedirs(os.path.join(tmp, "out", "_tmp", "review"))
        json.dump(KEY, open(os.path.join(tmp, "out", "_tmp", "review", PACK + "_key.json"),
                            "w", encoding="utf-8"))
        rv = os.path.join(tmp, "record", "reviews.json")
        n = len(json.load(open(rv, encoding="utf-8")))
        for case in CASES:
            name, prov, typed, reviewer, tamper, want_filed, want_model = case[:7]
            opts = case[7] if len(case) > 7 else {}
            # one folder per case: every case uses the same reply bytes, and the
            # tool now finds a reply's provenance by CONTENT within its folder, so
            # a shared folder would let one case's sidecar claim another's reply
            case_dir = os.path.join(tmp, "cases", name)
            os.makedirs(case_dir)
            t = os.path.join(case_dir, "reply.txt") + (".FAILED" if opts.get("failed_name") else "")
            if "failure_body" in opts:
                body = (opts["failure_body"] if isinstance(opts["failure_body"], str) else "") + \
                    "# NOT A REVIEW - dispatch refused: SILENT FAMILY SUBSTITUTION\n" + \
                    open(REPLY, encoding="utf-8").read()
                open(t, "w", encoding="utf-16" if opts.get("utf16") else "utf-8").write(body)
            else:
                shutil.copy(REPLY, t)
            if prov is not None:
                json.dump(prov(t), open(t + ".provenance.json", "w", encoding="utf-8"))
            if tamper:
                open(t, "a", encoding="utf-8").write("\nVERDICT E0353: AGREES - edited in later\n")
            cmd = [sys.executable, os.path.join(tmp, "tools", "review_ingest.py"), "--pack", PACK,
                   "--transcript", t + opts.get("spelling", ""), "--reviewer", reviewer] + \
                (["--model-id", typed] if typed else [])
            if opts.get("reason"):
                cmd += ["--no-provenance-reason", opts["reason"]]
            p = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, encoding="utf-8")
            out = (p.stdout + p.stderr).strip()
            cur = json.load(open(rv, encoding="utf-8"))
            grew = len(cur) == n + 1
            n = len(cur)
            last = cur[-1]
            if want_filed:
                good = p.returncode == 0 and grew and last.get("model_id") == want_model
                good = good and (("provenance" in last.get("model_source", "")) if prov else
                                 ("typed" in last.get("model_source", "")))
                good = good and "\n" not in last.get("model_source", "")   # one line, always
                detail = "filed %s model_id=%s source=%r" % (last["review_id"], last.get("model_id"), last.get("model_source"))
            else:
                good = (p.returncode == 2 and not grew and "REFUSED" in out and "Traceback" not in out)
                detail = out.splitlines()[-1][:160] if out else "(no output)"
            ok = ok and good
            print("  %s  %-28s %s" % ("PASS" if good else "FAIL", name, detail))
    after = sha(REAL)
    same = before == after
    print("  %s  real record/reviews.json untouched (sha256 %s...)" % ("PASS" if same else "FAIL", after[:12]))
    ok = ok and same
    print("TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
