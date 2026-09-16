# ORDER FROM DEREK - 16 SEP 2026 - QWEN CHEAP READER LANE

Read this whole file, then execute it in order. This is my decision and my
word as owner, recorded here because a terminal paste mangles long blocks.

## FIRST, before anything below
If cowork-fable has credits right now, dispatch the pending step-1 fable
run r0485_20260914_194609 (still pending on the same band and images, no
re-ask needed), collect both votes, and if the families agree, register
the reading and close the slot. If fable is still credit-blocked, report
that and continue to the work below.

## THE ORDER (5 parts)

1. A DeepInfra lane is live: DEEPINFRA_API_KEY is in secrets.env
   (gitignored, byte-verified). Model verified working minutes ago:
   Qwen/Qwen3-VL-235B-A22B-Instruct, OpenAI-compatible, base
   https://api.deepinfra.com/v1/openai, Bearer auth. Balance $10.00
   prepaid; DeepInfra enforces a $25/month usage cap on the account.

2. Read scratch/prep_de/qwen_tryout_16sep_scorecard.md and the metrics
   journal beside it (qwen_tryout_16sep_journal_metrics.jsonl). Summary:
   control cards 8/12 engine-agree (7/12 exact); hard German parish
   bands, clean subset n=9: 5/9 agree, char-sim 0.745, with real
   letter-level misreads on Kurrent. Samples are small - DIRECTIONAL
   only. The scorecard is sanitized: no step-1/2 band text, safe for any
   session including re-ask designers.

3. THE RULE I AM ORDERING: Qwen is a fenced yard. It may DRAFT anything,
   and may take the second-vote seat on easy material (American print,
   censuses, certificates, clear hands). Hard German Kurrent
   certification still requires cowork-fable - always. Qwen is never a
   silent substitute and never a sole certifier.

4. Build it the harness way: tools/ow_reader.py adapter, hardcoded
   prompt constants (seed prose is in the scorecard file), mirroring
   reader_isolation's protocol - controls first, FINAL CONTROLS line,
   [?] markers - provenance json beside every saved reply, a substitution
   guard confirming the answering model id is the Qwen id (same principle
   as 22.18(2)), and insufficient-balance / API-error signatures in the
   refusal set: a dry or erroring lane must REFUSE AND REPORT, never save
   an error body as a reading. Journal every call with model id + cost to
   scratch/ow_jobs.jsonl; hard daily USD cap in env (like TK_CREDIT_CAP;
   default $1/day). Measured costs: word cards about $0.0001 each, entry
   bands about $0.0005 to $0.0025 each.

5. Before the policy trusts it: re-run calibration through the project's
   own certify machinery, control cards only. The tryout is evidence,
   not the trust gate. Until the policy.json edit lands, the standing
   instruction stands: if fable hits credit limits, report and stop -
   do not substitute.
