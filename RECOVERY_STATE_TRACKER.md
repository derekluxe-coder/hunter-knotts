# RECOVERY_STATE_TRACKER.md — audit swap disk

Session: 2026-09-14 (Fable 5.1, anthropic-direct routing). Rehydrate from this
file after any compaction. Never write record/ this session (night_owner ACTIVE
at 02:43 — another session touched record/ 21 min before start).

## 0. Session constraints in force
- night_owner: ACTIVE at start -> record/ read-only for this session; no Chrome /
  research browser use; no runner job drops.
- Guard rules: explicit-path git add only; no names/dates in commit subjects;
  PostToolUse checkpoint hook auto-commits selected paths after tool calls.
- Linters: none installed at start (no pyflakes/ruff/mypy). Installing ruff +
  pyflakes into .claude/venv (gitignored, rebuildable).

## 1. What the three "projects" actually are (measured, not assumed)

### 1a. C:\Users\derek\hunter-knotts  (git repo, main, origin derekluxe-coder/hunter-knotts)
- 15,135 tracked files. Breakdown: scratch 7,218 | tools 6,248 | deploy 1,036 |
  snap 478 | rules 46 | record 37 | .claude 12 | dna 8 | root ~30.
- tools/venv/ is COMMITTED: 6,199 tracked third-party files (dist-info, .pyd,
  .exe, .pyi). Pre-commit config calls tools/ a "vendored toolkit" -> deliberate,
  but it is a Python venv checked into git.
- Hand-written code = 106 .py files:
  - .claude/hooks/ (10): armed-check, checkpoint, corrections-gate,
    pin_reinject, pre-tool-guard (44 KB), progress-gate (v1, still on disk),
    progress_gate_v2, session-baseline, stop-gate, subagent_log.
  - root (25): arith audit bootstrap build(27K) completion crop generate(43K)
    glyph harvest htr integrity(40K) look netlify no_guess_audit ocrcheck
    publish(61K) rules_gate sweep tworead verify verify_all view.
  - rules/checks/ (11 check_*.py) + rules_gate.py + rules/fixtures.
  - tools/ (39 .py) + night_run.bat, night_probe.ps1, register_night_task.ps1,
    set_night_hour.ps1, START_RESEARCH_BROWSER_CLEAN.cmd, vault_services.json,
    LOGIN_ONCE.md, reading_engine.py.bak_prepad, launch_guard.patched.py,
    tools/git-hooks/.
  - deploy/main/record/*.py (12) and deploy/share/record/*.py (12): COPIES of
    root scripts published with the site. Duplication to verify (identical?).
- scratch/: 335 .py files (experiments, capture scripts, per-run folders
  n2..n11, rt18..rt26, prep_de, vision_test). Mostly one-off.
- No requirements.txt / pyproject / pytest. Tests: tools/launch_guard_selftest.py,
  tools/server_selftest.py only. scratch/lock_test.py, scratch/n5/test_pad.py.
- Build/deploy: publish.py (READY/--deploy/--verify-live) -> netlify.py ->
  Netlify; build_ledger.py; deploy/{main,share}/ static site (index.html,
  database.html, media/, mediacat/, record/ copies).
- Hook harness: .claude/settings.json (SessionStart x3, UserPromptSubmit,
  PreToolUse guard, PostToolUse checkpoint, SubagentStop, Stop x3).
  .claude/venv = pre-commit venv (pre_commit 4.6.2). Pre-commit NOT installed
  into .git/hooks (infra debt #27).
- Visual assets: Claude outputs/*.png (3 document crops), deploy/ 934 site
  images, scratch/snap ~5,200 document captures (data, not UI mockups).
- Open infra debts on file: scratch/INFRASTRUCTURE_DEBTS.md #25-#31, #34, #35.

### 1b. C:\Users\derek\.zcode  (ZCode CLI home dir — NOT a codebase)
- 1,566 files. cli/ (config.json + 2 .bak, agents 159, artifacts 702, exec 265
  bash-startup/shell-snapshot .sh, plugins cache 486 = official ZCode plugins
  third-party code, rollout 78, log 7, db 3), v2/ (desktop app state: config,
  credentials.json, telemetry, sqlite task index, crash dumps, logs 14),
  sessions/ (ftdna_cookies.txt, gedmatch_cookies.txt), tk_session.json,
  tk_tokens.json (Transkribus tokens used by hunter-knotts tools/tk_broker.py),
  tmp/paste-attachments, workspace/default/disc.json.
- No Derek-authored code. Auditable: cli/config.json (routing/MCP), secrets
  posture (plaintext tokens/cookies), cross-references from hunter-knotts.
- Secrets are NOT to be read out, extracted, or transmitted.

### 1c. C:\Users\derek\.claude\projects  (Claude Code transcript store — NOT a codebase)
- 387 session dirs, 599 .jsonl transcripts, 225 other files (subagent
  .meta.json, persisted workflow scripts .js, workflow .json).
- memory/ dirs: C--Users-derek (MEMORY.md + 20 files), C--Users-derek-hunter-knotts,
  three Temp-dir memory dirs (blind-reader temp cwd artefacts), C--WINDOWS-system32
  (a session launched with cwd=system32 — check night task cwd).
- Auditable: memory index integrity, stale/wrong memories, orphan dirs.

## 1d. Measured baseline before any edit (02:50)
- py_compile: 441 hand-written .py files (core + scratch + deploy copies): 0 failures.
- deploy/{main,share}/record/*.py: 12 files each, byte-identical to root copies
  (publish step copies them; not drift, but a 3x duplication to manage).
- ruff (F,E9,B,UP,SIM,PLR,C4,RET,ARG) on core (excl. scratch/venv/deploy): 605.
  Real-bug classes: F821 htr.py:141 undefined name `said`; PLR0124
  .claude/hooks/checkpoint.py:264 `p == p`; RET503 progress_gate_v2.py:130,
  bootstrap.py:50, harvest.py:33; F841 x4; B904 x3; B007 x5; ARG001 x6;
  F401 x25 unused imports; F541 x14 (10 in tools/certify.py).
- pyflakes: 45 lines core, 121 lines scratch.
- Lock .claude/scheduled_tasks.lock: held by session 035a12f9 pid 17064 -
  claude.exe pid 17064 IS ALIVE (tasklist). Not stale at 02:50. pid 12368 gone.
- Windows Task Scheduler: NO HK-Night task registered. Night shift exists only
  as the in-app cron 48fc75ea (fires only while a Claude Code window is open).
- ZCode desktop (v2/tasks-index.sqlite, read-only query): 3 automations, all
  model GLM-5.3, mode yolo, workspace_path = C:/Users/derek/Downloads/
  hunter-knotts-toolkit (a NON-git snapshot with README-OLD-COPY-DO-NOT-USE.txt):
  (1) "Oct 1 Transkribus spend-down" enabled/active next 2026-10-01 09:00 -
      prompt targets C:/Users/derek/hunter-knotts; would spend Transkribus
      credits outside tk_broker -> violates never-rule 8 and "ZCode never on a
      timer". (2) "Every 2 days Transkribus credit watchdog" enabled/active
      recurring, next 2026-09-14 09:00 local, read-only prompt but GLM on a
      timer over the project. (3) 13 Sep reminder, completed/disabled.
  policy.json already ordered (1) deleted via ZCode UI; never done. Editing
  the app's live sqlite is not safe from here -> Derek action, flagged.
- .zcode/cli/config.json embeds TRANSKRIBUS_PASSWORD in plaintext in the
  reading-server MCP env block (value NOT extracted). .zcode/sessions/ holds
  ftdna/gedmatch cookies in plaintext. Posture finding only.
- .zcode refs from hunter-knotts code: tools/mcp_doctor.py, tools/reading_server.py,
  tools/sessions_check.py (to map in Phase 1).
- .claude/projects: hunter-knotts memory dir EMPTY (no MEMORY.md). C--Users-derek
  MEMORY.md has 20 entries, mostly RunPod/FaceFusion history (decommissioned).
  Temp-dir memory dirs are empty artefacts of blind-reader temp cwds.
  C--WINDOWS-system32 memory is from April (Ancestry MCP test), unrelated.
- .git/hooks: only commit-msg installed (from tools/git-hooks). pre-commit
  framework NOT installed (debt #27 confirmed).
- Repo weight: .git = 2.3 GB. Largest tracked: tools/venv cv2.pyd 86 MB,
  scratch/mcmarr_am.pdf 43 MB + mcmarr_mz.pdf 39 MB, opencv ffmpeg dll 31 MB,
  dna/ftdna/matches_20260904.json 22 MB, openblas dll 20 MB,
  dna/23andme/genome_Derek_Hunter_v4_Full_*.txt 15 MB (RAW PERSONAL GENOME in
  the repo; private GitHub remote - privacy exposure to flag), tessdata 11 MB.
  pre-commit large-file cap (10 MB) excludes all those dirs, so it never fires.
- NEXT_SESSION.md: 852 lines (rule: ~400). 8 NEXT_SESSION_*.bak tracked at root.
  NEXT_SESSION_ARCHIVE/ has 3 files (175 KB session log). No __pycache__ tracked.
- NEVER-RULE 8 EXPOSURE (measured 03:27): no code anywhere implements an
  "ink-profile check" (grep over tools/, hooks, root, rules, policy.json: only
  prose in CLAUDE.md/PIN/NEXT_SESSION). tools/tk_broker.py (the sanctioned
  path) has no such check. tools/reading_server.py exposes transkribus_read
  (synchronous, credit-spending, no journal, no cap) plus browser_* tools as
  an MCP server that .zcode/cli/config.json registers for ZCode/GLM. ZCode
  logs show GLM-5.3 invoking mcp__reading-server__transkribus_read (tool
  timed out at 60 s; upload/credit outcome unknown). ZCode log tool-call
  counts (all on 2026-09-10): transkribus_read 8 (2 timeouts), crop_region 46,
  kws_search 40, browser_navigate 8, browser_read 8, browser_evaluate 2,
  ensure_logged_in 2 - i.e. GLM drove the research browser and the HTR path
  through this MCP server. The server is still registered in
  .zcode/cli/config.json today. scratch/tk_results holds
  382 page.xml results; only 23 appear in the broker journal
  scratch/tk_jobs.jsonl (24 entries) - 359 results were produced by the
  unjournaled sync path (scratch/tk_pipeline.py / tk_read.py / reading_server).
- Phase 1-2 workflow launched 02:55: run id wf_88235000-0b1 (24 map readers,
  7 finders, 2 refuters/finding, critic). Script persisted under
  .claude/projects/C--Users-derek-hunter-knotts/b2496894-.../workflows/scripts/.

- 03:35-06:30 workflow run 1 died: the account session limit was hit mid-
  verification; 947 agent slots were consumed by limit errors and the 1000
  agent cap tripped. 21/22 map readers completed and are cached (608 raw
  findings: 280 bugs, 328 slop; zcode-home reader lost). Per-finding
  verification (2 agents each = 1216) was over the cap by design - my error.
- 06:35 relaunch (same run id, cached maps): verification batched per file
  (<=10 findings/agent, both lenses in one agent), a halt guard stops new
  launches after the first null result, CRLF normalized in the script file.

## 2. Dependency map
See Appendix A at the END of this file (207 KB, per-subsystem purpose /
entrypoints / internal + external deps / reads / writes / executed checks).
Rehydration after compaction: read sections 0-7 first; open Appendix A only
for the subsystem being repaired.

## 3. Identified bugs / broken execution  (Phase 1-2, VERIFIED)
Workflow wf_88235000-0b1: 22 readers; 636 raw items -> 608 deduped; 506 confirmed by adversarial verification (230 bugs, 276 slop), 30 refuted, 72 unverified (zcode-home 19, docs-transkribus-netlify 28, claude-projects 12, visual-assets 11, docs-claude-hooks 2) - re-verification relaunched 14:35. Cross-cutting finders not yet run (relaunched).
Confirmed bugs by severity: {'critical': 4, 'high': 35, 'medium': 109, 'low': 82}

### 3a. Critical + high (full detail)
- [critical] scratch/german_batch9.py:61 (map:scratch-root-A)
  All nine german_batch scripts call scratch/tk_pipeline.read_image — the synchronous upload/run/wait Transkribus path — with no ink-profile check and no journal, which never-rule 8 forbids (use tools/tk_broker.py, never the sync path).
  evidence: german_batch9.py:61: xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')
scratch/tk_pipeline.py:136-137 docstring: "Upload an image, run the chosen model (default: Kurrent specialist), wait, return (xml_text, [lines])."
tools/tk_broker.py:3: "Why: the sync MCP path polls with a 60 s 
  fails: Dormant but runnable: anyone re-running e.g. german_batch9.py 'to complete the death index' (its own docstring's framing, and RE_MINT_TOKEN.md still names it) spends up to 17 credits synchronously, unjournaled, with only the size-based skip (german_batch7/8 skip on <100000 bytes, which tk_pipeline's
  fix: Archive german_batch.py..german_batch9.py (their outputs already sit in scratch/tk_results/ and scratch/german_batch.log), or rewrite as a single WORK-list driver that submits through tools/tk_broker.py. Same applies to the identical logic in the family; see slop.
  verdict: REPRODUCE: scratch/german_batch9.py:61 reads exactly `xml, lines = tk_pipeline.read_image(path, title=f'{vol}_{lbl}.jpg')`. tk_pipeline.read_image (scratch/tk_pipeline.py:135-200) uploads, registers with recognitionStartParameters, then blocks in `fo
- [critical (dormant since 4 Sep; predates rule 8; runnable today)] scratch/tk_bband.py:9 (map:scratch-root-B)
  Spends Transkribus credits through the synchronous read_image path with no ink-profile check and no broker/journal - the exact thing never-rule 8 forbids.
  evidence: xml, lines = tk.read_image(f'scratch/matricula/{fr}.jpg', title=fr)
  fails: Anyone running `python scratch/tk_bband.py` uploads 4 frames and starts 4 HTR jobs immediately (about 4 credits), bypassing tools/tk_broker.py's credit cap and journal; no record of the spend lands in scratch/tk_jobs.jsonl.
  fix: Delete the file (its outputs already exist in scratch/tk_results) or rewrite as `tools/tk_broker.py submit` calls; same treatment for the sync CLI in tk_pipeline.py:215-220.
  verdict: LENS 1 reproduced: scratch/tk_bband.py line 9 is exactly `xml, lines = tk.read_image(f'scratch/matricula/{fr}.jpg', title=fr)` inside a 4-frame loop (line 6), wrapped in `except Exception as e: print(fr, 'FAILED', ...)` (lines 14-15). tk_pipeline.rea
- [critical] tools/night_probe.ps1:30 (map:night-shift)
  Start-Process -FilePath 'claude' resolves to the extensionless npm sh shim (first on PATH), which CreateProcess cannot execute; the probe fails to launch every night (rc 125) and the shift is skipped.
  evidence: night_probe.ps1:30 `$p = Start-Process -FilePath 'claude' \`` ... night_Mon 09-14-2026.log: `permission probe exited rc=125` / `LAUNCH FAILED: This command cannot be run due to the error: %1 is not a valid Win32 application.` `where claude` -> C:\Users\derek\AppData\Roaming\npm\claude (extensionless
  fails: Every HK-Night fire: preflight OK, owner QUIET, probe LAUNCH FAILED -> 'PERMISSION PROBE FAILED ... Shift skipped', BLOCKERS.txt grows, no record work. Proven live 14 Sep 01:03. The bat's own `claude -p` on line 107 works because cmd.exe applies PATHEXT and picks claude.cmd; PowerShell's Start-Proce
  fix: Resolve the real launcher: `$exe = (Get-Command claude.cmd -ErrorAction Stop).Source` (or the underlying node_modules\@anthropic-ai\claude-code\bin\claude.exe) and pass that to -FilePath; or launch `cmd.exe /c claude ...`. Then prove it with a live `claude --version` through the same wrapper in an a
  verdict: REPRODUCED: tools/night_probe.ps1:30 is exactly `$p = Start-Process -FilePath 'claude' \``. Live log scratch/night/night_Mon 09-14-2026.log: `permission probe exited rc=125` then `LAUNCH FAILED: This command cannot be run due to the error: %1 is not 
- [critical] tools/reading_server.py:159 (map:tools-reading)
  transkribus_read is a synchronous credit-spending HTR path with no ink-profile check, no journal and no credit cap, exposed as an MCP tool to ZCode sessions - the exact path never-rule 8 forbids ("use tools\tk_broker.py ... never the sync path").
  evidence: L159: `def transkribus_read(path: str, title: str = "", model_id: int = 579509) -> dict:`  L169: `xml, lines = _quiet(read_image, path, title=title or None, model=model)`  (reading_server is registered in ~/.zcode/cli/config.json: grep -c reading_server -> 1; tk_broker.py:21 is the capped path)
  fails: A ZCode/GLM session (infra-only lane) calls transkribus_read on a full page: one Transkribus credit is spent immediately, outside tk_broker's TK_CREDIT_CAP rolling-24h journal and without the ink-profile gate; repeat calls drain credits with nothing on the ledger.
  fix: Delete the tool, or make it delegate to tk_broker's submit (async, journaled, capped) and refuse unless the ink-profile check has passed; at minimum return a REFUSED dict pointing at tk_broker.
  verdict: Reproduced: tools/reading_server.py:159 `def transkribus_read(path: str, title: str = "", model_id: int = 579509) -> dict:` and L169 `xml, lines = _quiet(read_image, path, title=title or None, model=model)`; scratch/tk_pipeline.py:135-136 read_image 
- [high] .claude/hooks/pre-tool-guard.py:558 (map:hooks-guard)
  A quoted executable path followed by any flag containing the letter r (--version, --report, --porcelain, -r) is denied as a 'spliced/substituted command word', but only when an unrelated suspect word (env, find, timeout, a heredoc `<<` ...) appears anywhere else in the command - non-local, surprising denials of ordinary commands in the exact invocation style settings.json itself uses.
  evidence: line 72-73 `SPLICED_CMD_RECURSIVE = re.compile(r"^\s*[\w.\\/:-]*[`'\"$][^|;&]*\s-{1,2}[a-zA-Z]*r[a-zA-Z]*\b", re.IGNORECASE)` ; line 549 `if first_tok and first_tok[0] in "'\"" and first_tok.count(first_tok[0]) < 2:` (a fully quoted token has count 2 and is NOT skipped) ; line 492 `if not _SUSPECT_T
  fails: Measured: `"C:/Users/derek/AppData/Local/Programs/Python/Python310/python.exe" --version` -> ALLOW alone; `echo env; "C:/.../python.exe" --version` -> DENY; `"C:/.../python.exe" tools/x.py --report <<'EOF' ... EOF` -> DENY; `find tools -name x.py; "C:/.../python.exe" --version` -> DENY. My own audit
  fix: In the 544-559 loop, treat a first token that is a complete quoted string (same quote at both ends, count == 2, no glue characters strictly inside a word) as a plain command word and skip SPLICED_CMD_RECURSIVE; better, detect splicing by comparing splice_normalize(token) != token instead of 'starts 
  verdict: Reproduced all four measurements: quoted python.exe --version alone ALLOW; with `echo env;`, with `--report <<'EOF'`, and after `find tools -name x.py;` -> DENY 'spliced/substituted command word with recursive flags'. Cause is exactly as cited: line 
- [high] .claude/hooks/progress_gate_v2.py:130 (map:hooks-gates)
  The 'fails closed on ANY internal error' contract is false: main() has no outer exception handler, so any unexpected exception exits 1, which the engine treats as a NON-blocking error and the stop proceeds.
  evidence: Docstring 16-17: `* unparsable stdin, unreadable ledger, or ANY internal error BLOCKS` — but `def main() -> int:` (130) only wraps the stdin parse in try (133-139); everything after 141 runs bare.
  fails: git hangs on a shared index.lock -> `sh()` (95-98, timeout=60) raises subprocess.TimeoutExpired at 111; or a hand-edited ledger movement lacks 'slot' -> KeyError at 212; or ts_epoch is null -> TypeError at 127; or a baseline 'ts' in another format -> ValueError at 202. Traceback, exit 1, engine show
  fix: Wrap main()'s body after the --selftest check in `try: ... except SystemExit: raise; except Exception as e: block(f'progress_gate_v2 internal error {e!r} — refusing to stop (fail closed)')`. Add a selftest that injects a raising movements_since and asserts exit 2.
  verdict: Reproduced. progress_gate_v2.py:16 promises 'ANY internal error BLOCKS' but main() (130) wraps only the stdin parse (133-139); lines 141-224 run bare. Claude Code treats exit 2 as blocking and any other non-zero as non-blocking, so an uncaught traceb
- [high] .claude/hooks/progress_gate_v2.py:161 (map:hooks-gates)
  The stop_hook_active branch ignores queue-ledger movements although its own block message offers 'close a slot' as the remedy; a session that did the right thing is blocked on retry and told to do what it already did.
  evidence: 161-176: only `breakglass_fresh()` (167) and the report file (170) are checked before `block("... Either close a slot via tools/queue_ledger.py, file the session report, or write a reason into .claude/BREAK_GLASS ...")` (172-176); `movements_since` is only called at 206.
  fails: Record session closes a slot via tools/queue_ledger.py; turn end: v2 allows at 211 ('1 ledger movement'), corrections-gate blocks. Session updates NEXT_SESSION.md, stops again with stop_hook_active=true -> v2 blocks at 172 demanding proof that already exists. Only BREAK_GLASS or a report gets it out
  fix: Delete the special branch (161-176). The v2.1 intent ('no free pass after a forced continuation') is fully served by simply not returning 0 on stop_hook_active and letting the ordinary checks (report, movements, BREAK_GLASS) run.
  verdict: Reproduced. Lines 161-176 check only breakglass_fresh() (167) and the report file (170) before blocking with a message that names 'close a slot via tools/queue_ledger.py' as a remedy (174); movements_since is only reached at 206, after the branch. Tr
- [high] .claude/hooks/progress_gate_v2.py:179 (map:hooks-gates)
  BREAK_GLASS is consumed (unlinked) by v2 on a Stop attempt that another Stop hook vetoes in the same event; the retry then finds no note and blocks, so one note buys zero stops.
  evidence: 178-180: `if breakglass_fresh():\n        audit_breakglass(payload)\n        return allow(...)`; audit_breakglass 84: `BREAK.unlink()`. Three Stop hooks run as independent processes; v2 cannot see that corrections-gate or stop-gate blocked the same stop.
  fails: Record session (record/ dirty, ledger has 0 movements — the live state) writes BREAK_GLASS, ends turn: v2 consumes+allows, corrections-gate blocks (NEXT_SESSION.md older than Derek's last message). Session absorbs the correction, stops again with stop_hook_active=true -> 167 no note, 170 no report -
  fix: Do not consume at Stop. Consume at the next SessionStart/UserPromptSubmit (pin_reinject already sweeps there): a new prompt proves the granted stop actually happened; the 12 h TTL covers killed sessions. Alternatively, in the stop_hook_active branch accept a consumption logged for this session_id wi
  verdict: Reproduced. settings.json registers three parallel Stop hooks (stop-gate, progress_gate_v2, corrections-gate). v2:178-180 calls audit_breakglass() which unlinks at 84 before v2 can know the outcome of the other two. corrections-gate.py:124 and stop-g
- [high] .claude/scheduled_tasks.json:5 (map:night-shift)
  Two schedulers target the same minute (in-app cron 48fc75ea '3 1 * * *' and HK-Night 01:03); night_owner.py cannot see a freshly launched `claude -p` shift that has not yet touched record/, so both can pass QUIET and write record/ concurrently — never-rule 5 exposure. Latent now (HK-Night unregistered) but re-armed the moment the documented task is re-registered.
  evidence: scheduled_tasks.json:5 `"cron": "3 1 * * *",` ; register_night_task.ps1:10 `$trigger = New-ScheduledTaskTrigger -Daily -At 1:03am` ; night_owner.py signals are only runner.log / out/jobs / engine folders / record mtimes (lines 39-103). 14 Sep: bat fired 01:03:02, cron lastFiredAt = 2026-09-14 01:33.
  fails: HK-Night is re-registered (NEXT_SESSION.md:210 still describes it as live). At 01:03 the bat's shift starts a 200-turn session; a Claude Code window left open fires 48fc75ea at 01:03-01:33; its night_owner check sees no runner job, no engine folder and no record/ mtime yet -> QUIET -> two Opus sessi
  fix: Delete the in-app cron (scratch/prep_de/TRACEABILITY.md:59 already calls it superseded) or move it to a different hour; and have night_run.bat write a `scratch/night/RUNNING_<pid>` marker on start / remove on exit that night_owner.py treats as ACTIVE, so the one-writer rule sees the headless shift f
  verdict: Reproduced. .claude/scheduled_tasks.json:5 `"cron": "3 1 * * *"` and tools/register_night_task.ps1:10 `-Daily -At 1:03am` target the same minute. tools/night_owner.py lines 39-103 only look at out/runner.log, out/jobs/*.cmd, scratch/vision_test/engin
- [high] arith.py:118 (map:ocr-image)
  A lifespan over 110 years is reported as 'plausible' and counted under VERIFIED BY ARITHMETIC whenever the quote also mentions a later document; the later-document exemption falls through into the CHECKED branch instead of skipping the check.
  evidence: if span > 110 and not _later_doc:
    BROKEN.append(...)
elif span > 0:
    CHECKED.append(f"{eid} {who}: {min(ys)}–{max(ys)} = {span} years, plausible")
  fails: Live run today: E0144 (death; quote years 1833, 1923, 1949; contains 'certificate') printed 'E0144 Ellen Montgomery: 1833-1949 = 116 years, plausible' and is one of the 22 'VERIFIED BY ARITHMETIC' that publish.py relays. A genuinely broken 116-year reading in any quote that mentions a certificate/re
  fix: Make the exemption exclusive: `if _later_doc: pass  # cannot isolate the lifespan` / `elif span > 110: BROKEN...` / `elif span > 0: CHECKED...`; or compute the span only over years appearing before the later-document word. Expect VERIFIED to drop from 22 to 21.
  verdict: Reproduced by running `python arith.py` (read-only): output contains 'E0144 Ellen Montgomery: 1833–1949 = 116 years, plausible' under VERIFIED BY ARITHMETIC (22). record/events.json E0144 quote is "Della's mother by the 1949 certificate ... Born Jay 
- [high] bootstrap.py:41 (map:generate-completion)
  bootstrap.py requires 19 scripts from <site>/record/ but publish.py only ever publishes 11 of them, so the documented cold start cannot complete: 8 downloads 404, land in `problems`, and step [5] exits 1.
  evidence: bootstrap.py:41-43: `SCRIPTS = ["build.py", ..., "look.py", "crop.py", "sweep.py", "ocrcheck.py", "htr.py", "glyph.py", "arith.py", "tworead.py", "netlify.py", "view.py"]`  publish.py:186 syncs only: `for f in ("build.py", "verify.py", "publish.py", "bootstrap.py", "integrity.py", "netlify.py", "vie
  fails: Measured: deploy/main/record/ (what the live site serves) lacks look.py, crop.py, sweep.py, ocrcheck.py, htr.py, glyph.py, arith.py, tworead.py. A new session following the docstring (`curl .../record/bootstrap.py; python3 bootstrap.py`) gets HTTPError 404 for each, save() appends 8 problems, [5] ad
  fix: Make one list the source of truth: have publish.py:186 iterate bootstrap.SCRIPTS (import it or read it) so anything bootstrap needs is published; add 03158/03159 to ARCHIVES (or glob `matricula_*_frames.json` from a published manifest). Add a publish-time check that every name in bootstrap.SCRIPTS e
  verdict: Reproduced. bootstrap.py:41-43 SCRIPTS lists 19 names including look.py, crop.py, sweep.py, ocrcheck.py, htr.py, glyph.py, arith.py, tworead.py; publish.py:186 tuple publishes 12 names (not 11 as the finding says: build, verify, publish, bootstrap, i
- [high] build.py:68 (map:build-integrity)
  `_check_idmap_stability` compares the in-memory idmap against a snapshot of itself taken in the same process; the only mutations between snapshot and check are additive, so none of its four refusals can ever trigger — the reset-idmap scenario the comment says is fixed passes silently.
  evidence: build.py:63 `_prev_by_ahn = dict(idmap.get("by_ahn", {}))` (snapshot of the dict loaded at :52) ; build.py:70 `if now_count < _prev_count:` ; the only writers are :90 `idmap["by_ahn"][k] = f"P{idmap['next']:04d}"; idmap["next"] += 1` and :102 (same for by_label) — keys are only ever added, never cha
  fails: record/idmap.json is reset to `{"next":1,"by_ahn":{},"by_label":{}}` or deleted (e.g. a bad restore, or a fresh clone before bootstrap): _prev_count=0, every P-number is re-minted in sort order onto whatever persons.json now contains, all four checks pass, the new map is saved atomically, and every 
  fix: Compare against an external reference: `git show HEAD:record/idmap.json` (or deploy/main/record/persons_joined.json ids) loaded BEFORE minting; refuse if the on-disk idmap has fewer entries than the reference, if any (ahn->id) or (label->id) pair differs, or if idmap.json is absent while a previous 
  verdict: Reproduced. build.py:52 loads idmap, :63-66 snapshot it in the same process, :68-85 compare the live dict to that snapshot. The only mutators between snapshot and check are :90 and :102, both `if k not in ...: idmap[...][k] = f"P{idmap['next']:04d}";
- [high] build.py:377 (map:deploy-site)
  Gallery and card-thumbnail links use the source `id` as href; two on_server sources have pseudo-URL ids (`ancestry:`/`fs:`) and a `superseded_by` image, so both public sites carry two dead gallery links and two duplicate tiles that no gate detects.
  evidence: build.py:377 `f'<figure class="ev"><a href="{esc(s_["id"])}" target="_blank" rel="noopener">'` (same at build.py:332 `href="{esc(sid)}"` and generate.py:761 `items.append(f'<a href="{esc(s_["id"])}"`). record: `{'id': 'ancestry:60716-harry-stephens-1957-death', 'image': 'media/305_Stephens_Harry_195
  fails: On dmhtree.netlify.app/database.html (L58) and index.html (L169, both sites) a reader clicks the Harry Stephens 1957 death-certificate tile or the 1855 Walker–Murphy marriage tile: the browser is sent to `ancestry:60716-harry-stephens-1957-death`, an unknown scheme, and nothing opens. The same thumb
  fix: In build.py:332/377 and generate.py:761 use `href = s_.get('image') or s_['id']`; additionally skip sources with `superseded_by` from the gallery (they are index entries replaced by a captured image) or set their on_server=False in the record; extend publish.py:873 to test every href/src that is not
  verdict: Reproduced. build.py:377 `<a href="{esc(s_["id"])}"` and :332 `href="{esc(sid)}"` (generate.py:761 same). record/sources.json has exactly two on_server=True entries whose id is a pseudo-URL and which carry superseded_by pointing at an on_server media
- [high] completion.py:99 (map:generate-completion)
  negative_logged() credits a person with an explicit NEGATIVE search on substring hits of common words and given names ('will' in 'william', 'land' in 'england', given name 'may' as the English word), so record/completion.json under-reports NEVER LOOKED AT on the live site.
  evidence: line 99: `"probate_or_land": ["probate", "will", "deed", "land"]}.get(item, [item])`  line 101-103: `if surname and surname in e and given and given in e:` / `if any(w in e for w in words):` / `return True`
  fails: Measured: 10 non-living people (ahn 8 Eldo Kern Hunter, 9, 11, 22, 23, 34, 44, 94, 95, and Harry N. Stephens) are credited a negative probate_or_land search solely because an entry contains 'william'/'england' (e.g. ahn 8 matches on "...among them william and the newly rec..."). ahn 11 'May Philomen
  fix: Match negatives structurally: negatives entries carry `ahn`, `person_id`, `name` -- match on `n.get('ahn') in p['ahn'] or n.get('person_id') == p['id']`, fall back to whole-word regex on `name` only (`\b` boundaries), and match item words with `\b` boundaries (`\bwill\b`, `\bland\b`); drop the given
  verdict: Reproduced read-only (replicated negative_logged() logic in a python heredoc, no run of completion.py). Line 99 `"probate_or_land": ["probate", "will", "deed", "land"]}.get(item, [item])` and lines 101-103 `if surname and surname in e and given and g
- [high] deploy/share/index.html:111 (map:deploy-site)
  The share site's read-only redaction hides CSS selectors that do not exist in the page, so the drawer still shows a working edit form (name/years/tier/notes + Save/Revert/Reset) under a banner that says nothing can be edited.
  evidence: L111 `.addbtn,.editbtn,.savebtn,.delbtn,#addPerson,.drawer-edit,button.edit,button.save,button.add{display:none !important}` (grep: 0 occurrences of any of these in the page; also L110 `[contenteditable]{pointer-events:none !important}` — 0 contenteditable). Real controls: L639 `id="sv">Save</button
  fails: A relative opens dmhtree-share.netlify.app, taps a card: the drawer offers Display name / Years / Tier (`Derek's claim`) / Notes inputs and Save. Save mutates in-memory `S.edits`, redraws the card with the pencil mark and shows 'Saved'. Only persistence is stubbed (lost on reload), so the page contr
  fix: In snap/share/index.html (or better, generate the share variant from the single main shell in generate.py) replace L110-111 with rules for the real ids: `#sv,#rv,#dl,#resetall,#f_nm,#f_yr,#f_t,#f_nt,.btns,#d_body label{display:none!important}`; inject the storage stub before script 1 (so `load()` ne
  verdict: REPRODUCED. deploy/share/index.html L110-111 contain exactly `[contenteditable]{pointer-events:none !important}` and `.addbtn,.editbtn,.savebtn,.delbtn,#addPerson,.drawer-edit,button.edit,button.save,button.add{display:none !important}`; a grep for e
- [high] generate.py:115 (map:generate-completion)
  Parentage events are attributed to a person by a two-token substring match on the parent's name, so 'Named as parent' lines and CONFIRMED grades land on the wrong ancestor when two charted people share leading name tokens.
  evidence: line 114-115: `toks = [t.strip(",") for t in nm.split() if len(t) > 3 and t.lower() != "née"]` / `if toks and all(t in p["name"] for t in toks[:2]):`  line 227: `return bool(toks) and all(t in p["name"] for t in toks[:2])`
  fails: Measured against record/events.json and out/index_main.html: 14 parent-name strings match !=1 charted person. E0042 names parents ['Valentin Werb the elder', 'Kunigunda Ott'] for Joannes Georgius Werb; both ahn 328 'Valentin Werb the elder' AND ahn 164 'Valentin Werb' (his son, brother of Joannes Ge
  fix: Stop matching by name. Parentage events already carry `person_ahn`; derive the parents as ahn*2 and ahn*2+1 (`parent_ahns = {2*a, 2*a+1}` for the child's ahn) and attribute the event to `p` only when one of those ahns is in `p['ahn']`. For events with person_ahn None (collaterals) use an explicit `p
  verdict: Reproduced. generate.py:114-115 and :225-227 match parents by the first two >3-char tokens as substrings of p['name']. Ran the same match over record/events.json vs out/persons_joined.json: 14 parent strings match !=1 charted person (E0042/E0067 'Val
- [high] harvest.py:71 (map:generate-completion)
  harvest.py (a run-once migration still shipped, published and hard-required by publish.py:382) writes record/prose.json keyed by person id, while generate.py reads it keyed by ahn; re-running it destructively rewrites record/persons.json and record/prose.json into a shape the generator cannot consume.
  evidence: harvest.py:71: `prose_store[p["id"]] = prose`  harvest.py:79-80: `json.dump(prose_store, open(f"{REC}/prose.json", "w"), ...)` / `json.dump(persons, open(f"{REC}/persons.json", "w"), ...)`  generate.py:264: `legacy = prose.get(str(p["ahn"][0]), "") if p["ahn"] else ""`
  fails: Measured: record/prose.json has 98 keys, all numeric ahn strings ('1','2',...); persons ids are 'P0001'-style. Any session that runs `python harvest.py` (it is in the tool ledger, in bootstrap SCRIPTS, and served at /record/harvest.py) overwrites prose.json with 'P0001'-keyed prose and stamps every 
  fix: Either delete harvest.py from the live toolset (remove from publish.py:186/382 must-lists, bootstrap.SCRIPTS and the _tools ledger; move to an archive/ dir), or add a hard guard at the top of main(): refuse if record/prose.json exists and any key is numeric, and key prose_store by str(ahn) to match 
  verdict: Reproduced in-memory (no write): harvest.py:71 `prose_store[p["id"]] = prose` and :79 `json.dump(prose_store, open(f"{REC}/prose.json", "w"), ...)` would write 98 keys all of the form 'IC8E0CDDF33' (0 numeric, 0 unmatched) against the current snap/ma
- [high] publish.py:144 (map:publish)
  Eight JSON loads open files without encoding; the record contains byte 0x9d in every major file, so outside Claude Code (PYTHONUTF8 is set only in .claude/settings.json, unset at user/machine level) publish.py crashes at line 144 before any gate runs.
  evidence: 144: persons = json.load(open(f"{BUILD}/out/persons_joined.json"))
145: events = json.load(open(f"{BUILD}/record/events.json"))
146: sources = json.load(open(f"{BUILD}/record/sources.json"))
  fails: Derek (or any hook/shell without PYTHONUTF8=1) runs `python publish.py` per CLAUDE.md step 5 -> UnicodeDecodeError: 'charmap' codec can't decode byte 0x9d at offset 23405 of out/persons_joined.json (measured). Same for 480 prose.json, 677 conflicts.json, 910-911 conflicts/negatives. The 'PORTABILITY
  fix: Add encoding='utf-8' to every open() (one _load_json(*parts) helper), matching lines 243/255/263/767/981 which already do; optionally sys.stdout.reconfigure(encoding='utf-8') at top so fail() lines with non-ASCII names cannot raise on a cp1252 console.
  verdict: Measured: Python 3.10.6 (utf8_mode 0, cp1252 when PYTHONUTF8 unset); PYTHONUTF8 is set only in .claude/settings.json:4, unset at User and Machine level; `env -u PYTHONUTF8 python -c "json.load(open('out/persons_joined.json'))"` -> UnicodeDecodeError 
- [high] publish.py:155 (map:publish)
  Render step overwrites the git-tracked input snap/main/index.html with the share shell and restores it with no try/finally; a crash or kill during the share pass leaves the read-only-banner shell as the main shell, and nothing detects it afterwards.
  evidence: 153: shutil.copy(f"{SNAP}/main/index.html", os.path.join(TMP, "shell_main.html"))
155:     shutil.copy(os.path.join(TMP, f"shell_{site}.html"), f"{SNAP}/main/index.html")
159: shutil.copy(os.path.join(TMP, "shell_main.html"), f"{SNAP}/main/index.html")
  fails: Ctrl-C / OOM / generate.py crash while site == 'share' -> snap/main/index.html now IS the share shell (16 lines differ, incl. 'Read-only · The Hunter–Knotts Family Record'). Next run copies it as shell_main, so deploy/main/index.html carries the read-only banner; the parity check excludes index.html
  fix: Delete the swap; call run([PY, 'generate.py'], env={**os.environ, 'HK_SHELL': f'{SNAP}/{site}/index.html'}) per site. If the swap must stay, wrap it in try/finally and restore from the temp copy.
  verdict: publish.py:153-159 copies snap/main/index.html to <TMP>/shell_main.html, overwrites snap/main/index.html per site (155), runs generate.py, restores at 159 with no try/finally. Verified: both snap shells are git-tracked, differ by 16 lines, snap/share
- [high] publish.py:1132 (map:publish)
  The clean-tree guard exempts derived files by basename but omits deploy/*/database.html and deploy/*/index.html, which build.py:426 and generate.py:261 stamp with the UTC date; on any UTC day after the last close_print commit, `publish.py --deploy` (the documented usage) aborts and mislabels the date change as 'uncommitted INPUT change(s)'.
  evidence: 1132:     _DERIVED = {"deploy_manifest.json", ".tool_hashes.json", "VALIDATION.txt",
1133:                 ".last_scorecard.json", "RESUME.md", "completion.json",
1134:                 "persons_joined.json", "hunter-knotts.ged"}
  fails: Last close_print committed deploy/ with 'Rendered from the database · 14 September 2026'. On 15 Sep, `python publish.py --deploy` regenerates both pages with the new date -> git status shows ' M deploy/main/database.html' etc. -> ABORT. close_print itself hits this when UTC midnight (20:00 EDT, nigh
  fix: Either add deploy-prefixed 'index.html' and 'database.html' to the exemption (match on full path, not basename), or stop embedding the wall-clock date in generated pages (write it to a small generated file already in _DERIVED), so generation is a pure function of committed inputs as the comment at 1
  verdict: _DERIVED at 1132-1134 has no index.html/database.html; build.py:426 stamps `datetime.now(timezone.utc).strftime('%d %B %Y')` into database.html and generate.py:261 stamps the UTC date into every card's det. Verified: HEAD:deploy/main/database.html re
- [high] record/rules.json:128 (map:rules)
  check_reading_form.py (NN-4/R5/R10a reading layer) is fixture-only; nothing in the live publish/integrity path runs it, yet the inventory says publish refuses the reading.
  evidence: record/rules.json:128 `"failure_mode": "rules_gate/publish refuses the reading; integrity H/MAGNIFY refuse the event."` ; grep of publish.py+integrity.py for reading_form/box_fractional hits only the _tools ledger (publish.py:109); publish.py:786-787 readings gate checks only `if _live != _r.get("im
  fails: A live record/readings.json entry {reading_id, image, image_sha256, text_read} with no box_fractional (exactly fixture RD-102, which the gate proves is FORBIDDEN) passes publish untouched; in a workspace with no media folder (this one: 0 files) even the sha256 is skipped via _missing_here. The stamp
  fix: In publish.py next to the check_exhaustion import (line 242) add `import check_reading_form as _rf` and fail on any reading where `_rf.reading_ok(r)[0]` is False over record/readings.json; or correct NN-4/R5/R10a failure_mode to say fixture-proven only. Either edit changes .tool_hashes and must be r
  verdict: LENS 1 reproduced. record/rules.json:128 reads `"failure_mode": "rules_gate/publish refuses the reading; integrity H/MAGNIFY refuse the event."` and the NN-4 proof (line 131) says "Re-run by rules_gate.py on every invocation". rules_gate.py only runs
- [high] scratch/integrate_canonical.py:196 (map:scratch-root-A)
  Rewrites record/sources.json, record/events.json and record/persons.json directly (appends a 'death' event for ahn 331 among others) with no routing check, no night_owner check, no lock and no ledger validation; its docstring invites re-running it.
  evidence: line 10: R = 'C:/Users/derek/hunter-knotts/record'   # THE canonical store
line 145: 'event_id': 'E0208', 'type': 'death', 'person_ahn': 331,
line 196: json.dump(ev, open(R + '/events.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
  fails: Dormant (applied 2 Sep 2026; E0204-E0209 are all present in record/events.json now, so the `if id not in have` guards make an identical re-run a no-op). But if any of those ids is ever retired or renumbered, or if the script is run under Z.ai routing or while another session owns record/ (never-rule
  fix: Delete, or move to scratch/archive/ with `raise SystemExit('applied 2 Sep 2026 — use tools/queue_ledger.py')` as the first statement. Any future record edits go through tools/queue_ledger.py / the reading_engine, never a scratch script.
  verdict: REPRODUCED: scratch/integrate_canonical.py is 222 lines, imports only `json` (line 8), and does three read-modify-write passes on the canonical store: line 52 `json.dump(src, open(R + '/sources.json', 'w', ...))`, line 196 `json.dump(ev, open(R + '/e
- [high] scratch/n11/register_rt31.py:304 (map:scratch-subdirs-B)
  C067 is written with a different key schema (person_ahn/person/title, positions[].from, no evidence) than every other conflict (subject_ahn/subject_name/question, positions[].support/type, evidence); the record now carries it that way and the site/gates key on subject_ahn and question.
  evidence: L304-307: `"conflict_id": "C067", "status": "OPEN", "severity": "high",
 "person_ahn": 49, "person": "Susanna Knott(s), ahn 49",
 "title": ("Is the Sue Knotts aged 28 ...`. Verified live: C067 is the only conflict with key-set [conflict_id, note, opened, person, person_ahn, positions, resolves_if, s
  fails: The highest-severity open conflict on ahn 49 (Susanna Knotts) is attached to no person card, renders on the conflicts list with an empty question, and is absent from check_review's open-conflict set for ahn 49 - the record's own 'surface conflicts' purpose fails silently for exactly this one.
  fix: Record-lane (Opus) migration of C067: rename person_ahn->subject_ahn, person->subject_name, title->question, positions[].from->support (+type), add evidence [media/381, media/351]; then add a schema check for conflicts.json keys to rules_gate so a fourth key-set cannot enter again.
  verdict: Reproduced: register_rt31.py:304-316 writes C067 with person_ahn/person/title/positions[].from and no evidence; live record/conflicts.json shows C067 is the only entry with that key-set (all others use subject_ahn/subject_name/question/evidence). Con
- [high] scratch/nara_capture_batch1.py:56 (map:scratch-root-B)
  Re-encodes each archival NARA page JPEG at quality=95 and rewrites it on EVERY run (the exists-guard on line 52 covers only the fetch), so re-running degrades the image and changes the sha16 that register_nara_batch1.py:233 pins into readings.json.
  evidence: if not os.path.exists(dst):
    data = fetch(fname) ...
im = Image.open(dst); im.convert("RGB").save(dst, quality=95)
  fails: Second run: media/277-287 are lossy re-compressed a second generation, scratch/nara_batch1_manifest.json gets new sha16 values, and readings E0228-bureau-summary-p00303 / E0230-audrain-1865-p00329 now carry hashes that no longer match the files on disk.
  fix: Write the fetched bytes verbatim (no re-encode) and put the thumbnail + sha steps inside the same `if not exists` block; never overwrite an existing capture.
  verdict: Reproduced. scratch/nara_capture_batch1.py:52-56 reads exactly as quoted: `if not os.path.exists(dst): data = fetch(fname); open(dst, "wb").write(data)` then, outside the guard, line 56 `im = Image.open(dst); im.convert("RGB").save(dst, quality=95)` 
- [high] scratch/prep_de/ask_fable_13sep.py:37 (map:scratch-subdirs-A)
  Stages the cowork-fable leg with NO --pad, so its band is the engine default (35% of short side) while certify.py stages the opus leg with the step's pad (0): the two readers of one ask see different pixels; docstring and progress write are also stale/unsafe
  evidence: L37-43: cmd = [sys.executable, 'tools/reading_engine.py', 'ask', '--id', 's1q1', '--image', s['frame'], '--region', ..., '--scale', str(s['scale']), '--question', ..., '--script', s['script']]  (no '--pad'); tools/reading_engine.py:199 '# pad=None keeps the 7 Sep default, max(14, 35% of the short si
  fails: Someone follows the docstring and re-runs this script for a re-ask: fable gets a 980x245 region padded ~86 px/side (the exact defect check_region_pad_13sep.py diagnosed: neighbouring entries dragged in) while opus, staged by certify.py, gets the tight band; the pair is not a like-for-like two-family
  fix: Delete the script (certify.py `ask 1 --new-evidence "..."` is the supported path). If kept for history, add `'--pad', str(s.get('pad', 24))`, route the write through certify.load_prog/save_prog, and fix the docstring.
  verdict: Reproduced. scratch/prep_de/ask_fable_13sep.py:37-43 builds the engine command with no '--pad' (verified by reading L37-48; only --id/--image/--region/--scale/--question/--script/--control/--reader/--new-evidence). tools/reading_engine.py:199-203: 'p
- [high] scratch/register_4sep_pm2.py:230 (map:scratch-root-B)
  Hard-codes person ids P0177-P0181 and the add_person guard silently skips on collision; P0177 was already Frank Stephens (register_obits_batch8.py:156), so William H. Stephens was never registered by this script and later had to be re-created as P0185 (record today: P0177=Frank, P0181=Felinda, P0178-80 absent).
  evidence: def add_person(pid, **kw):
    if pid not in pids:
        P.append(dict(id=pid, **kw)); pids.add(pid); print("person:", pid, kw.get("name"))
add_person("P0177", ahn=[], name="William H. Stephens (SS-5: William G Stephens)",
  fails: Run after obits_batch8: the print never fires, no error, and events E0240/E0236 reference a father who does not exist under the intended id; a re-run today would re-add P0178/P0179/P0180 (Felinda/Louisa/James) under ids the record has since abandoned.
  fix: Allocate ids from record/idmap.json['next'] (as register_batch3_night.py:134 partly does) and `assert pid not in pids` instead of silently skipping.
  verdict: Reproduced. scratch/register_4sep_pm2.py:225-227 defines `def add_person(pid, **kw): if pid not in pids: P.append(...)` with no else/assert, and line 230 is `add_person("P0177", ahn=[], name="William H. Stephens (SS-5: William G Stephens)", ...`. reg
- [high] scratch/register_obits_batch8.py:182 (map:scratch-root-B)
  Reading ids are namespaced under event numbers E0227-E0231 that were later assigned to unrelated events (E0227 = 1840 census, E0228-E0230 = Bybee NARA, E0231 = FTDNA); the live readings.json holds both 'E0228-evaline-1989-obit' and 'E0228-bureau-summary-p00303'.
  evidence: ("E0227-martha-1917-obit", M269, SHA[MEDIA[1][0]],
...
("E0228-evaline-1989-obit", M270, SHA[MEDIA[2][0]],
  fails: Any tool or reviewer that derives the owning event from the reading_id prefix (the convention every other reading follows, e.g. E0244-1855-walker-murphy-register) attaches Evaline's obituary read to Neilly Bybee's migration event.
  fix: Rename the five reading_ids to their real events (E0093-evaline-1989-obit, E0214-gilbert-1921-obit, E0219-may-1974-obit, E0222-harryN-1983-obit, E0018-martha-1917-obit) via a queue_ledger-sanctioned patch.
  verdict: LENS 1 reproduced exactly. scratch/register_obits_batch8.py:182 `("E0227-martha-1917-obit", M269, SHA[MEDIA[1][0]],` and :185 `("E0228-evaline-1989-obit", M270, ...` through :194 `("E0231-harryN-1983-obit", M273, ...` register readings under E0227-E0
- [high] scratch/rt25/register2.py:85 (map:scratch-subdirs-B)
  The media/378 people entries use free-text basis strings instead of the enum check_attribution enforces, so the NAMED name-presence test is bypassed for a person (Harriet Barnaby) whose surname is illegible on the document.
  evidence: L85-86: `"people": [{"id": "P0042", "basis": "named as the father of the deceased"},
 {"id": "P0043", "basis": "named as the mother of the deceased"}],`. rules/checks/check_attribution.py:10 documents `"basis": "event"|"named"|"context"` and :66 tests `if basis == "named":` only; the same script's r
  fails: Check S would have raised 'attributed to P0043 (Harriet Barnaby) as NAMED, but that name is not in the document' for media/378; the non-enum string makes the check skip it and the gate passed. Any future script can bypass check S the same way.
  fix: Set P0043 basis to "context" (P0042 may stay "named": 'James Moore' is on the sheet); make check_attribution reject any basis not in the enum.
  verdict: LENS 1 reproduced. scratch/rt25/register2.py L85-86 read exactly: `"people": [{"id": "P0042", "basis": "named as the father of the deceased"}, {"id": "P0043", "basis": "named as the mother of the deceased"}]`. rules/checks/check_attribution.py:10 doc
- [high] tools/alignment_check.py:61 (map:tools-reading)
  'GitHub: clean (committed copy == local)' is asserted after checking only working-tree cleanliness; unpushed commits are never detected, so the close-out gate prints ALIGNED when GitHub is behind.
  evidence: L55: `rc, dirty = sh(["git", "status", "--porcelain", "--", "deploy", "record"])`  L61: `lines.append("GitHub: clean (committed copy == local)")`  L98: `print("ALIGNED — local == GitHub == both live sites")`
  fails: publish commits deploy/ and record/ but the push fails (network, auth) and Netlify deployed from the local CLI: tree is clean, live bytes match local, script exits 0 'ALIGNED'; close_print.py step 4 and daily_check.py accept it while origin/main lacks the record.
  fix: After a `git fetch --quiet origin`, run `git rev-list --count origin/main..HEAD` (and `HEAD..origin/main`) and add a problem 'GitHub BEHIND: N unpushed commit(s)' when non-zero; only then print the 'committed copy == local' line.
  verdict: Reproduced: tools/alignment_check.py L55 `rc, dirty = sh(["git", "status", "--porcelain", "--", "deploy", "record"])` is the ONLY git call; L61 prints `GitHub: clean (committed copy == local)` and L98 prints `ALIGNED — local == GitHub == both live si
- [high] tools/certify.py:276 (map:tools-transkribus-vault)
  'Two-family agreement' is satisfied by a 4-character prefix match of the normalized answers (AGREE-PREFIX), and register then uses only the opus answer as the transcript.
  evidence:         elif vals[0][:4] and vals[0][:4] == vals[1][:4]:
            a["verdict"] = "AGREE-PREFIX"
  fails: opus reads 'Maria Anna', fable reads 'Maria Elisabeth' -> norm -> 'mari' == 'mari' -> AGREE-PREFIX -> collect prints 'TWO-FAMILY AGREEMENT ... registration unlocked' and register (line 317) prints the crop.record command with opus's text alone, contradicting 'the chain does not average answers; a di
  fix: Either delete AGREE-PREFIX (full normalized equality only) or keep it as a diagnostic that does NOT unlock register (register/step should require verdict == 'AGREE'). If prefix tolerance is intentional for spelling variants, require both answers to be printed into the reading note and raise the pref
  verdict: Reproduced: tools/certify.py:276-277 `elif vals[0][:4] and vals[0][:4] == vals[1][:4]: a["verdict"] = "AGREE-PREFIX"`; line 292 unlocks registration on AGREE-PREFIX; line 306 register accepts it; line 317 `transcript = q1["answers"].get("cowork-opus"
- [high] tools/mcp_doctor.py:53 (map:tools-transkribus-vault)
  The log parser looks for `data`, `ts`/`time`, and `mcpServerName` keys but the real ZCode log nests fields under `context` with a `timestamp` key, so feature 2 (per-server outcomes) never prints and the startup timestamp is always '?'.
  evidence:             data = rec.get("data") if isinstance(rec.get("data"), dict) else rec
            if "mcp.startup.completed" in ev or "startup.mcp.completed" in ev:
                events.append(("STARTUP", rec.get("ts") or rec.get("time") or "?", data))
  fails: Observed this audit: output 'last MCP STARTUP @ ?: {"timestamp": "2026-09-14T05:31:04.501Z", ... "context": {"serverCount": 5, "statusCounts": {"connected": 4,' followed by NO per-server lines, so a failed server (1 of 5 not connected) is invisible to the doctor.
  fix: Read `rec.get('context')` as the data dict and `rec.get('timestamp')` for the time; derive per-server names from context (e.g. context.get('serverName') or the statusCounts/failed list) after inspecting one real log line.
  verdict: Reproduced. tools/mcp_doctor.py:53 `data = rec.get("data") if isinstance(rec.get("data"), dict) else rec` and :55 `rec.get("ts") or rec.get("time") or "?"` and :56 `data.get("mcpServerName") or rec.get("mcpServerName")`. Inspected key shape of all 26
- [high] tools/night_probe.ps1:31 (map:docs-claude-hooks)
  Windows PowerShell 5.1 joins -ArgumentList elements with spaces and never quotes them, so the prompt and the --allowed-tools list are split into many argv tokens; even after fixing the launcher the probe sends a garbled prompt and a broken allowlist.
  evidence: night_probe.ps1:31-35 `-ArgumentList @('-p', $prompt,` ... `'--allowed-tools', $AllowTools)`; measured: `Start-Process -FilePath python -ArgumentList @('-c','import sys;print(sys.argv[1:])',...)` -> `SyntaxError: invalid syntax` at `import` (code string split at its space)
  fails: $prompt = 'Run this one command and reply with its first line only: python tools\night_owner.py' becomes 14 positional args; $AllowTools 'Bash(python tools/:*),Bash(python tools\:*),...' becomes 'Bash(python' 'tools/:*),Bash(python' ... so no rule matches and claude either errors on extra positional
  fix: Pre-quote each space-containing element: `-ArgumentList @('-p', ('"{0}"' -f $prompt), '--model','opus', ..., '--allowed-tools', ('"{0}"' -f $AllowTools))`, or pass one hand-built string; verify with `claude -p` echoing argv in the probe log.
  verdict: REPRODUCED. tools/night_probe.ps1:31-35 passes `-ArgumentList @('-p', $prompt, ... '--allowed-tools', $AllowTools)` with $prompt = 'Run this one command and reply with its first line only: python tools\night_owner.py' (:24) and $AllowTools = the spac
- [high] tools/queue_ledger.py:78 (map:tools-ledgers)
  close()/block() validate only that the via-id EXISTS somewhere in the record: any slot integer (open or not, duplicate or not) can be closed by any unrelated event/negative/identity id, and the --since recycling guard is opt-in and absent from the gate's suggested commands, so the definition-of-done can be satisfied with an old id.
  evidence: return any(str(x.get(key, "")) == ident for x in data), None  (line 78)
led["open_slots"] = [s for s in led.get("open_slots", []) if s["slot"] != slot]  (line 147; no check slot was open)
ap.add_argument("--since", type=float, default=None,  (line 240)
  fails: A session that changed record/ runs `python tools/queue_ledger.py close --slot 128 --via E0001` (E0001 concerns a different person, minted weeks ago) or `close --slot 999999 --via N001`; progress_gate_v2.movements_since() sees a movement with ts_epoch >= baseline and allows the Stop. The selftest it
  fix: In close(): refuse unless slot is in led['open_slots'] (or growth_queue empty_slots) and not already in movements; require the record to concern the slot: event.person_ahn in {slot, slot//2}; negative.closes_slot == slot or negative.ahn in {slot, slot//2}; identity.person_ahn in {slot, slot//2}; def
  verdict: Reproduced. tools/queue_ledger.py:78 `return any(str(x.get(key, "")) == ident for x in data), None` is the only validation; close() at :147 `led["open_slots"] = [s for s in led.get("open_slots", []) if s["slot"] != slot]` never checks the slot was op
- [high] tools/reader_isolation.py:143 (map:tools-reading)
  The reader's stdout is saved as the reply regardless of exit code or content, so an infrastructure failure that emits a parseable FINAL line is ingested by `answer` as a control failure and scars reliability.json (measured 13 Sep, NEXT_SESSION 22.13(8), fix owed).
  evidence: L141: `reply = p.stdout`  L142-143: `if a.out:` / `Path(a.out).write_text(reply, encoding="utf-8")`  L147: `return p.returncode`
  fails: Read denied by the launch guard -> reader answers 'FINAL CONTROLS: c1=unresolvable c2=unresolvable | TARGET: unresolvable | CONFIDENCE: low' -> saved as transcript.txt -> `reading_engine.py answer` marks VOID (control failure), increments voided_runs/controls_failed for a reader that never saw pixel
  fix: Refuse to write --out (and exit non-zero with the stderr) when p.returncode != 0, when stderr contains an error, or when the reply never references reading an image; print a REFUSE line so certify's collect keeps the run PENDING.
  verdict: Reproduced: tools/reader_isolation.py:141-147 `reply = p.stdout` ... `Path(a.out).write_text(reply, encoding="utf-8")` ... `return p.returncode` writes the reply regardless of exit code or content. tools/reading_engine.py:466-498 (_finish_run) confir
- [high] tools/reading_engine.py:316 (map:tools-reading)
  run_claude spawns the in-process reader with cwd inside the repo, no routing check and no isolation: it inherits project CLAUDE.md/hooks/commit subjects, can Read ../<run>_key.json, and under Z.ai routing records a GLM read as reader=claude-opus family=claude.
  evidence: L316: `p = subprocess.run(cmd, cwd=run_dir, capture_output=True, text=True, encoding="utf-8", timeout=900)`  L311-312: `cmd = ["claude", "-p", prompt, "--model", READERS[reader]["model"], "--allowedTools", "Read"]`  (no hook guards *_key.json: grep of pre-tool-guard/launch-guard found none; CLAUDE.m
  fails: `reading_engine.py ask --reader claude-opus ...` (or fan_out.py) while ~/.claude/settings.json routes to z.ai: the spawned `claude -p --model opus` is GLM, its transcript is ledgered as family "claude" and counts toward the two-family tier; under Anthropic routing the reader still sees the project c
  fix: Make run_claude copy c*/t1/prompt.txt into a tempfile.mkdtemp(prefix="hk_blind_") and run there (or call reader_isolation.py --prompt-file), and refuse when routing_is_zai() (import it rather than re-implement). Keep the key out of ENG root or deny Read on *_key.json in the guard.
  verdict: Confirmed at L311-316: `cmd = ["claude", "-p", prompt, "--model", READERS[reader]["model"], "--allowedTools", "Read"]` / `p = subprocess.run(cmd, cwd=run_dir, ...)`. run_dir is scratch/vision_test/engine/<run> inside the repo; the key sits one level 
- [high] tools/review_ingest.py:66 (map:tools-ops)
  review_ingest writes record/reviews.json with no routing check, and the pre-tool guard does not match `python tools/review_ingest.py` under Z.ai, so never-rule 1 is unenforced on this registration path.
  evidence: line 66: `write_atomic(reviews_p, reviews, indent=1)`; grep 'z.ai|preflight|routing' in review_ingest.py -> no hits; guard test: `match=False : python tools/review_ingest.py --pack PKG030_verifier ...` (BASH_RECORD_WRITE_RE only matches redirection/tee/cp/mv into record/). Same is true of identity.p
  fails: ~/.claude/settings.json routes to api.z.ai; a GLM session runs `python tools/review_ingest.py --pack PKG030_verifier --transcript r.txt --reviewer fable --model-id x`; pre-tool-guard allows it (no literal record/ redirection); an RV entry marked reviewer=fable lands in record/reviews.json and check_
  fix: At the top of review_ingest.main(): `from preflight_routing import current_routing; env, f = current_routing(); if 'z.ai' in env or 'z.ai' in f: print('REFUSED: Z.ai routing'); return 3` (after fixing preflight's own check, see next bug); apply the same to identity.py/negative.py/queue_ledger.py/rou
  verdict: REPRODUCED: tools/review_ingest.py:66 `write_atomic(reviews_p, reviews, indent=1)` writes record/reviews.json with no routing check anywhere in the file (grep z.ai|preflight|routing: 0 hits; same for identity.py, negative.py, queue_ledger.py, route.p
- [high] tools/review_pack.py:247 (map:tools-ops)
  The decoy is the only item shipped with `readings: []` and its media is a second byte-identical copy of its base item's image, so a reviewer can identify the decoy from package.json structure without opening a pixel — the control the blind review depends on is passable without looking.
  evidence: line 247: `di["readings"] = []`; lines 195-196 attach readings to every real item; lines 211-215 `idx += 1 ... local = os.path.join("media", f"item{idx:02d}{ext}") ... shutil.copy(p, dst)` re-copy the same source per item. Measured: 28 of 30 post-cutoff quoted events join >=1 reading, so real items 
  fails: A verifier package with three real items (each with readings) plus the decoy: a reviewer that sorts items by len(readings)==0 marks that one DISAGREES and the rest AGREES; review_ingest records decoy_caught=True and COVERS all three; check_review treats the review as VALID. The 13 Sep change traded 
  fix: Ship the decoy with its base item's readings, applying the same substitution to each reading's text_read (year y->ny, number d->nd, name w->nw) and dropping only readings whose text_read lacks the altered token; alternatively strip text_read from EVERY item's readings (ship boxes only) so items are 
  verdict: Reproduced: tools/review_pack.py:247 `di["readings"] = []` while :195-196 attach readings to every real item. Read-only measurement on the live record (cutoff E0301): 28 of 30 post-cutoff quoted events join >=1 reading under the new rd_matches (only 
- [high] tools/tk_broker.py:140 (map:tools-transkribus-vault)
  The only sanctioned credit-spending path does not implement, require, or record the ink-profile check that CLAUDE.md never-rule 8 and PIN.md item 6 ('ink-profile first') mandate; its sole pre-pay gate is a 400-px height dimension proof.
  evidence:     with Image.open(img) as im:
        if im.height < 400:
            print(f"REFUSED: {img.name} is {im.width}x{im.height}px — film strip, "
  fails: Any image >= 400 px tall (e.g. the blank right half of a one-live-page spread, which NEXT_SESSION.md 280 names as the reason for the rule) is uploaded with recognitionStartParameters and a credit is spent; the journal row has no field attesting an ink profile was taken, so neither the dashboard nor 
  fix: Add a required `--ink <measurement or path>` argument (or compute a column/row ink fraction in-process from the same PIL image, refuse below a threshold, and always store {ink_fraction, ink_checked_ts} in the journal row); make submit refuse without it, so the never-rule is machine-enforced and evid
  verdict: Reproduced: tools/tk_broker.py:140-143 is the only pre-pay gate (`if im.height < 400: ... REFUSED`), and the POST at 170-173 carries recognitionStartParameters. CLAUDE.md:26 ('NEVER spend a Transkribus credit without the ink-profile check'), .claude/
- [high] verify.py:74 (map:build-integrity)
  The `_excluded` metadata entry is inside the sample pool; if drawn, `man[rel]["sha256"]` raises KeyError and the live-verification gate fails for a reason that is not a mismatch.
  evidence: verify.py:57 `man["_excluded"] = {"reason": ...` ; verify.py:71-73 `keys = sorted(man)` / `others = [k for k in keys if k not in critical]` ; verify.py:79 `want = man[rel]["sha256"]`
  fails: Measured: manifest has 516 entries, `_excluded` is present and lands in `others` (469 items); random.sample picks 12, so ~2.6% of runs (1 in 39) select `_excluded` -> KeyError traceback -> exit 1 -> verify_all stage 'live == record' prints FAIL with an empty detail (traceback is on stderr, last_line
  fix: `keys = sorted(k for k in man if not k.startswith("_"))` (or `if isinstance(man[k], dict) and "sha256" in man[k]`) and report `len(keys)`; same filter at :102.
  verdict: Reproduced. verify.py:57-60 adds man["_excluded"] = {"reason":..., "files":...} (no sha256); verify.py:71-74 `keys = sorted(man)` / `others = [k for k in keys if k not in critical]` / `random.sample(others, ...)`. Measured against record/deploy_manif

### 3b. Medium (one line each)
- .claude/hooks/armed-check.py:67 The unpushed-commits check goes silent on any git failure, and a non-zero git exit with empty stdout is indistinguishable from 'nothing to push' — the hook that exists because 'nothing reminded anyone
- .claude/hooks/checkpoint.py:172 Checkpoint subjects are built from file names, so durable files whose names carry a year, a space-separated capitalized run, or non-ASCII are rejected by the project's own commit-msg hook; the staged 
- .claude/hooks/checkpoint.py:173 bank() stages only the given paths but then commits the ENTIRE index, so anything staged by another process or left staged by an earlier failed bank is committed under a subject that does not name it.
- .claude/hooks/checkpoint.py:254 The documented self-test mutates the live repository: two real commits on main plus an undebounced real push to GitHub on every run, and the fixture commit sweeps whatever else is staged.
- .claude/hooks/pin_reinject.py:78 decay_events is pins_issued minus one by construction, on a single global pin_state.json shared by every session forever, so the dashboard's 'decay event(s)' counts periodic 30-minute re-pins and each
- .claude/hooks/pin_reinject.py:135 The selftest runs sweep_stale_breakglass() against the REAL .claude/BREAK_GLASS three times before redirecting BREAK to the temp dir; a real note older than 12 h is deleted by a test run and its remov
- .claude/hooks/pre-tool-guard.py:45 `rm --force <file>` and `rm --verbose <file>` are denied as recursive deletions because the pattern accepts any long option containing the letter r.
- .claude/hooks/pre-tool-guard.py:556 Variable-indirected commands are denied for ANY flag containing r, not for recursive flags: `$PY --version`, `$PYTHON -m pip install -r requirements.txt` are refused (when a suspect token is present e
- .claude/hooks/pre-tool-guard.py:589 Relative write targets are resolved against the hook process's cwd, never the payload's `cwd`; the main session's Bash shell keeps a persistent cwd, so after a `cd` in an earlier call the guard judges
- .claude/hooks/pre-tool-guard.py:647 The Z.ai record lock on the Bash path only matches a literal `record/` token directly after the redirect/space; `./record/...`, an absolute path into record/, and every tool-mediated write (`python to
- .claude/hooks/pre-tool-guard.py:654 The whole-tree-staging rule runs on raw segments without literal stripping or command-position checking, so read-only commands and commit messages that merely mention `git add -A` are denied.
- .claude/hooks/pre-tool-guard.py:826 Python `-c` payloads and interpreter heredocs containing a comparison like `if a > b:` or `if tw > maxw:` are denied as writes to drive `b:` or to a 'PowerShell provider path' - the 22.5 false positiv
- .claude/hooks/progress_gate_v2.py:58 block() is typed `-> int` but never returns (sys.exit inside a helper); main() depends on that at five call sites and has no terminal return (RET503) — any refactor that makes block() return (e.g. for
- .claude/hooks/progress_gate_v2.py:87 audit_breakglass swallows OSError after possibly logging 'consumed: true' and before/after a failed unlink, so the log can claim consumption while the note survives as a 12-hour multi-use pass; a fail
- .claude/hooks/progress_gate_v2.py:111 Scope detection is a set difference of porcelain names, so a record/ file that was already dirty at SessionStart and edited again during the session is invisible: the gate declares the session out of 
- .claude/hooks/progress_gate_v2.py:133 The gate promises to fail CLOSED on ANY internal error but main() catches only ValueError/RuntimeError; any other exception exits 1, which the engine treats as a non-blocking error, so the gate fails 
- .claude/hooks/progress_gate_v2.py:158 Scope is attributed by the shared working tree, not by what this session did: any record/ file dirtied or committed by ANOTHER concurrent session after this session's baseline counts as this session's
- .claude/hooks/session-baseline.py:9 The hook's stated fail-safe ('on ANY error this exits 0 without writing, and a missing baseline makes progress-gate allow') is inverted by v2: a missing baseline now BLOCKS every turn of a session tha
- .claude/settings.json:12 Every hook is launched through one hardcoded absolute interpreter path; if that Python is moved or uninstalled, all nine hooks become 'command not found' non-blocking errors and the entire machine-enf
- bootstrap.py:82 The 'may not exist yet' tolerance for DATA_FILES is dead: save() already swallows every exception and appends to `problems`, so a missing optional file still fails the bootstrap.
- build.py:194 Files are opened without `encoding=` in all four scripts; correctness depends on PYTHONUTF8=1, which is set only by .claude/settings.json and by tools/*.py, not persistently on the machine.
- build.py:479 The check labelled 'every document exists on disk' passes when exactly one document is missing.
- crop.py:86 The O_EXCL lock has no stale-lock recovery: the pid is written but never read, and a hard kill (SIGKILL, power loss, terminal closed) during lines 94-114 leaves record/readings.json.lock forever.
- crop.py:144 regenerate() has no branch for a non-image reading, yet record/readings.json contains one (E0231-ftdna-bybee-cluster, image 'dna/ftdna/matches_20260904.json') whose note claims 'crop.py --check treats
- generate.py:34 Every text open() in all seven files omits encoding=; on this Windows/Python 3.10 host the umlauts survive only because .claude/settings.json exports PYTHONUTF8=1, which a bare `python3 publish.py` (b
- generate.py:123 tier() silently coerces any harvested page.t outside the six-letter vocabulary to 'u' -- the exact 'tier code taken for sex' failure the module docstring says is impossible here -- instead of reportin
- generate.py:403 The conflict-mark JS patch is not idempotent: its search string survives inside its own replacement, so a shell that already carries the cfmark span gets a second one appended on every run.
- generate.py:404 The conflict-mark patch is not idempotent: the shell already contains the cfmark span, so every generation appends a second one and each conflicted card renders two stacked warning glyphs.
- generate.py:794 The page revision stamp is frozen: rev is derived from the shell, publish.py restores the shell from TMP after every generation, and the furniture regex only matches Rev 180-199 anyway.
- htr.py:145 When the control passes but zero lines are segmented, readings == [] and the CLI prints r['why'], a key that only exists in the control-failed dict -> KeyError.
- integrity.py:40 SEARCH_DIRS bases the snap/deploy/mat entries on the repo's PARENT directory (`_HOME`), so 7 of 11 entries do not exist on this machine and the 'evidence_file must exist on disk' leg of COVERAGE and V
- integrity.py:262 The look.py gate silently disables itself: an import failure is swallowed into an empty set, and an empty OPENED set turns off the 'unit must have passed through look.py' leg for every hand-typed READ
- integrity.py:713 Warnings are printed in insertion order and capped at 25, so whole warning classes (COVERAGE, F, I, J, R) are never shown on any run.
- look.py:69 Every image wider than 2200 px is assumed to be a two-page spread, halving the native-width requirement for single-page scans; the same heuristic is duplicated in view.py:45.
- ocrcheck.py:79 The tesseract subprocess result is used without checking returncode or stderr and without a timeout; an engine failure yields empty stdout, which the legibility heuristic classifies as 'hand-written, 
- out/runner.ps1:1 The job-runner scripts (runner.ps1, runner2.cmd, run_one.cmd) live under the gitignored out/ directory, so the channel NEXT_SESSION.md lists among 'DEREK'S ONLY INPUTS' is unversioned and would be abs
- publish.py:100 Tool-change ledger entry 'prose.json' points at BUILD/prose.json, which does not exist (the real file is record/prose.json), so prose changes are silently never reported; removed tools are never repor
- publish.py:153 No lockfile and fixed-name scratch files: two concurrent publish runs (night run plus a manual gate) interleave on <tempdir>/shell_main.html and on the in-place snap swap.
- publish.py:829 The OCR cross-check turns any exception into an ok() line and swallows per-source exceptions, so a missing tesseract or a crashing ocrcheck.py reports success — the 'sentence true of an empty set' the
- publish.py:844 Crashes in no_guess_audit.py, rules_gate.py, arith.py and tworead.py are announced as substantive findings (a guess, an unstamped rule, a contradicted arithmetic, a disagreeing crop) because only inte
- publish.py:882 deploy/*/record/__pycache__ (13 .pyc each, created 02:49 today by a py_compile/import sweep, not by publish) is walked by the tree-parity gate, by verify.py's manifest and by netlify.py's uploader; th
- publish.py:899 --verify-live mode is documented as read-only but still rewrites record/ and both deploy trees; the GEDCOM it re-syncs carries a fresh HEAD DATE, so a verify run on a later UTC day fails on hunter-kno
- publish.py:1127 --i-know-the-tree-is-dirty bypasses never-rule 3 (never deploy from an uncommitted tree) with no reason, no log line, no BREAK_GLASS entry and no dashboard trace, unlike the constitution's BREAK_GLASS
- publish.py:1139 RESUME.md is exempted from the clean-tree guard by basename although only its two marker blocks are derived; an uncommitted hand edit to the rest of record/RESUME.md deploys uncommitted.
- publish.py:1158 DEPLOY_ALARM.txt is append-only and no code path ever clears it, so the promise 'This line stays until both sides verify' has no implementation; after a recovered half-deploy the dashboard reports a s
- rules/checks/check_cutoff_lock.py:50 Mixed-precision timestamp comparison flags a legal identity block as OLDER than set_on when both fall on the same calendar day.
- rules/checks/check_identity.py:94 Rule 3 (fact must share a distinctive word with the cited document) is satisfied by the source FILENAME, contradicting the documented law.
- scratch/INFRASTRUCTURE_DEBTS.md:24 Debt #28 (and n11/debts.txt items 22 and 24) still say the --script control-word leak and the naive 26a substring check are unfixed, but both were fixed in reading_engine.py on 13 Sep; the file was ed
- scratch/anc_capture.py:67 main() re-reads sys.argv[2] as a forced tile level; when imported by anc_batch_n2.py, argv holds the batch's 'only' names, so two or more names make int('n2_...') raise ValueError for every item.
- scratch/fs_marr.py:19 Native value setter is called as .set(el, val) instead of .set.call(el, val), so it runs with this=undefined and throws 'Illegal invocation'; the evaluate result is discarded, so the form fill silentl
- scratch/ftdna_browser_login.py:51 set_val is always called with sel_kind='id' even when falling back to the field's name, so a name-only field resolves to null, the setter throws inside the page, the error is swallowed, and the login 
- scratch/ftdna_pull.py:11 Output filename hard-codes the 4 Sep capture date while captured_utc is computed at run time; a re-run overwrites the capture cited by record/sources.json with a differently-dated dataset under the sa
- scratch/g12_followups.py:158 Four screenshot jobs pass region=None into the reading_engine argv; subprocess.run raises TypeError, which the driver does not catch, so main() aborts with a traceback and those reads never run.
- scratch/integrate_tonight.py:5 integrate_tonight.py and integrate_round2.py write to deploy/main/record/, a deploy-tree copy that publish.py overwrites from record/; both are superseded by integrate_canonical.py but remain runnable
- scratch/integration/job_integrate.cmd.template:27 The dormant integration template stages with whole-tree staging and commits with a subject containing a person name, a model name and a date - both forbidden by CLAUDE.md never-rules 2 and 4 (added 12
- scratch/lookup_person.py:4 Compares p.get('ahn') to the int 154, but record/persons.json stores ahn as a list, so the match never fires and the script prints nothing for the person.
- scratch/n11/register_rt31.py:138 Person ids for media/381 are hardcoded as P0048/P0049 instead of looked up in idmap.json; those ids belong to other people (P0048 = Charles M. Leer per scratch/rt21/fix_gate.py:38, P0049 -> ahn 57), s
- scratch/n3/register_n3_neg.py:70 Indexes negative_id with [] on the re-read of negatives.json while the same file uses .get() everywhere else; crashed with KeyError after N043 was already written and stamped (NEXT_SESSION debt 17 rec
- scratch/prep_de/mint_token.py:50 tk_broker._remint() (called at reconcile start and every 40 docs) writes the shared ~/.zcode/tk_tokens.json non-atomically, the exact failure class tk_pipeline._atomic_tokens_write was added to stop (
- scratch/prep_de/seg_controls_13sep.py:31 Rasterises one full-frame boolean mask per TextLine (126 x 3015x2748) = ~1.04 GB resident, for a per-line computation that only needs each line's bounding box
- scratch/register_4sep_pm.py:24 add_media re-encodes every source at JPEG q95 - including archival Matricula frames that are already JPEG (lines 40-43 register scratch/matricula/03159_04_0021.jpg etc. as media/301-304) - a lossy sec
- scratch/register_audit_batch3.py:140 Representative of 10 register_* scripts (audit_batch3, brunton_batch4, bybee_batch2, c025_batch6, census_batch9, mehling_batch1 events/readings, obits_batch8, stephens_batch5, walker_batch7, batch7_in
- scratch/rt20/fix_verifier.py:70 Seven record-mutating one-shots append prose with += and have no idempotency guard, so a second run duplicates text inside record/*.json (the register*/negative scripts DO guard with asserts)
- scratch/tk_pipeline.py:66 token() is the refresh-token path the file's own comment (lines 82-84) declares dead, has no fallback to the session login, yet tools/reading_server.py:92 still calls it for kws_search.
- scratch/tk_pipeline.py:109 Session file is rewritten non-atomically although _atomic_tokens_write (lines 53-62) exists precisely because a non-atomic rewrite of the sibling token file truncated it mid-read twice; tk_broker, rea
- scratch/tk_pipeline.py:189 The 8-minute poll loop hides auth/HTTP failures behind `except Exception: continue` and then raises a misleading 'recognition not finished' TimeoutError.
- scratch/tk_pipeline.py:215 Production Transkribus auth/upload machinery lives in scratch/ and still exposes a synchronous credit-spending CLI; tools/tk_broker.py:36 and tools/reading_server.py:92,166 import it from scratch/.
- scratch/verify_runsheet_12sep.py:291 The certification verifier cannot fail: CHECK 5 grade mismatches go to `grade_mismatch`, which is printed but never added to `problems`; lines 308-312 add nothing to `problems` in either branch; and t
- sweep.py:129 Surname extraction takes the last >3-char token of person_name after stripping only quotes/commas, so parenthetical and prose qualifiers become the 'surname' and generate WEAK/WRONG-PERSON? flags that
- tools/browser_worker.py:93 _conn() tests Chrome liveness over HTTP but never the cached websocket; once Chrome closes the socket (tab closed, target swap, idle) every subsequent _call raises a raw WebSocketConnectionClosedExcep
- tools/build_ledger.py:70 has_reading (and the first-build grandfather set) only recognise readings whose reading_id starts with the event id; publish.py's verification gate additionally honours an event's own reading_id field
- tools/build_ledger.py:75 The frozen grandfather set is frozen only by the existence of the output file: deleting record/verification_ledger.json (listed as a DERIVED, any-lane-regenerable file by progress_gate_v2) and rebuild
- tools/build_work_ledger.py:17 Nothing regenerates record/work_ledger.json (manual CLI only), so ledger_status.py and the dashboard report a stale snapshot without saying so.
- tools/build_work_ledger.py:83 The 'registered' derivation for Transkribus transcripts and crops is a substring test of the artifact's own stem/filename inside record/ text; artifacts are not named that way in the record, so the te
- tools/build_work_ledger.py:145 Every record file is re-read from disk once per media file and once per crop group (plus record_reference_blob() called three times with its joined blob never used), making the build take over a minut
- tools/build_work_ledger.py:201 A manually 'certified' item keeps that status forever on rebuild even after the record references it, so it can never graduate to 'registered' and is counted as unapplied >24h indefinitely.
- tools/certify.py:341 register marks the step `registered: True` the moment it PRINTS the chain; status then shows [REGISTERED] and step says 'complete.' although no ledger gate has run (narration-as-completion inside the 
- tools/close_print.py:34 sh() passes timeout=1800 but never catches subprocess.TimeoutExpired, so a hung publish/deploy crashes close_print with a traceback and writes no ALARM (the dashboard then shows nothing).
- tools/close_print.py:77 The commit step stages whole directories ('tools', 'record', 'deploy', 'rules'); tools/venv is tracked (6,199 files, not gitignored) along with tools/launch_guard.patched.py and tools/reading_engine.p
- tools/daily_check.py:148 BLOCKERS.txt is write-only: daily_check (and night_run.bat) append to it, nothing reads it, and nothing invokes daily_check programmatically — the docstring's 'the night task obeys' enforcement does n
- tools/fan_out.py:37 fan_out run folders are still named with the descriptive job id, which is injected context for the reader (debt 23) - the opaque r####_ serial fix applied to cmd_ask on 13 Sep was not applied here.
- tools/fan_out.py:47 fan_out controls carry no 'scale', so local-image controls fall through to fetch_crop's local default of 1x (reading_engine.py:206) while the target gets 2x - the archived 'local-image controls get no
- tools/fan_out.py:52 fan_out builds the prompt without the rule-26a leak check, without the banned-reader check and without a routing check, so a job question may carry a control word or the expected answer straight into 
- tools/git-hooks/commit-msg:29 An allowlisted phrase anywhere in the subject disables the person-name rule entirely, and the year rule only sees years bounded by non-word characters, so `_1777.jpg`-style tokens pass while `09-14-20
- tools/identity.py:64 identity blocks are stamped with a date-only 'established' while route.py stamps datetime and policy cutoffs.set_on is a datetime; check_cutoff_lock compares string prefixes at set_on's precision, so 
- tools/make_control.py:209 Line skew never reaches the cut: picks (L209) do not carry the line's 'ang', so p.get('ang') is always 0.0 - the crop is never deskewed although segment x-columns were measured on a deskewed band (L10
- tools/negative.py:87 open-routes' 'owed' list omits legacy (kind=None) units whose status is 'read' because the expression requires the unit to be in per_unit_readers, which strength() only fills for kind='images'; those 
- tools/night_owner.py:101 The record/-mtime signal has no self-exclusion and counts publish-regenerated record/RESUME.md, so a session's own publish.py makes night_owner report ACTIVE to that same session (and to the 1 AM nigh
- tools/night_run.bat:74 HKTOOLS pre-approves `python -c` and `python -m` (arbitrary code), contradicting the comment two lines above that says only the project's own tools and read-only git are pre-approved.
- tools/night_run.bat:107 The shift prompt orders the session to commit each record change, but the HKTOOLS allowlist contains only read-only git, so every commit attempt is denied; the post-run denial check will then fire on 
- tools/night_run.bat:132 `git add tools` stages the whole tools/ tree, which includes the tracked, un-ignored 6,199-file tools/venv (largest file cv2.pyd 85.8 MB, just under GitHub's 100 MB limit); any pip change or venv rebu
- tools/preflight_routing.py:41 The 'non-Anthropic routing' verdict is a `"z.ai" in url` substring test; any other non-Anthropic ANTHROPIC_BASE_URL is reported as 'anthropic-direct — record work may proceed' with exit 0, contradicti
- tools/preprocess.py:64 sauvola materialises a dozen full-page h x w int64/float64 arrays (mgrid, four clipped index arrays, two gathered sums, mean/var/std/t), so a full frame through reading_server.preprocess_image can exh
- tools/queue_ledger.py:56 seed() silently drops any slot that vanished from growth_queue without a movement (e.g. a parent inserted straight into persons_joined), and no path that trusts the ledger ever calls verify_chain (see
- tools/reader_isolation.py:110 With more than one --image the ORIGINAL filenames are copied into the blind folder and listed in the prompt; nothing enforces that they are neutral (the 'review media filenames leak' debt).
- tools/reading_engine.py:229 _agrees passes a control on any prefix match, including 1-3 character partial reads, so a reader that could not read the control word still earns a vote.
- tools/reading_engine.py:347 The run serial is computed from an unlocked runs.json read and the run dir is created with exist_ok=True, so two concurrent asks mint the same run_id, overwrite each other's crops, and the second os.r
- tools/reading_engine.py:507 The 'suggested tier' line counts PASSING runs, never compares answers, so three readers with three different answers print 'suggested tier A'; the docstring (L13) claims 'agree'. Known (NEXT_SESSION 1
- tools/reading_server.py:121 crop_region names files by second-resolution timestamp, so two crops in the same second silently overwrite each other while both manifest lines point at the survivor - the same collision make_control 
- tools/route.py:71 routes_log.jsonl is appended with a plain open(...,'a') (every sibling record writer uses atomic_json) and _load() parses each line with no guard, so one partial line from a killed session makes every
- tools/routes.py:23 routes.py and growth_queue.py each carry their own 'is this a German line' test (different regex, different input blob) and they disagree on live slots, so the queue prints an American route hint for 
- tools/tk_broker.py:65 The credit cap and duplicate guard only see the broker's own journal, while two other live submit paths spend credits unjournaled: reading_server.transkribus_read (-> tk_pipeline.read_image, the 'sync
- tools/tk_broker.py:105 Output stem is derived from title only; submitting the same frame with a second model (the documented 'second reader' use of 27457) and the default title overwrites the first model's transcript on col
- tools/tk_broker.py:141 The broker's dimension-proof skip is not appended to scratch/skip_log.jsonl and collect_doc never appends to scratch/read_log.jsonl, so the no-guess rules ('every skip is logged', 'every read is logge
- tools/tk_broker.py:174 The credit is spent (uploads/s3 with recognitionStartParameters) before the journal row is written; if the response parse or the process dies between line 170 and 178 the job exists server-side but is
- tools/tk_broker.py:206 cmd_collect calls collect_doc directly and swallows every exception, so a dead session cookie / revoked token 401s every open row with no re-mint, while the reconcile path has _collect_with_remint for
- tworead.py:54 prepare() resolves images against the pre-2-Sep layout (../deploy/main, then ROOT); both ../deploy/main and ROOT/media are missing on this workspace, so every media-relative path fails. crop.py and oc
- verify_all.py:74 The final verdict text asserts the record is 'live on both sites' even in --offline mode, where the two live stages were skipped.
- view.py:29 The documented `--box x0 y0 x1 y1` mode is not implemented; passing it silently runs the full-page split and logs a native page view that was not requested.

### 3c. Low (one line each)
- .claude/hooks/armed-check.py:50 An already-expired nightly task produces no warning at all — the window test `0 < expires_in` silences the exact state the check exists to catch.
- .claude/hooks/checkpoint.py:66 Porcelain path parsing strips surrounding quotes but not git's C-style escapes, so a durable file with a non-ASCII or special character name can never be banked
- .claude/hooks/checkpoint.py:133 The debounce state file uses one shared temp name; two concurrent hook processes (parallel sessions share .claude/session-state) can collide on os.replace on Wi
- .claude/hooks/checkpoint.py:191 No dict check on the parsed payload: a JSON array/scalar on stdin raises AttributeError outside the try blocks, contradicting the FAIL-SILENT contract (harmless
- .claude/hooks/corrections-gate.py:107 Unparseable transcript timestamps are swallowed; the gate then skips silently (last is None) with no warning, unlike every other skip path in this file.
- .claude/hooks/pin_reinject.py:12 Docstring claims the SessionStart pin also fires for startup/clear/resume, but settings.json registers it with a plain matcher 'compact' (exact match); pin_stat
- .claude/hooks/pre-tool-guard.py:713 The v5 selftest creates a temp directory and never removes it.
- .claude/hooks/progress_gate_v2.py:201 base_epoch silently falls back to 0 when the baseline has neither ts_epoch (never written by session-baseline) nor a parseable ts, so every movement in ledger h
- .claude/hooks/session-baseline.py:87 The 7-day sweep globs every *.json in .claude/session-state and will delete state files owned by other hooks (pin_state.json, checkpoint_state.json, push_state.
- .claude/hooks/stop-gate.py:20 The block reason says 'Tests failing' but the configured pre-commit runs no tests — only formatters/checkers, two of which auto-rewrite files, so the common 'fa
- .claude/hooks/stop-gate.py:121 The pre-commit probe and the git diff have no timeout while the real run does; a hung venv interpreter holds every Stop for the full 960 s engine timeout.
- .claude/settings.json:53 All ten hook commands hardcode the interpreter and the repo path instead of $CLAUDE_PROJECT_DIR; any other checkout runs THIS repo's hooks with PROJECT_ROOT = t
- arith.py:50 ages_in() returns the same age twice when a quote matches both the 'aged N years' and the 'N years M months' regexes, producing duplicate CHECKED lines and infl
- audit.py:102 The 'CONFIRMED with no event' check matches events by person_ahn only, so people whose events are keyed by person_id are over-reported.
- build.py:124 `id_for_label` mints (and persists) a new P-number before the code checks whether a person of that name already exists, burning an id each time an event's perso
- build.py:446 database.html is written without newline='\n' (unlike the GEDCOM/persons_joined writes three lines apart that explain why LF matters) and VALIDATION.txt without
- build.py:483 The living-person suppression check omits 'marriage', and persons_joined.json (deployed as record/persons_joined.json) is not suppressed for living people at al
- crop.py:91 B904: raise inside an except clause without `from`; no runtime effect (SystemExit prints no traceback) but fails ruff --select B.
- generate.py:283 The revision number stamped on every card is derived from the frozen shell and the shell is always restored, so 'rebuilt Rev 188' is a constant, not a revision 
- glyph.py:154 compare() silently skips references whose png is missing; on this workspace record/glyphs/ does not exist and all 5 refs in record/glyph_refs.json point to it (
- harvest.py:46 extract_P() (and the two inline copies in generate.py) fall off the end when the array never closes, producing None/NameError instead of a clear abort.
- htr.py:82 If neither font path exists, f stays None and PIL's bitmap font is used silently - the comment two lines above names this as making the control 'fail for the wr
- htr.py:95 The control passes at 2 of 3 words; 'and' is almost always present in TrOCR output, so the control passes with either discriminating surname missing - the very 
- netlify.py:148 Deploy polling is capped at 60 x 2 s = 120 s; a deploy still processing at that point is reported as NOT live with exit 1, which publish.py then escalates into 
- ocrcheck.py:67 tesseract_cmd() calls sys.exit() inside a library function that publish.py imports; SystemExit is not an Exception, so both of publish.py's `except Exception` g
- ocrcheck.py:77 Fixed temp filename shared by every run; two concurrent ocrcheck/publish processes overwrite each other's image between save and the tesseract read.
- ocrcheck.py:80 text=True without encoding relies on PYTHONUTF8=1 from the Claude harness; outside it Windows decodes tesseract's UTF-8 as cp1252, mangling umlauts so German to
- publish.py:178 The record sync copies dotfiles (.tool_hashes.json, .last_scorecard.json) into both public trees; both are rewritten after the sync, so the published copies are
- publish.py:342 Several ok() lines print unconditionally after the loop that may have called fail() for the same check, so the console shows 'FAIL ... / ok all N people present
- publish.py:353 The gallery count message assumes image_pending sources are a subset of imaged; measured overlap is 0 (on_server=256, image_pending=22), so the line reports 234
- rules/checks/check_cutoff_lock.py:45 A fixture-only sentinel value in production code disables the whole cutoff lock.
- rules/checks/check_exhaustion.py:41 Check T carries its own hard-coded media cutoff instead of reading policy.cutoffs.media_number_after; publish.py calls it without the policy value.
- rules/checks/check_negatives.py:213 evaluate_event_claims compares event ids as strings while every other cutoff comparison parses the integer.
- rules/checks/check_route_log.py:35 Media-number regex accepts exactly three digits, so check P silently stops applying at media/1000.
- scratch/INFRASTRUCTURE_DEBTS.md:7 Debt number 25 is assigned twice: this file's '25. report open-questions never run' collides with the record lane's '25. THE TRANSCRIPTION BRACKET CONVENTION IS
- scratch/ftdna_discover.py:6 Indexes bw.status()['pages'][0] unconditionally; status() returns {'up': False, 'profile': ...} with no 'pages' key when Chrome is down, and an empty list when 
- scratch/ftdna_pull.py:140 totalCount is used as an int loop bound without a None check.
- scratch/g12_bands.py:93 Writes a fabricated 'lines' value (answer length // 40) into scratch/read_log.jsonl under the same key that scratch/tk_pipeline.py writes real line counts to; 6
- scratch/g12_followups.py:155 QUAD_Q_1930 already ends with NOT_HERE (line 142) and the three 1930 jobs append NOT_HERE again, so the instruction sentence appears twice in the prompt.
- scratch/german_batch9.py:69 Post-batch coverage check shells out with bare `python` (not sys.executable / the venv) and a POSIX `|| true`, which cmd.exe does not understand.
- scratch/levi_1910.py:6 str(bw.read_text(...)) stringifies the dict browser_worker.read_text returns, so the scout output is a repr with escaped newlines; the .replace('\n',' ') on lin
- scratch/n11/fold_rv.py:105 No idempotency guard: every append (reading note, source caption, event note, C067 note/resolves_if) runs unconditionally, so a second run duplicates whole para
- scratch/n2/record_n2_fix.py:70 Seven sub() calls search for a needle containing a literal quote-newline-quote (a source-concatenation artifact) that can never occur in the JSON, so they are n
- scratch/n3/register_n3_neg.py:29 look.note is called twice per page, the first with shown_px=None (the comment on the next line admits it), so the look log gets a useless duplicate entry for un
- scratch/n5/test_pad.py:1 Neither fixture test (test_pad.py, scratch/lock_test.py) is wired into rules_gate.py, verify_all.py, pre-commit or any hook; a regression in pad_region/local_cr
- scratch/n5/test_pad.py:33 The test is real (12 can-fail checks, exit code) but its comment mis-derives the expected pad: round(90*0.35) is 31 (float 31.499999999999996), not 32; the expe
- scratch/night1/rb_probe.py:13 Treats browser_worker.read_text() as a string, but it has returned {"chars", "text"} since commit 7f960ec (4 Sep 23:03, before this probe ran on 5 Sep); rb_logi
- scratch/night2/register_night2_a.py:19 Evidence images are re-encoded (JPEG quality 95) instead of byte-copied, so media/346-352 are a lossy generation away from the capture the readers saw and the r
- scratch/prep_de/ask_fable_13sep.py:64 KeyError on a fresh ask entry: setdefault creates the '1' dict without a 'runs' key and then indexes ['runs']
- scratch/prep_de/cut_hblock_crops.py:82 Re-parses the PAGE XML once per wanted token and re-opens the frame once per hit inside an already-open image context
- scratch/prep_de/pull_0017.py:18 Repo location hardcoded under HOME instead of derived from __file__, and the read_log entry discards the docId it just used
- scratch/prep_de/wait_pull.py:72 Blanket except inside a 20-minute poll swallows 401/403/404 and JSON errors; token is re-minted only on local expiry, never on a server 401 (tk_broker does both
- scratch/register_4sep_fixes.py:186 Appends to p['source_ids'] without the `or []` guard every neighbouring line uses.
- scratch/register_batch3_night.py:73 Guards on a hard-coded id ('E0246') but assigns a dynamically computed one (max+1), and the reading ids at lines 155/160 hard-code E0246/E0247 - the three only 
- scratch/register_batch7_index.py:24 Media is written (and re-encoded) before the 'already registered' assertion on line 28, so the guard fires only after the side effect.
- scratch/rt20/stage_blind.py:19 Deletes the whole blind-package output directory on every launch (stage_blind2.py:10-11 identical), against the standing 'never rm -rf an output directory on la
- scratch/s1880_bands.py:75 Two worker threads append to scratch/read_log.jsonl outside the LOCK that protects the results file, and with a third read_log schema (file/band/y/ts/run) besid
- scratch/tk_pipeline.py:43 _log_read swallows every exception, so a failed append to scratch/read_log.jsonl (locked file, encoding error, disk full) silently loses the read record that th
- scratch/tray_reconcile.py:37 Opens every scratch entry whose name contains 'batch' (not only .py), which today includes german_batch.log and nara_batch1_manifest.json and would raise on any
- tools/build_work_ledger.py:121 max() over an empty generator if every file of a crop group is missing on disk.
- tools/certify.py:128 qnum <= 0 indexes from the end of the question list instead of being refused.
- tools/certify.py:322 The printed crop.record command embeds the transcript inside a double-quoted shell string with triple single quotes; any quote or backslash in the reading break
- tools/ledger_status.py:16 Absolute Windows path hardcoded (also close_print.py:27) while every other tool derives ROOT from __file__.
- tools/mcp_doctor.py:93 For the user scope the .agents shadow check resolves to ~/.zcode/.agents/mcp.json, not the ~/.agents/mcp.json the message names.
- tools/night_run.bat:1 The batch file has LF-only line endings; cmd.exe label scanning (`goto :commit_and_exit`, `goto :no_allowlist`) is documented as unreliable for LF-only files wh
- tools/night_run.bat:41 Log names are derived from the locale-dependent %DATE% ('Mon 09/14/2026'), producing weekday-first names with spaces that do not sort chronologically and change
- tools/night_run.bat:92 The 'positive' probe verdict is a substring match for QUIET or ACTIVE anywhere in the model's reply, so a denied model that paraphrases the expected verdict ('t
- tools/reading_engine.py:26 The module docstring (which IS the --help text) shows a --control syntax that the parser does not accept.
- tools/reading_engine.py:122 _locked writes the holder PID into the lockfile but never checks it, so a lock left by a killed process blocks every later ledger write for 120 s and then raise
- tools/review_pack.py:171 Package numbering counts every non-`_key.json` entry in out/_tmp/review, including 5 stray RV0xx.txt transcripts, so the next package would be PKG032 while the 
- tools/server_selftest.py:16 The server is spawned at module import before any argument handling; there is no --help, so the documented/mcp_doctor-recommended invocation cannot be inspected
- tools/session_start.py:84 The scorecard is opened without an encoding (the only such open in the file); it is ASCII today (90 bytes, 0 non-ASCII) so no failure now.
- tools/set_gate_cutoffs.py:81 policy.json is written with a plain json.dump plus a second open() to append a newline (non-atomic, two writes) and the backward-move check swallows ValueError 
- tools/set_night_hour.ps1:10 String interpolation does not invoke `.ToString('00')`, so the confirmation message prints the literal method call (e.g. 'at 4:7.ToString('00')').
- tools/status_dashboard.py:76 The in-app cron fallback reports `tasks[0]` rather than the task whose prompt is the night run; correct today only because scheduled_tasks.json holds exactly on
- tools/tk_broker.py:125 Duplicate guard compares the raw argument string, so the same image spelled differently (absolute vs relative, / vs \) is not detected and can be paid for twice
- tools/tk_broker.py:146 Content type is hard-coded to image/jpeg although safe_stem accepts .png and PIL opens anything.
- tools/tk_broker.py:234 401 detection sniffs the exception repr for the substring '401'.
- tools/vault.py:57 fetch() converts any keyring backend failure into (None, None), which callers report as 'NOT STORED' / 'no vault credentials — run vault.py set'.
- tworead.py:89 save_reading() writes record/tworead.json with a bare json.dump on an unclosed handle: not atomic, no lock, no fsync - a crash mid-write truncates a record/ fil
- tworead.py:126 Default output path is a POSIX /tmp path; on Windows Python resolves it to C:\tmp, which only happens to exist on this machine.
- verify.py:100 `--manifest` without a path raises IndexError; any other unrecognised argument (including --help) silently runs the live network verification.

### 3d. Refuted (kept for the record; NOT to be fixed)
- [bug/correctness] .claude/hooks/checkpoint.py:70 Untracked directories under a durable prefix show up in porcelain as `?? dir/` and are `git add`ed wholesale - a directo -- refuted: Reproduced the mechanism (line 70 matches `?? scratch/mcp_crops/ctrl_x/` and line 164 adds the directory; b0ab6ab = 70 files), but this is the documented purpos
- [bug/correctness] .claude/hooks/checkpoint.py:152 maybe_push records the push timestamp before attempting the push (a failed push is not retried for 10 minutes) and alway -- refuted: Reproduced: line 152 writes the timestamp before line 155 pushes, and line 155/177 hardcode main. But the proposed fix is riskier than the defect: with the time
- [slop/dead-code] .claude/hooks/session-baseline.py:71 person_ahns, negatives_hash, identities_hash and routes_count are computed (three record/ JSON loads per SessionStart) f -- refuted: The fields are computed at :64-74 as quoted and v2 reads only porcelain/head/ts (progress_gate_v2.py:112-113,201-204), but the proposed fix breaks a documented 
- [slop/pattern-drift] no_guess_audit.py:29 Two different files are both called read_log.jsonl: look.py appends record/read_log.jsonl (published, checked by integri -- refuted: Reproduces (no_guess_audit.py:29 `READ_LOG = os.path.join(SCRATCH, 'read_log.jsonl')`, look.py:45 `LOG = os.path.join(ROOT, "record", "read_log.jsonl")`), but t
- [bug/correctness] crop.py:95 record() silently replaces any existing reading with the same reading_id - the 'quietly replace the first reading with t -- refuted: Line confirmed (crop.py:95 `rows = [r for r in rows if r.get("reading_id") != reading_id]`), but upsert-by-reading_id is the deliberate design, not a defect: gl
- [bug/correctness] rules/checks/check_attribution.py:40 name_present is a raw substring test, so a `named` attribution passes when the name tokens occur inside other words. -- refuted: LENS 1 reproduces: check_attribution.py:40 `return (sur in txt) and (any(g in txt for g in giv) if giv else True)` is a raw substring test; name_present('Ann Le
- [slop/pattern-drift] tools/tk_broker.py:33 `os.environ['PYTHONUTF8'] = '1'` is set after interpreter start in both tk_broker (no subprocesses -> no effect) and cer -- refuted: The line `os.environ["PYTHONUTF8"] = "1"` is at tk_broker.py:33, but the identical statement appears in 14 tools/*.py files (alignment_check, atomic_json, certi
- [slop/defensive-bloat] tools/browser_worker.py:67 Six blind `except Exception` blocks (67, 78, 82, 121, 170, 187) hide the cause of Chrome/CDP failures; the readyState po -- refuted: The six `except Exception` blocks exist exactly where cited (ruff BLE001 at 67, 78, 82, 121, 170, 187 confirms), but the substantive claim that they 'swallow re
- [bug/correctness] tools/build_ledger.py:99 banned-reader dependency is a substring search for 'sonnet' over each object's whole JSON, so a note mentioning the ban  -- refuted: Lens 1 reproduces the false positive: build_ledger.py:100-102 `blob = json.dumps(obj, ensure_ascii=False).lower()`; E0290's read_by is orchestrator/opus and it 
- [bug/correctness] tools/build_ledger.py:119 An exception in the negatives check is swallowed and written into the ledger as a fake negative id inside legacy_negativ -- refuted: Code is as quoted at build_ledger.py:119-120 `except Exception as _x: overclaims = [f"(unavailable: {_x!r})"]`, but the failure path does not exist: grep across
- [slop/pattern-drift] tools/session_start.py:19 Blanket `except Exception` in the report tools versus typed `(OSError, ValueError)` in preflight_routing/atomic_json/dai -- refuted: For this file the finding refutes itself: it is explicitly 'JUDGED DELIBERATE' for session_start and proposes no change here. Reading confirms the judgment: ses
- [slop/pattern-drift] tools/night_run.bat:74 The 14-entry tool allowlist exists verbatim in two places (HKTOOLS and the paste-ready settings block) and the settings  -- refuted: The duplication is real (line 74 HKTOOLS vs settings_permissions_block.json:21-34; .claude/settings.json has no 'permissions' key), but it is a documented, deli
- [slop/dead-code] tools/night_run.bat:51 Both powercfg /requestsoverride calls can never take effect: the task is registered without -RunLevel Highest, so they p -- refuted: Lines 51 and 142 verified, register_night_task.ps1 has no -RunLevel Highest, and every night log carries the elevation error twice, so the calls are inert. But 
- [slop/pattern-drift] tools/night_run.bat:43 PYTHONUTF8 is forced four different ways across the subsystem (bat env, runner.ps1 env + PYTHONIOENCODING, settings.json -- refuted: Reproduce: all four quotes are exact (tools/night_run.bat:43 `set PYTHONUTF8=1`; out/runner.ps1:13-14; .claude/settings.json:4; tools/preflight_routing.py:23). 
- [bug/correctness] tools/register_night_task.ps1:9 The task action has no -WorkingDirectory (task starts in %SystemRoot%\System32) and no -RunLevel Highest, so the bat dep -- refuted: Lens 1: the quoted code is accurate. tools/register_night_task.ps1:9 `$action  = New-ScheduledTaskAction -Execute "C:\Users\derek\hunter-knotts\tools\night_run.
- [slop/dead-code] scratch/night/settings_permissions_block.json:1 A committed '.json' file that is not JSON (comment banner) carrying an allowlist that was never applied; it is re-banked -- refuted: Lens 1 partly reproduces: line 1 is exactly `// PASTE-READY FIX for .claude/settings.json (12 Sep 2026, debt #34).`, the file is 36 lines of comment banner plus
- [bug/correctness] deploy/main/index.html:612 Sibling cards on the chart are drawn from a literal in the shell JavaScript, not from the database, contradicting the ge -- refuted: Lens 1: the quoted line is exactly at deploy/main/index.html:612 (`var SIBS=[{nm:"Dana Michele Hunter",yr:"living"},{nm:"Drew Morgan Hunter",yr:"living"}];`), i
- [slop/defensive-bloat] scratch/tk_pipeline.py:114 sid() and _creds() and auth_headers() each wrap file reads in bare `except Exception: pass/return None`, so a corrupt se -- refuted: The fall-through is documented design, not bloat: auth_headers docstring lines 124-125 says 'a dead refresh token never blocks work — login() runs', and tools/r
- [slop/pattern-drift] scratch/register_audit_batch3.py:26 Media ingestion is done two ways: shutil.copy (lossless, here) versus PIL re-encode at q95 (the other 11 add_media copie -- refuted: Line 26 `shutil.copy(src, dst)` is present, but in THIS file it is the correct and deliberate choice: the sources scratch/c035/08_0026.jpg and 08_0027.jpg are J
- [slop/pattern-drift] scratch/register_audit_batch3.py:129 verification_ledger override 'by' ids are free text in three styles: full engine run folder names (E0047, E0001), a bare -- refuted: Line 129 quote reproduced, but the characterisation is inverted: 'audit2-E0132-synthia-digits' is not an unanchored id — it is the real engine run target, scrat
- [bug/correctness] scratch/register_bybee_batch2.py:158 Writes a negative with a divergent schema (negative_id 'NEG-sims-hargrove-page-3sep', keys ts/question/result/next_route -- refuted: The quoted code is at scratch/register_bybee_batch2.py:158-176 exactly as described (`"negative_id": "NEG-sims-hargrove-page-3sep", "ts": "2026-09-03", "questio
- [bug/correctness] scratch/register_nara_batch1.py:59 Transcriptions are pulled by blind line-splitting the crowd-transcription markdown ('split("\n", 5)[5]'), assuming a fix -- refuted: Quote is verbatim at scratch/register_nara_batch1.py:59 (`open(WS + r"\scratch\nara_w8184\page_15.md", ...).read().split("\n", 5)[5].strip()`), repeated for 11 
- [bug/correctness] scratch/register_mehling_batch1.py:15 Uses cwd-relative paths ('record/sources.json') with no os.chdir, unlike the other 18 register scripts; same in register -- refuted: Lens 1: the quoted line is real — scratch/register_mehling_batch1.py:15 `S = json.load(open("record/sources.json", encoding="utf-8"))`, and lines 75/79/129/133/
- [slop/pattern-drift] scratch/s1880_bands.py:73 Timestamps: s1880_bands and tk_pipeline._log_read use datetime.now().isoformat(timespec='seconds') (local, no tz); tk_pi -- refuted: Quoted line is real at scratch/s1880_bands.py line 73 (and again line 77), but the drift claim does not hold as stated. The three log-timestamp writers named --
- [slop/dead-code] scratch/no_guess.py:48 Prototype of the root no_guess_audit.py (same commit 7f960ec; publish.py:211 runs the root one); this copy hard-codes RO -- refuted: Quoted lines exist (scratch/no_guess.py:19-20 `ROOT = 'C:/Users/derek/hunter-knotts'` / `CAL = ROOT + '/scratch/calibration'`), but the two load-bearing claims 
- [bug/correctness] scratch/prep_de/triage_prepped.py:94 Regenerating triage_draft.json re-applies the retired 'HUMAN EYES / Derek's eyes' doctrine that HANDOFF.md 6p#3 (14 Sep) -- refuted: Code is at the cited lines (L93 '# machine-unreadable, content-bearing -> HUMAN EYES (6p item 3)', L94 HUMAN_EYES = {'03168_01_0009L','03168_01_0013L'}, L151-15
- [bug/correctness] scratch/rt20/recover_pending.py:45 Regex match result used without a None check; the new opaque run ids (rNNNN_ts) no longer match the old '<target>__<read -- refuted: Quote is exact at scratch/rt20/recover_pending.py L45-46 (`m = re.match(r"^(.*)__(cowork-[a-z]+)__(\d{8}_\d{6})$", run_id)` / `target_id, reader, ts = m.group(1
- [slop/defensive-bloat] scratch/rt26/ft.py:53 9 files use bare `except Exception` around JSON decode / polling / PIL open and print-and-continue, hiding the failing s -- refuted: Quote is verbatim at scratch/rt26/ft.py:53-57, but the defect as described does not exist there. The try body is a single `json.loads(raw)` where `raw` is the s
- [slop/defensive-bloat] scratch/n4/anc_batch_n4.py:33 Broad except-and-continue around browser start and capture in the batch drivers, plus redundant existence asserts immedi -- refuted: Lens 1: the quote is exact at scratch/n4/anc_batch_n4.py L33-36 (`try: bw.start() except Exception as e: print('start:', repr(e))`) and the per-item handler at 
- [slop/dead-code] scratch/night2/rb_batch.py:27 sys.argv is rewritten to pass the output name to anc_capture, but anc_capture reads OUT at import time (scratch/anc_capt -- refuted: The quoted code is at scratch/night2/rb_batch.py L26-27 as cited, but the claim that the argv mutation "does nothing" is false. anc_capture.py reads sys.argv tw

### 3e. Unverified at halt (re-verification pending)
- [bug/critical/correctness] C:/Users/derek/.zcode/v2/tasks-index.sqlite:0 Enabled GLM/yolo automation (automation-b238cbc5, fires 2026-10-01T09:00:00-04:00) instructs a Z.ai-routed model to run publish.py, log in to Transkribus via th
- [slop/low/pattern-drift] C:/Users/derek/.zcode/v2/tasks-index.sqlite:0 The 'Every 2 days' automation encodes its schedule twice (cron_expr and schedule_rule JSON) and the two disagree.
- [bug/critical/correctness] C:/Users/derek/.zcode/cli/db/db.sqlite:0 ZCode (all 78 sessions provider=glm, model builtin:zai-coding-plan/GLM-5.3) has directly edited record/*.json, run register_*.py, run publish.py --deploy, commi
- [bug/high/correctness] C:/Users/derek/.zcode/cli/config.json:28 Transkribus password stored in plaintext in the reading-server MCP env block, and it is not consumed as an env var: reading_server.py never reads os.environ; sc
- [bug/medium/correctness] C:/Users/derek/.zcode/cli/config.json:19 reading-server is registered at user level, so ZCode launches it (with the Transkribus creds) into unrelated workspaces; it always writes into the real repo's s
- [slop/low/dead-code] C:/Users/derek/.zcode/cli/config.json:9 'ancestry' MCP entry disabled since at least 3 Sep and never connected in any log.
- [slop/low/pattern-drift] C:/Users/derek/.zcode/cli/config.json:25 Transkribus auth material is kept three different ways in this home: plaintext user/password in an MCP env block that is parsed as a config file, a bearer/refre
- [bug/high/correctness] C:/Users/derek/.zcode/cli/config.json.bak-20260903:17 Superseded backup still holds a 40-char NETLIFY_AUTH_TOKEN and the Transkribus password, and documents a past image-viewer filesystem MCP rooted at the whole ho
- [slop/low/dead-code] C:/Users/derek/.zcode/cli/config.json.bak-20260903:9 Superseded server entries (netlify-mcp, image-viewer over whole home dir, npx transkribus) replaced by reading-server; kept only as a .bak but carries live secr
- [bug/medium/correctness] C:/Users/derek/.zcode/v2/setting.json:38 Full model-I/O retention is on, producing 15,973,806,723 bytes (78 files, largest 4,059,313,683 B for sess_2e3fd85e) under cli\rollout, which retains every tool
- [bug/medium/correctness] C:/Users/derek/.zcode/v2/setting.json:4 ZCode's project bindings (recentProjects, lastWorkspaceSession, all 3 automations, the local_setting permission ruleset) point at the Downloads copy that the RE
- [bug/low/correctness] .zcode/config.json.bak-20260903:1 A .bak of a workspace-level ZCode MCP config is git-tracked (and public on GitHub) although no live .zcode\config.json exists in the repo; .gitignore has no rul
- [slop/low/near-duplicate] .zcode/config.json.bak-20260903:1 Identical 331-byte file exists in the repo (git-tracked) and in the Downloads copy; neither has a live counterpart.
- [bug/low/correctness] C:/Users/derek/.zcode/v2/config.json:225 Two plaintext Z.ai API keys sit in the provider config, one (255 chars, zai-start-plan) for a provider that is disabled as not entitled.
- [bug/low/correctness] C:/Users/derek/Downloads/hunter-knotts-toolkit/README-OLD-COPY-DO-NOT-USE.txt:12 README states all automations work in the real repo and that the folder is safe to delete, but the ZCode automations are bound to this folder as their workspace
- [slop/low/ceremonial-comment] C:/Users/derek/Downloads/hunter-knotts-toolkit/README-OLD-COPY-DO-NOT-USE.txt:12 Stale statement contradicted by the automations table: automations do not 'work there', they are bound to this very folder.
- [slop/low/dead-code] C:/Users/derek/.zcode/cli/config.json.bak-20260905-visiontest:1 Backup byte-identical to the live config; adds nothing except a second copy of the Transkribus password.
- [slop/low/dead-code] C:/Users/derek/.zcode/workspace/default/disc.json:1 374,694-byte Gemini API discovery document (generativelanguage v1beta, revision 20260910) sitting in ZCode's scratch conversation workspace; nothing references 
- [slop/low/dead-code] C:/Users/derek/.zcode/v2/crash/archive/255aa7be-4a5a-4cf6-a4b9-31bf74ec3738.dmp:1 Two 35 MB Electron minidumps from 2 Sep (15:25 and 15:38 local) retained; process memory may include the loaded API keys.
- [bug/medium/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/MEMORY.md:19 Index is missing an entry for never-launch-jobs-unguarded.md, so that feedback-type rule is never surfaced at session start
- [bug/medium/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/hunter-knotts-hook-harness.md:3 Frontmatter description contradicts the body and the index: says pre-commit is not installed, body (line 16) and MEMORY.md say ARMED
- [bug/medium/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/hunter-knotts-hook-harness.md:20 States Z.ai routing lives in ~/.claude/settings.json env block and machine env; both are now clean (routing is Anthropic-direct)
- [bug/medium/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/hunter-knotts-hook-harness.md:1 The only hunter-knotts memory is filed under the C:\Users\derek project key, so hunter-knotts sessions (cwd C:\Users\derek\hunter-knotts) never load it; their m
- [bug/low/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/hunter-knotts-hook-harness.md:18 Names progress-gate.py as the second Stop hook and 'THREE gates'; live settings register progress_gate_v2.py plus corrections-gate.py and four more hooks
- [bug/low/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/derek-laptop-environment.md:18 Dangling wiki-link [[pgrep-must-not-match-itself]] — no such memory file exists
- [bug/low/correctness] C:/Users/derek/.claude/projects/C--Users-derek/memory/derek-lora-downloads-just-execute.md:35 Points to /workspace/addlora.sh as the live implementation; that script was destroyed with the RunPod volume, and this file is not in the decommission memory's 
- [slop/low/pattern-drift] C:/Users/derek/.claude/projects/C--WINDOWS-system32/memory/feedback_automate_fully.md:4 Two memory frontmatter schemas coexist: legacy top-level `type:`/`originSessionId:` (system32, April) vs current `metadata:{node_type,type,originSessionId,modif
- [slop/low/near-duplicate] C:/Users/derek/.claude/CLAUDE.md:1 Global CLAUDE.md sections restate four feedback memories nearly 1:1; both are injected into every C:\Users\derek session (double context cost)
- [slop/low/dead-code] C:/Users/derek/.claude/projects/C--Users-derek-hunter-knotts-scratch-vision-test-engine-am-1855-walker-murphy--claude-sonnet--20260904-141738:1 380 project folders (~194 MiB) from the pre-isolation reader design (cwd = scratch/vision_test/<run>); superseded by tools/reader_isolation.py Temp/hk-blind-* k
- [slop/low/near-duplicate] C:/Users/derek/.claude/projects/C--Users-derek-hunter-knotts/a137e5ae-f735-4206-ab07-d6ab36020cf3/workflows/scripts/verify-hook-harness-r2-wf_374b494b-662.js:9 FINDINGS_SCHEMA (19 lines) and the trailing merge/log block are byte-identical across all seven verify-hook-harness rounds (r1-r7)
- [slop/low/pattern-drift] C:/Users/derek/.claude/projects/C--Users-derek-hunter-knotts/b2496894-7b13-4241-b9b8-0b01b3d951f7/workflows/scripts/hk-audit-map-find-verify-wf_88235000-0b1.js:217 Map stage calls agent() directly while Find stage and verifyBatch use the halt-aware sa() wrapper, so a null from a map agent never sets `halted` and later stag
- [bug/medium/correctness] record/negatives.json:1042 Two negatives cite evidence images (media/306, media/307) that exist only in snap/main/media, are absent from sources.json, undeployed and unmanifested, while r
- [bug/medium/correctness] publish.py:873 The media-reference gate uses a loose regex that captures prose mentions with trailing punctuation as image paths; today it passes only because it scans index.h
- [bug/low/correctness] generate.py:762 41 on_server sources have thumb=None, so the gallery uses the full-resolution scan as the thumbnail: 104 <img src="media/..."> tags in database.html, 32.4 MB in
- [bug/low/correctness] generate.py:797 A phantom source (media/census_1950_ed3442_sh24.jpg, thumb mediacat/c1950_t.jpg) exists in sources.json with no file anywhere and superseded_by None; its replac
- [bug/low/correctness] snap/main/media/118_1935_article_on_Pioneer_Adam_Bouse_of_Indiana.png:1 The file named .png is JPEG data in all three trees (snap, deploy/main, deploy/share).
- [slop/low/ceremonial-comment] verify.py:18 Docstring names a manifest file that does not exist; the code reads a different one.
- [slop/low/ceremonial-comment] Claude outputs/AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md:106 The essay says its magnified crops live in audit/; no audit/ directory exists and the three crops are committed beside the essay in Claude outputs/.
- [slop/low/dead-code] integrity.py:41 Eight of the ten SEARCH_DIRS used to locate evidence images do not exist on this machine; only ROOT resolves anything.
- [slop/low/near-duplicate] bootstrap.py:123 The same inline regex for harvesting media references from HTML is pasted in bootstrap.py and publish.py (identical text, both with the trailing-punctuation def
- [slop/low/pattern-drift] record/sources.json:1 Supersession of one source by another is recorded two different ways: six sources use the superseded_by field, one (the phantom 1950 census) is superseded by a 
- [slop/low/dead-code] snap/main/mediacat/306_t.jpg:1 Thumbnails exist for the two unregistered captures (306_t.jpg, 307_t.jpg) that infra debt #29 does not mention; nothing references them.
- [bug/high/correctness] .claude/hooks/stop-gate.py:174 The gate prints a JSON block reason AND writes the real pre-commit output to stderr, but per the official hooks contract the stderr is not delivered when a JSON
- [slop/low/pattern-drift] .claude/hooks/stop-gate.py:95 Nine hooks hand-roll the same stdin read with three different exception classes and inconsistent dict checks.
- [bug/high/correctness] tools/tk_broker.py:95 collect_doc closes a paid job as 'terminal-empty (blank page)' whenever the current transcript has no <TextLine>, without distinguishing 'HTR has not run yet' f
- [bug/medium/correctness] tools/tk_broker.py:226 _remint() delegates to mint_token.mint(), which rewrites ~/.zcode/tk_tokens.json non-atomically — the exact truncation race tk_pipeline._atomic_tokens_write was
- [bug/low/correctness] tools/tk_broker.py:51 load_journal silently drops any unparseable journal line; the journal is the credit ledger and the duplicate-submit guard, so a corrupted row makes a paid job i
- [bug/low/correctness] tools/tk_broker.py:86 doc_state reads the transcript's `state` key; the TrpTranscriptMetadata field is believed to be `status` (the code never branches on it, so the only visible eff
- [slop/low/pattern-drift] tools/tk_broker.py:175 Timestamps: the journal stores both an ISO local `ts` and an epoch-seconds `submitted_ts`; tk_pipeline stores epoch-milliseconds (`exp`, session `ts`); reading_
- [slop/low/pattern-drift] tools/tk_broker.py:207 cmd_collect calls collect_doc directly with no auth recovery, while cmd_reconcile calls _collect_with_remint (401 -> re-mint -> retry) plus a proactive re-mint 
- [slop/low/ceremonial-comment] tools/tk_broker.py:11 Module docstring claims 'Reuses the PROVEN machinery in scratch/tk_pipeline.py (S3 upload + doc registration …)' but the upload/registration code is copied, not
- [bug/high/correctness] scratch/tk_pipeline.py:69 token() refreshes with client_id 'transkribus-webui-app', but the refresh tokens on disk are minted by mint_token.py under client 'transkribus-api-client' (HAND
- [bug/medium/correctness] scratch/tk_pipeline.py:132 auth_headers() silently falls back to the JSESSIONID cookie when the Bearer token is within 120 s of expiry, and HANDOFF §1 records that cookie auth 'gets 401 o
- [bug/medium/correctness] scratch/tk_pipeline.py:193 read_image's poll loop swallows every exception, including 401/403 from a dead token or session, so an auth failure is reported after 8 minutes as 'recognition 
- [bug/low/correctness] scratch/tk_pipeline.py:210 _log_read is called without the doc_id it accepts although `doc` is in scope, so the read log cannot be joined back to the Transkribus document.
- [slop/low/pattern-drift] scratch/tk_pipeline.py:109 Shared auth-file writes are done three different ways: _atomic_tokens_write (mkstemp + os.replace, 53-62, with a docstring explaining why), login() (json.dump i
- [slop/low/pattern-drift] scratch/tk_pipeline.py:47 Four HTTP wrappers for the same concern: tk_pipeline._req returns (status, bytes) and none of its 8 call sites use the status (ruff RUF059 x8); tk_read.api sys.
- [slop/low/pattern-drift] scratch/tk_pipeline.py:90 Three credential-sourcing mechanisms for one service: _creds reads ~/.zcode/cli/config.json mcp.servers.reading-server.env; mint_token.mint duplicates that read
- [slop/low/pattern-drift] scratch/tk_pipeline.py:16 The ~/.zcode path expression `os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), '.zcode', ...)` is repeated at lines 16, 86, 87 and twice in 
- [slop/low/dead-code] scratch/tk_pipeline.py:65 token() — the refresh-token path the module docstring (lines 2-3) presents as the auth model — is broken by the client-id mismatch and superseded by mint_token;
- [slop/low/ceremonial-comment] scratch/tk_pipeline.py:81 Stale comments contradict the code and the later record: 81-84 says 'The legacy session login is the robust primary now' while auth_headers prefers Bearer and H
- [slop/low/defensive-bloat] scratch/tk_pipeline.py:43 Blanket excepts that hide real failures: _log_read `except Exception: pass` (43-44) loses the audit log silently; _creds (95-96) turns a JSON/shape error into '
- [bug/high/correctness] tools/reading_server.py:158 transkribus_read is the synchronous, unjournaled, uncapped credit-spending path that CLAUDE.md never-rule 8 forbids ('use tools\tk_broker.py ... never the sync 
- [bug/medium/correctness] tools/reading_server.py:93 kws_search restricts the search with a `collId=` query parameter that the live WADL does not define for search/fulltext (params: query, type, start, rows, filte
- [bug/low/correctness] tools/reading_server.py:170 transkribus_read uses the raw `title` as the output filename (no safe_stem), unlike tk_broker.collect_doc; a title containing '/', ':' or '?' writes outside tk_
- [bug/low/correctness] tools/reading_server.py:191 page_witnesses parses PAGE XML with a lazy DOTALL regex; a TextLine whose Unicode element is self-closing or absent lets the match run into the next line's Unic
- [slop/low/ceremonial-comment] tools/reading_server.py:80 health_check reports the auth model as 'session cookie (self-healing login; …)'; sid() never re-logins on a stale session (tk_pipeline 113-120 only logs in when
- [slop/low/unnecessary-abstraction] tools/reading_server.py:166 `known` maps each model id to itself (579509->MODEL=579509, 27457->KURRENT_SPEC=27457, 37789->EARLY_KURRENT=37789) and falls back to the input; the result is al
- [slop/low/hollow-test] tools/reading_server.py:73 health_check hard-codes `"ok": True`, so server_selftest.py's third step (`expect("health_check", '"ok": true' in txt)`) can only fail if the process dies; toke
- [bug/low/correctness] netlify.py:90 resolve_site reads only the first page of GET /sites?filter=all; the spec paginates with page/per_page, so an account with more sites than one page silently 'fi
- [bug/low/correctness] scratch/tk_read.py:142 Dead client with two MISMATCHes against the live Processing API spec (transkribus.eu/processing/v1/openapi.json): the model must be sent as config.textRecogniti
- [slop/low/dead-code] scratch/tk_read.py:1 Superseded file still on disk: no importer or caller in the repo, zero .alto.xml outputs among 908 result files, targets processing/v1 with an undocumented body

## 4. AI-slop audit findings  (Phase 2, VERIFIED)
Confirmed slop by category: {'ceremonial-comment': 30, 'dead-code': 73, 'defensive-bloat': 32, 'hollow-test': 11, 'near-duplicate': 56, 'pattern-drift': 67, 'unnecessary-abstraction': 7}

### ceremonial-comment
- .claude/hooks/armed-check.py:14 Stale pointer: the routing refusal gate did land, in pre-tool-guard.py, not in rules/. | fix: Update the sentence.
- .claude/hooks/checkpoint.py:13 Stale docstring: the enumerated durable prefixes contradict the DURABLE tuple (14 entries incl. tools/, .claude/hooks/, CLAUDE.md, NEXT_SESSION.md, whole scratch/mcp_crop | fix: Replace the enumeration with 'paths under DURABLE (see below)'.
- .claude/hooks/pin_reinject.py:12 Docstring says the SessionStart pin also fires for startup/clear/resume; settings.json restricts it to matcher 'compact'. NEXT_SESSION.md:183 says 'hourly'; code is 30 mi | fix: Fix the docstring and the NEXT_SESSION.md table row.
- .claude/hooks/pre-tool-guard.py:824 `_scan_segment` is a module-level function whose entire body is indented 8 spaces (a nested function hoisted out without re-indenting), which reads as if it were still in | fix: Re-indent to 4 spaces; drop the trailing `.resolve()`.
- .claude/hooks/progress_gate_v2.py:17 Stale docstring contradicts the code and settings: it says stop_hook_active still allows and the engine cap is eight; the code blocks on stop_hook_active (161-176) and th | fix: Rewrite the contract paragraph to match v2.1 + the 14 Sep scope-first order.
- .claude/hooks/session-baseline.py:4 Docstring names the unregistered v1 gate and describes slot semantics v2 does not use. | fix: Rewrite for v2 (porcelain + head + ts_epoch only).
- NEXT_SESSION.md:210 Stale documentation: the procedure file still states HK-Night runs night_run.bat nightly, while the task is not registered and the only live scheduler is the in-app cron  | fix: Record in NEXT_SESSION.md and INFRASTRUCTURE_DEBTS.md when/why HK-Night was removed and which scheduler is authoritative; re-register only a
- bootstrap.py:90 Stale comments justify the shell-stripping step by render_main.py, which no longer exists (generate.py:5 says it replaced it; the file is absent). generate.py never reads | fix: Rewrite the comment to name generate.py and state the actual reason the sourced blocks are stripped (so a shell refreshed from a live page c
- crop.py:67 Stale/incorrect docstring: claims crop.py was the only record-writing tool without an atomic write or lock; glyph.py:129 and tworead.py:89 still write record/ files with  | fix: Correct the sentence when the shared atomic writer is adopted by glyph.py/tworead.py.
- generate.py:374 Stale comment claims the shell is a pristine copy still capped at 8 columns; the shell is a previously generated page carrying every furniture patch, which is why some pa | fix: Rewrite the comment to state that the shell is a generated page and every patch must be idempotent; this is the WHY behind bug #4.
- no_guess_audit.py:13 Docstring claims the script 'enforces all four' rules including 'read log is append-only', but rule 3's check is only JSON-parseability per line; nothing detects truncati | fix: Either implement the claim (compare line count/hash of the log against the last checkpoint written by .claude/hooks/checkpoint.py; cross-che
- publish.py:522 Stale comments contradict the code: 'Same three self-referential files' lists two; 'Verify reads; it does not rewrite' is false; 'and re-hash it into itself' describes a  | fix: Delete 1018; rewrite 522 to name the actual rule (dot-files skipped at 521 plus these two); fix 897-900 once verify mode is made read-only.
- rules/checks/check_identity.py:23 Docstring rule 3 contradicts the code (caption/transcription only vs code also tokenizing the source id). | fix: Fix whichever side is wrong (see bug on line 94).
- rules/fixtures/gates/events_fixture.json:21 Confused fixture note left mid-thought. | fix: Replace with `"note": "clean control: ID901 covers (46, media/401)"`.
- rules_gate.py:13 Stale docstrings/inventory text: rules_gate.py names 7 of the 11 proven checks; rules.json still says the gate 're-runs the three fixture-proven checks'; R6 says 'once wi | fix: Update the docstring to 'every entry in FIXTURE_PROOFS (11 checks)'; refresh rules.json note/R6/R8 text (record edit - Opus lane, record own
- scratch/bg_nara_8184.py:2 Stale or musing comments that contradict the code: bg_nara docstring says it 'identifies pages not already saved' but `saved` is never used; fs_marr.py:15 promises a spou | fix: Delete the musings; make the docstrings state what the script actually does (bg_nara: 'downloads catalog items 33-34').
- scratch/n11/register_rt28.py:75 Register scripts on disk carry text later corrected in the record by fold scripts, with no marker that they are frozen snapshots; a reader of the script sees the wrong cl | fix: Add a first-line banner to every register_*/record_* script: 'SNAPSHOT - do not re-run; superseded by <fix scripts>'; or archive them after 
- scratch/prep_de/triage_prepped.py:5 Stale comments/docstrings that contradict the code: triage_prepped claims to read record/work_ledger.json (it reads scratch/triage_dump.json only); ask_fable_13sep claims | fix: Fix the three comments; archive ask_de1777.py (superseded by certify_steps.json step 1, whose question text is the governed copy).
- scratch/register_audit_batch3.py:90 Nonsense expression that evaluates to [] dressed up as logic. | fix: attached_to=[].
- scratch/tk_pipeline.py:135 Stale docstrings contradict the code: read_image says 'default: Kurrent specialist' while MODEL=579509 Titan is the default (line 26 explains why); line 142 names a skip- | fix: Correct the three docstrings when the module moves to tools/.
- tools/alignment_check.py:5 Stale docstring: claims four canary files including deploy_manifest.json; CANARIES lists three and deploy_manifest.json is never checked. | fix: Either add deploy_manifest.json to CANARIES (if it is deployed) or correct the docstring to three.
- tools/browser_worker.py:8 Docstring API map is stale: lists `ensure()` (does not exist) and `screenshot(path)` (real signature is screenshot(name) writing into scratch/browser_shots); omits evalua | fix: Regenerate the map from the actual public functions.
- tools/build_work_ledger.py:13 Docstring claims rebuilds never lose manual `set` values, but only certified/deployed survive (line 193/201); `set --status registered` or `--status prepped` is silently  | fix: State exactly which fields survive, or make set --status refuse values that the derivation will overwrite.
- tools/close_print.py:71 f-string with no placeholders (pyflakes), and six E702 semicolon one-liners in build_work_ledger.py (225, 229, 233, 240, 252, 263) — cosmetic only. | fix: Drop the f prefix; split the semicolon lines.
- tools/daily_check.py:5 Docstrings that contradict the code: daily_check claims callers and an obeyed BLOCKERS file that do not exist; night_owner's docstring and QUIET line omit the 12 Sep reco | fix: Rewrite both to state what is measured; fix NEXT_SESSION.md:195 in the same commit.
- tools/fan_out.py:17 Stale usage comment: '--tier scan = no controls', but tier never changes control handling; it only decorates the run id, record and results filename. | fix: Drop --tier (single behaviour) or make 'scan' actually strip controls and say so in the record.
- tools/git-hooks/commit-msg:24 Two consecutive comments state the same rule with the same example; `msg.splitlines()` is computed twice on line 17. | fix: Keep one comment; `lines = msg.splitlines(); subject = lines[0] if lines else ""`. Re-run install.sh after editing so .git/hooks stays ident
- tools/queue_ledger.py:5 Docstring overclaims: 'validates every closure against the live record' — the validation is id existence only (see high bug at line 78). | fix: Either implement the slot/person validation or say 'checks the id exists'.
- tools/reader_isolation.py:8 Stale docstring contradicts the code: it promises --bare isolation, the implementation explicitly does not pass --bare. | fix: Rewrite lines 6-9 to describe the real mechanism (temp-dir cwd only; --bare unusable because it skips credentials).
- verify.py:18 Stale docstring and error text: the docstring names record/MANIFEST.json and the error says 'run build_manifest first', but the constant is deploy_manifest.json and the C | fix: Update both strings to `record/deploy_manifest.json` and `python verify.py --manifest deploy/main`.

### dead-code
- .claude/hooks/armed-check.py:20 Unused import and unused parameter. | fix: Remove both.
- .claude/hooks/pin_reinject.py:30 `os.environ["PYTHONUTF8"] = "1"` at import time cannot change the already-started interpreter's encoding, and settings.json already sets it for every hook; all file I/O u | fix: Delete the four lines (child processes still inherit the settings env).
- .claude/hooks/pin_reinject.py:89 Fallbacks to an env var and a payload field the engine never provides. | fix: Use hook_event_name and source directly.
- .claude/hooks/pre-tool-guard.py:799 bash_write_offenses takes a `segments` argument it immediately overwrites; the caller's precomputed split is discarded. | fix: Drop the parameter and update the call site.
- .claude/hooks/progress-gate.py:1 v1 progress gate is unregistered and superseded; it stays on disk only as a 'REVERT' path named in v2's docstring, and it carries the fail-open patterns v2 was written to | fix: Delete progress-gate.py (git history keeps it); change v2:21 to 'REVERT: git checkout ccad10e -- .claude/hooks/progress-gate.py'; then drop 
- .claude/settings.json:49 MultiEdit is a legacy tool absent from the current tool list; it survives in both matchers, pre-tool-guard's FILE_TOOLS and checkpoint's edits handling. | fix: Drop MultiEdit from the matchers and the two hooks (the docs note the unanchored regex `Edit` already matches `NotebookEdit`, so `Bash|Edit|
- .claude/settings.json:95 settings.json wires progress_gate_v2.py; the superseded .claude/hooks/progress-gate.py (v1) is still on disk and still referenced by session-baseline.py's docstring. | fix: `git rm .claude/hooks/progress-gate.py` (history keeps it for the REVERT note in v2) and fix the session-baseline docstring.
- arith.py:65 `note` and `text` are built and never used; years_in and ages_in are called on q only. | fix: Delete both lines (or, if the intent was to check notes too, pass text - a behaviour change to decide deliberately).
- audit.py:11 Unused imports across the subsystem: audit.py sys, defaultdict; completion.py sys, Counter; no_guess_audit.py math; bootstrap.py hashlib. | fix: Remove the six unused names (ruff --fix F401 handles all of them).
- bootstrap.py:155 `ok` is assigned three times and never read; `problems` is the real signal. | fix: Delete the three `ok` assignments.
- build.py:21 Unused names: `hashlib` import (:21, F401); loop variable `pid` (:146, B007); `_pending` list computed and never read (:478); integrity.py unpacks `_thin, _cov` (:678), ` | fix: Remove `hashlib`; `for p in extra.values():`; delete `_pending` or print it in the report as the comment at :469-474 promises ('counted and 
- crop.py:123 `import tempfile` inside regenerate() re-imports a module already imported at line 36; `import time as _time` at line 81 is a mid-function import for no reason. | fix: Delete line 123; move time to the top-level imports.
- deploy/main/index.html:561 A top-level GEN label array in the shell script is never read; the only `GEN[...]` use is inside the find IIFE, which declares its own GEN. | fix: Remove from both snap shells.
- generate.py:380 A literal replace for the colOf cap immediately follows a regex that already matches any cap value; the literal can never match after the regex ran. | fix: Delete 380-381.
- generate.py:380 A literal colOf replace immediately follows a regex that already matches any cap value, so it can never change anything. | fix: Delete L380-381.
- generate.py:698 `find_html` is assigned inside the zoomctl block and then unconditionally reassigned at 739 before its first use; the 698-701 literal is never read. | fix: Delete lines 698-701.
- generate.py:698 `find_html` is assigned inside the zoomctl-insertion branch but never used there; the real assignment is at L739. | fix: Delete L698-701.
- generate.py:797 A one-time media path rename for the 1950 census is still applied on every build; neither string occurs in the shell or output any more. | fix: Delete; if a migration record is wanted, note it in record/log.md.
- generate.py:797 Two one-off filename patches target strings that no longer exist in the shell. | fix: Delete L797-800.
- glyph.py:67 Unused imports: `sys` (line 67) and `numpy as np` inside _score (line 95). | fix: Remove both (ruff --fix).
- htr.py:141 A dead ternary branch names an undefined variable (F821), plus unused imports `os` (39) and `Image` (101). Measured: NOT a crash - the compiled expression loads only `s`. | fix: `{s!r}`; delete `import os` and `Image` from the lines() import.
- ocrcheck.py:171 Loop variable `agree` unused (B007). | fix: `for sid, _agree, d in flags:` or print the agreement, which would be useful.
- ocrcheck_result.txt:1 Stale 4 Sep redirect of ocrcheck.py stdout (21 sources; sources.json is far larger now); no code reads or writes it; git-tracked despite .gitignore:8 listing it. | fix: `git rm --cached ocrcheck_result.txt` (keep the .gitignore line); publish.py prints the live result every run.
- out/_tmp/orig_night_run.bat:1 A pre-12-Sep copy of night_run.bat sits in out/_tmp (ignored, untracked), superseded by two later versions in git history. | fix: Delete it; git has the original.
- publish.py:33 Duplicate and mid-file imports: os re-imported as _os, hashlib as _hl, re as _re, time as _time, plus html and Counter imported mid-script. | fix: Hoist all imports to the top (json, os, re, subprocess, sys, shutil, hashlib, urllib.request, tempfile, datetime, time, html, collections.Co
- publish.py:747 _impossible is computed from sweep output and never read. | fix: Delete the two lines (sweep's own exit code already drives the gate).
- publish.py:888 Parity check still exempts a .netlify/ state directory that no deploy tree contains (leftover from the CLI-deploy era; ls -a deploy/main shows none). | fix: Drop the .netlify clause and the comment sentence about it.
- record/VALIDATION.txt:2 Superseded file: committed Sep 4 with content dated 2026-09-01 (138 people) while the live report is out/VALIDATION.txt (162 people, 2026-09-14); the pipeline ships out/  | fix: Either copy out/VALIDATION.txt into record/ next to lines 171-174 (like the .ged) and then drop it from the exclusion sets, or git rm it and
- rules/HOOK_INSTRUCTIONS.md:1 A completed 4 Sep work order (wire rules_gate.py into publish.py) misfiled under rules/ with a name that suggests Claude Code hooks; both changes are applied and one of i | fix: Move to NEXT_SESSION_ARCHIVE/ (or delete; publish.py:103 references it only as provenance) and rename so it cannot be mistaken for hook docu
- rules/checks/check_negatives.py:207 Local `cut` computed and never used (F841). | fix: Delete line 207.
- rules/checks/check_negatives.py:245 Loop variable `nid` unused (B007). | fix: `for st in report.values():`
- rules/checks/check_review.py:94 Loop variable `r` unused (B007); `re` imported and never used (F401, line 36). | fix: `for eid_, _, why in void:` and drop `re` from the import.
- scratch/anc_capture.py:88 Lines 88-98 recompute `base`/`qs` from the observed tiles / descriptor URL with a block byte-identical to lines 52-61 (diff: one comment); the second pass can only reprod | fix: Delete lines 88-98 (keep the 'tile base:' print). This file is LIVE (NEXT_SESSION.md:43,140; imported by night2/rb_batch.py, rt26/fs_capture
- scratch/anc_refine.py:8 Unused definitions and imports left in place: anc_refine.py SET (lines 8-20) and `el` (24); bg_nara_8184.py `saved` (59-60) plus `re`,`sys` imports; g12_followups.py:154  | fix: Apply `ruff --fix --select F401,F841` to the set; delete SET, saved, the empty splat and the numpy line by hand.
- scratch/anc_search.py:1 Superseded files still on disk next to their successors: anc_search.py -> scratch/rt20/anc_search.py; anc_batch_n2.py (+n2c, n2d) -> scratch/n4/anc_batch_n4.py; integrate | fix: Move the 62 unreferenced files to scratch/archive/2026-09-0x/ (git mv) so the live recipe files (anc_capture.py, bg_matricula_fetch.py, ftdn
- scratch/fix_16_17/fix_levi_martha.py:11 22 unused imports/variables across 13 files (pyflakes). | fix: Remove; add `scratch/` to the ruff/pyflakes pre-commit scope (excluding scratch/vision_test/engine/**).
- scratch/fs_search.py:15 `X if False else Y` used to keep an abandoned code path alive as an unevaluated operand, in three files: fs_search.py:6-15 and :27-36, anc_capture.py:25-27, ftdna_browser | fix: Delete the dead operand in each (the ftdna one even contains a JS syntax error `;)` that never executes).
- scratch/nara_parse2.py:8 Loop over an undefined name hidden behind `if False` (pyflakes F821), plus `import re` inside the loop at :13; nara_parse.py/nara_parse3.py/nara_objmap.py/nara_img_probe* | fix: Delete the nara probe scripts; keep nara_capture_batch1.py (fixed per its bug) as the reproducible capture.
- scratch/night1/ask_322_324.py:1 Superseded scripts kept beside their replacements, plus session logs and stale artifacts in code directories. | fix: Move to scratch/_archive/<date>/ or delete; keep only what NEXT_SESSION names as 'the pattern' (n2/ocrtest339.py, n5/test_pad.py).
- scratch/prep_de/check_jobs.py:17 Superseded files still on disk: check_jobs.py, pull_0017.py, wait_pull.py (sync Transkribus REST with hdr()/get() copied 100%/54% - CLAUDE.md never-rule 8: 'use tools\tk_ | fix: Move to scratch/_archive/ (or delete; all are git-tracked) with a one-line pointer to the successor tool in HANDOFF.md section 4a where they
- scratch/register_batch3_night.py:23 M319 assigned twice; the first has a stray space inside the filename and is immediately overwritten. | fix: Delete line 23.
- scratch/rt26/register_rt29.py:86 register_rt29.READINGS (two entries with text None) is superseded by register_rt29b.READINGS (rt29c imports rt29b's); register_rt29b imports ten names from register_rt29  | fix: Strip register_rt29.py to the constants + add_media (rt29c needs them); remove the unused imports from rt29b.
- scratch/rt26/register_rt29b.py:13 37 unused imports across 25 files (pyflakes F401), incl. whole tools modules (crop, look) imported for nothing; plus module-level constants never read | fix: .claude/venv ruff --select F401,F841 --fix over the five dirs; delete CAT.
- scratch/tray_reconcile.py:1 v1 string-match reconciler superseded by tray_reconcile_v2.py (whose docstring says v1 over-flagged 22 targets); both remain on disk with different output files. | fix: Delete v1 (keep its output scratch/tray_reconciliation.json only if something reads it - nothing does per grep).
- scratch/verify_runsheet_12sep.py:70 An O(len(b) x len(consumed)) generator builds `work` and is immediately overwritten by the list-based masking at :72-76; `note6` at :140 is assigned and never used; `kind | fix: Delete lines 70-71 and the unused names when fixing the exit-code bug.
- scratch/walker_1908_browse2.py:6 Defines a multi-line `js` never used and a `... if False else bw.evaluate(...)` dead branch. | fix: Delete with the walker family.
- scratch/walker_cap570.py:4 The 20-file walker_1908_*/walker_* family are exploratory browser probes (many print nothing useful: walker_cap570/590 only navigate and sleep; walker_1908_browse3/url/id | fix: Delete the family; walker_bisect.py is the only one with a reusable idea (Tesseract header probe) and could be kept.
- scratch/write_handoff.py:63 write_handoff.py and write_mission.py are spent one-shots: their anchors ('## 0. FIRST ACTION OF THE NEXT SESSION', 'IMMEDIATE QUEUE (cheapest first):') and their own mar | fix: Delete both; the text lives in git history.
- sweep.py:80 `be` and `de` are unpacked from first() and never used. | fix: `b, _ = ...` / `d, _ = ...`.
- tessdata/:1 19 MB of git-tracked traineddata (deu, eng, lat, osd) that no code, script or env var references: ocrcheck.py never passes -l or --tessdata-dir, TESSDATA_PREFIX is unset, | fix: Decide explicitly: either wire `--tessdata-dir <ROOT>/tessdata -l eng+deu+lat` into ocrcheck.ocr() and re-baseline every transcribed source,
- tools/alignment_check.py:13 Two unused imports and a no-op string replace. | fix: Remove both imports; write `url = f"{base}/{c}"`.
- tools/atomic_json.py:59 read_json and append_line have zero callers outside the module; append_line is also a read-modify-replace 'append' that loses lines under two concurrent appenders. | fix: Delete append_line; either delete read_json or adopt it in the `_load` duplicates.
- tools/audit_targets.py:1 No live caller anywhere (only git-history archives mention it); its output scratch/vision_test/engine/audit_jobs.json was last written 3 Sep; its LINK_TYPES also contradi | fix: Either wire it into the audit workflow (and prune 'lead'/'method_finding') or move it to an archive directory.
- tools/build_work_ledger.py:59 which_files() is never called; `import re` (line 26) is unused; the `blob` half of record_reference_blob()'s return is assigned and never used at lines 79, 113 and 141 (t | fix: Delete which_files and the re import; have record_reference_blob return the per-file dict only.
- tools/certify.py:219 Odd non-f-string with a manual .replace('{n}', n) where an f-string is used on the surrounding lines; and rc from `sh([... 'answer' ...])` at 258 is ignored. | fix: Use an f-string; check rc != 0 before trusting runs.json.
- tools/certify.py:321 Ten f-strings with no placeholders (321,326,330-335,339,340) — pyflakes/ruff F541 noise, no behavioural effect. | fix: Drop the f prefix on those ten lines (ruff --fix F541 is safe).
- tools/daily_check.py:41 A subprocess call to `queue_ledger.py show` whose result is discarded; the number is recomputed from the JSON three lines later (show() verified read-only, so no hidden w | fix: Delete line 41.
- tools/launch_guard.patched.py:13 A 'STAGED COPY ... install over' file that is now byte-identical to the installed hook; the name and docstring describe a state that has passed. JUDGED DELIBERATE to keep | fix: Rename to tools/launch_guard.py (source of truth), docstring 'installed copy must match', add a status_dashboard line comparing sha256 of th
- tools/login_recipes.py:70 The whole `if "sso" in r:` branch (lines 70-92) is unreachable: no recipe defines an 'sso' key; it also re-imports time (already imported at line 16) and duplicates the f | fix: Delete the branch (git keeps it) or add the fold3 sso recipe it was written for; factor the fill loop into `_fill(fields, user, pw)` used by
- tools/make_control.py:358 `seen` is built from the whole manifest and never used (pyflakes); the loop below re-reads the manifest anyway. | fix: Delete the two lines (or use `seen` to skip witnesses already listed instead of the wit.exists() disk check).
- tools/mcp_doctor.py:116 `status` is computed with a fragile heuristic and never used; `scope` parameter of audit_config is never read; line 96 is an f-string without placeholders. | fix: Print `status` in the per-server line (it was clearly meant to be) or delete it; use `scope` for the .agents path fix.
- tools/negative.py:18 Unused imports flagged by pyflakes: negative.py `re`; close_print.py `time` (line 24); build_work_ledger.py `re` (line 26). | fix: Remove.
- tools/night_owner.py:88 `dirty` is filled and never read; the `os.path.isfile(running)` marker-file branch describes a runner design that never existed (runner.ps1 creates a directory, as the co | fix: Delete both; track the newest filename inside the loop instead of the second listdir+max on line 103.
- tools/reading_engine.py:41 Unused import (pyflakes) plus two unused parameters. | fix: Remove `import shutil`, drop the `entries` and `scale_hint` parameters and their call-site arguments.
- tools/reading_engine.py.bak_prepad:295 Superseded 7 Sep snapshot of reading_engine.py, committed to git (c77f76d, 8 Sep) and 497 lines on disk; the current file is this plus atomic ledger writes, pad_region/fe | fix: git rm tools/reading_engine.py.bak_prepad (history already holds it); note the commit hash in NEXT_SESSION if a pointer is wanted.
- tools/reading_server.py:26 Unused import, and a one-shot probe kept as a live MCP tool with a hardcoded base id/region. | fix: Delete `import io` and the eye_test_inline tool (the vision question it settled is answered in policy.json).
- tools/review_ingest.py:17 Five unused imports (pyflakes-confirmed). | fix: Delete them (ruff --fix F401).
- tools/review_pack.py:100 The selftest builds an unused fake-args object and 'restores' argv from a copy taken after argv was already replaced. | fix: Delete class A; move the save above the assignment.
- tools/routes.py:35 _years(p, events) never uses its events argument (it reads dates only from persons_joined); measured on the live record that no chart person currently has a dated marriag | fix: Either drop the parameter or (better) fall back to events of type birth/marriage/death for the year, which is what the signature implies.
- tools/sessions_check.py:60 The verdict if/elif chain has a redundant branch and an unreachable one. | fix: `verdict = "OUT" if out_m.lower() in low else "IN" if in_m.lower() in low else "UNKNOWN"`.
- tools/tk_broker.py:42 MIN_COLLECT_LINES and MIN_COLLECT_BYTES are defined with a comment describing a check that is never implemented; collect_doc uses `b'<TextLine' not in xml` instead. | fix: Delete both constants, or implement the check they describe in collect_doc.
- tools/tk_broker.py:69 credits_last_24h excludes rows with `duplicate_of`, a field nothing ever writes (0 of 24 journal rows have it). | fix: Remove the clause or have cmd_submit set duplicate_of when it refuses a duplicate.
- tworead.py:132 The two-read store half of the tool is superseded: record/tworead.json has never existed here, its own comment says second reads now live in the reading engine, and publi | fix: Move the engine-ledger summary (141-150) into publish.py or reading_engine, retire prepare/save_reading/compare, and update publish.py:855-8

### defensive-bloat
- .claude/hooks/pin_reinject.py:70 One `except OSError: pass` conflates 'no BREAK_GLASS' (expected, every prompt) with 'unlink/log failed' (unexpected), so the docstring's 'remove it, loudly' is silently f | fix: `if not BREAK.exists(): return` first; then let unlink/log errors print to stderr.
- .claude/hooks/progress_gate_v2.py:182 try/except OSError around Path.exists(), which does not raise for a missing file; plus the audit_breakglass blanket pass (87-88) already reported as a bug. | fix: Drop the try; rename the local `warn` string (it shadows the warn() function name used in sibling hooks).
- .claude/hooks/session-baseline.py:33 Blanket `except Exception` inside load()/sh() converts a git timeout or unreadable JSON into an empty baseline that later makes progress_gate_v2 treat every pre-existing  | fix: Catch (OSError, ValueError, subprocess.SubprocessError) and on git failure write NO baseline (the outer handler at :93 already makes the hoo
- build.py:508 The string `class="ev"` is spelled as ten chr() calls to dodge quotes inside an f-string, three lines after the same count was done plainly. | fix: `n_ev = page.count('class="ev"')` before the chk() and use it in both the condition and the detail.
- completion.py:121 applicable() is passed p.get('living') although every living person was already skipped at line 107-108; the `words` table is rebuilt on every negative_logged() call. | fix: Drop the living parameter (or the early continue) and hoist `words` to a module constant; also fix the placeholder-less f-string at 156.
- generate.py:132 The life-span guard's first disjunct is subsumed by the second (`any(c.isdigit())` implies `was.strip()` is truthy). | fix: `if was and was.strip():`
- glyph.py:99 Redundant guard: `x // 8 or 1` already yields >= 1, so the surrounding max(1, ...) does nothing. | fix: `step = max(1, (b.shape[1] - a.shape[1]) // 8)`.
- htr.py:88 `except Exception: continue` around ImageFont.truetype where OSError is the only realistic failure. | fix: `except OSError:`.
- integrity.py:266 `except Exception: OPENED = set()` swallows a failed look.py import with no message, silencing the gate it feeds (see bug); the two other blind excepts (:616 veins.json,  | fix: Catch ImportError only and emit `warn("COVERAGE", ...)` (or err, given the project's rule that a check that dies is not a check that passed)
- look.py:62 `except Exception: pass` around PIL open swallows ImportError and corrupt-image errors alike; fail-closed (unit never counts) but the reason is discarded. | fix: Catch (ImportError, OSError) and record `native_width_error: str(e)` in the entry so the log says why a page did not count.
- look.py:101 `except Exception: continue` on json.loads (also at 126-129) where only JSONDecodeError can occur. | fix: `except json.JSONDecodeError:`.
- netlify.py:135 Digest-to-path inversion is written as a three-way conditional equivalent to inv.get(r, r); the HTTP status from call() is unpacked and never used at three sites. | fix: required = [inv.get(r, r) for r in dep.get('required') or []]; unpack as _, x = call(...) or have call() return only the body.
- publish.py:830 The OCR cross-check gate reports `ok` on any exception, including a crash of the check itself, and swallows per-source exceptions. | fix: Distinguish 'ocrcheck/tesseract not installed' (print a WARN, not ok) from a crash (fail), and count skipped sources.
- scratch/fs_marr.py:16 Silencing rather than defensive: evaluate() return values discarded at fs_marr.py:16, :27, :39 (hides the setter exception), `except Exception: pass` at capture_scout_evi | fix: Print or log the evaluate return in fs_marr; narrow the pass/continue handlers to the exception actually expected (urllib.error.URLError, we
- scratch/n3/register_n3.py:30 Image.MAX_IMAGE_PIXELS = None (PIL decompression-bomb guard removed) is copied into 10 scripts; no image these scripts open approaches the default limit. | fix: Delete the line everywhere.
- scratch/obit_capture.py:22 Single-element for-loop with break, and an unused `import obit_flow` (:4) and `json` (:1). | fix: Inline the single pattern; delete the file with the obit duplicates.
- scratch/prep_de/cert_costs.py:34 Sets PYTHONUTF8 from inside the running interpreter, where it has no effect (read only at startup); every open() already passes encoding= | fix: Delete the line (or set it in the launcher / use `python -X utf8`).
- scratch/register_batch_4sep_night.py:167 Sets single_source_reason=None inside update() and immediately pops the same key. | fix: Drop the kwarg.
- scratch/register_bybee_batch2.py:153 Handles a dict-shaped negatives.json that never exists (it is a list in every other script and in the live file), then appends a placeholder dict only to pop it; register | fix: Delete lines 153-157 and 177-181; treat N as a list.
- scratch/verify_runsheet_12sep.py:113 Convoluted no-op branching: an expression-statement conditional add followed by an if/pass/else that repeats the same test. | fix: if last_full[0] == 'crop': crop_ids.add(...) else: ctrl_ids.add(...).
- tools/alignment_check.py:83 Bare `except Exception: pass` silently drops the live RESUME 'computed' line; and reading_engine._policy_readers swallows a malformed policy.json, which silently turns De | fix: alignment_check: record the failure in `lines` ('live RESUME date unreadable: <err>'). reading_engine: catch (OSError, ValueError) only and 
- tools/build_ledger.py:46 Branch for a dict-shaped sources.json that does not exist (sources.json is a list of 287 dicts; audit_targets.py:34 carries the same dead branch). | fix: src_list = load('sources.json') or []
- tools/ledger_status.py:15 os.environ['PYTHONUTF8'] = '1' set at runtime cannot change the already-started interpreter's stdio encoding; in a script that spawns no children (ledger_status) it is a  | fix: Remove where there are no children; where output encoding matters use sys.stdout.reconfigure(encoding='utf-8').
- tools/make_control.py:38 Setting PYTHONUTF8 at runtime is a no-op for the running interpreter (it is read at startup); it only reaches child processes, and in make_control/reader_isolation/alignm | fix: Remove, or replace with `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` where the actual failure (cp1252 console) was seen; kee
- tools/post_session_audit.py:80 String-sniffing JSONL for a key, with a second alternative that json.dumps output can never match; the BREAK_GLASS log is read twice. | fix: `json.loads(l).get('collected')` per row; read the log once.
- tools/preflight_routing.py:23 `os.environ["PYTHONUTF8"] = "1"` set at runtime in five files cannot affect the running interpreter (UTF-8 mode is fixed at startup); it reaches only child processes, and | fix: Remove from preflight_routing and atomic_json; in the three that spawn children pass `env={**os.environ, 'PYTHONUTF8': '1'}` explicitly (or 
- tools/queue_ledger.py:143 Redundant fallback: `or [{}]` can never be reached because the conditional already returns '' when movements is empty. | fix: prev_chain = led["movements"][-1].get("chain", "") if led.get("movements") else ""
- tools/review_pack.py:214 An existence check that can never be true hides the real defect (every citation re-copies the same image under a new neutral name). | fix: Map source id -> neutral filename once (dict), copy once, reuse; drop the exists check. Part of the decoy-leak fix.
- tools/sessions_check.py:70 Two blanket `except Exception: pass` blocks, one wrapping an `import json` inside the try. | fix: Import json at top; catch (OSError, ValueError) and print 'vault list unreadable'; let navigate errors surface as a warning line.
- tools/tk_broker.py:224 _remint inserts scratch/prep_de into sys.path on every call (every 40 docs during reconcile), growing sys.path unboundedly. | fix: Insert once at module top next to the scratch insert.
- tools/tk_broker.py:266 Outcome of collect_doc is distinguished by string-sniffing its human note ('collected' in note) rather than a return code. | fix: Return a small enum/tuple (status in {'collected','empty','pending'}, note).
- verify.py:70 `random.seed()` with no argument is a no-op (the module is already seeded from OS entropy at import). | fix: Delete the line.

### hollow-test
- .claude/hooks/checkpoint.py:230 Selftest step 1b tests a MultiEdit payload shape (`edits[].file_path`) that Claude Code never sends; the corresponding production branch (lines 101-103) is therefore dead | fix: Delete lines 101-103 and the fixture at 230-234; keep the top-level file_path test and add the real MultiEdit shape.
- .claude/hooks/checkpoint.py:264 Selftest step 5: `p == p` is a tautology (ruff PLR0124) and the remaining assertion is implied by bash_scan_paths' own filter, so the test cannot fail; on a clean tree `s | fix: Factor the porcelain loop into `parse_porcelain(text) -> set[str]` and assert on a synthetic fixture: `?? deploy/x` excluded, ` M record/a.j
- .claude/hooks/pre-tool-guard.py:688 `--selftest` exercises only the v5 additions and feeds each command as a single pre-split segment, bypassing split_segments(); the ~600 lines of deletion/write-target par | fix: Route the fixtures through `split_segments(cmd)` and add a table of must-deny/must-allow commands for command_is_dangerous() and bash_write_
- .claude/hooks/progress_gate_v2.py:255 One of the four selftest assertions is a hardcoded True, and the selftest never exercises main(), the scope check, stop_hook_active or BREAK_GLASS — precisely the paths t | fix: Refactor main(payload, env) to take the payload and paths as parameters; add fixture cases: out-of-scope + stop_hook_active -> 0; in-scope +
- build.py:68 `_check_idmap_stability` (lines 68-85) is a guard whose four conditions are unsatisfiable by construction (see bug: in-process snapshot vs additive-only mutations). | fix: Re-point the comparison at an external reference (git HEAD idmap or the last deployed persons_joined ids) so the check can fail; otherwise d
- build.py:479 A validation named 'every document exists on disk' passes with one document missing. | fix: `not missing_disk`; if one known exception exists, name it in the record (image_pending/superseded_by already exist for that).
- rules_gate.py:192 Offender proof only requires the id to appear somewhere in stdout+stderr, OK lines included, so a check that regresses on one planted violation still 'proves' as long as  | fix: Require each offender on a line that does not start with "OK" (or on a REFUSED/[X] line): `lines = [l for l in out_bad.splitlines() if not l
- scratch/INFRASTRUCTURE_DEBTS.md:161 The 13 Sep 'proof' of night_probe.ps1 used stub claude commands, so it could not fail on the one thing that failed live: PowerShell resolving 'claude' to the extensionles | fix: Add a tools/night_selftest.cmd that runs night_probe.ps1 against the REAL claude with `--version`-class prompt (max-turns 1) and asserts rc=
- tools/certify.py:414 Three selftest cases named for the eye-confirm / no-asks / no-agreement gates all use step '99', so every one refuses at `no step 99` (observed output) and the named gate | fix: Point them at a real step id with a temporary empty progress dict (monkeypatch load_prog) and assert on the refusal TEXT ('eye-confirmed con
- tools/make_control.py:337 The 'collision guard' selftest re-implements the guard loop inside the test instead of exercising main()'s loop (L434-436), so a regression in the real guard cannot fail  | fix: Extract `fresh_stamp(dirpath)` used by main(), call it from the test with the planted file, assert the returned stamp differs.
- tools/reading_engine.py:547 Two selftest cases cannot detect the regression they name: the debt-22 case's `==` clause is dead (question_leaks('transcribe it', ...) returns None) so only the `or` bra | fix: Split into two assertions (script line containing 'Court' is refused with the exact message; a clean script line passes); replace the prefix

### near-duplicate
- .claude/hooks/pin_reinject.py:36 BREAK_GLASS TTL and audit-log writing are implemented twice with different JSON schemas into the same breakglass_log.jsonl. | fix: Shared `breakglass.py` with one TTL, one `log_event(kind, **fields)`, `is_fresh()`, `consume()`; the sweep-at-start vs consume-at-stop split
- .claude/hooks/pre-tool-guard.py:465 `stripped_for(segments)` is a one-line wrapper used twice, while the identical comprehension is inlined at 521 and a third spelling appears at 814 (3 variants of 'literal | fix: Use stripped_for at 521 (or delete the helper and inline both).
- .claude/hooks/progress-gate.py:41 canon_hash(), load() and the ahn-set comprehension exist verbatim in both session-baseline.py and progress-gate.py. | fix: Removed automatically by deleting v1.
- .claude/hooks/progress_gate_v2.py:91 session_record_changes with its inner sh()/names() is a ~90% copy of progress-gate.py:54-87 (sh, porcelain_names, session_record_changes); canon_hash/load/sh in session-b | fix: One shared .claude/hooks/_hookutil.py (read_payload, run_git, porcelain_names, safe_sid, iso_now) imported by all hooks; delete v1.
- .claude/hooks/progress_gate_v2.py:100 Porcelain-name parser and session_record_changes() are copied between v1 and v2 (~95% identical); checkpoint.py carries a third variant. | fix: Delete v1 (see dead-code) and expose `porcelain_names()` from the shared helper for checkpoint.
- arith.py:79 The same regex over the same field is computed twice in one block, the second inside the per-age loop. | fix: Compute once before the loop and reuse.
- build.py:100 The 'strip the parenthetical tail from a label' regex appears three times (:100, :125, :135) plus its inverse at :139. | fix: `def bare_name(label): return re.sub(TAIL, "", label).strip()` and `def role_of(label)`; three call sites.
- crop.py:73 The 'search BASES for the image, else SystemExit' loop is copied six times (~90% identical): crop.py:73-79, crop.py:132-138, glyph.py:108-117, glyph.py:136-145, tworead.p | fix: Same find_media() helper; each site becomes one line.
- crop.py:82 The lock loop is a hand copy of tools/reading_engine.py:_locked (112-132) with drifted parameters: 60 s vs 120 s, SystemExit vs TimeoutError. | fix: Import one _locked() context manager (with stale-lock recovery) from a shared module.
- crop.py:147 The fractional-box-to-pixel crop expression is copied five times verbatim: crop.py:147, glyph.py:121, glyph.py:149, tworead.py:65, htr.py:131. | fix: `crop_fraction(im, box)` in the shared module.
- generate.py:270 The `var P = [` bracket/string-aware scanner is copied five times: generate.py:270-282 and again at 782-793 (same function!), audit.py:37-49, harvest.py:33-46, publish.py | fix: One helper `page_array_span(html) -> (start, end)` plus `extract_P(html)` in a small shared module (e.g. tools/page_array.py); generate.py c
- integrity.py:676 record/routes_log.jsonl is loaded twice through two different loaders — `check_cutoff_lock._routes` (private, returns a list) at :676 and `check_route_log.load_routes` (r | fix: Compute `_routes_path` once; load once with `check_route_log.load_routes`; pass `list(_routes.values())` to `_ck.evaluate` (confirm it only 
- look.py:69 The >2200 px spread heuristic exists in look.py:69 and view.py:45 and must be changed in both places. | fix: One `native_per_page(width, pages=None)` helper used by both.
- look.py:97 opened_units() (92-114) and under_native_units() (117-132) repeat the same 10-line read-log parse loop; only the final filter differs (~80% identical). | fix: A private `_entries()` generator; both functions become 3 lines.
- no_guess_audit.py:79 The frames JSON for every volume is loaded twice: once to count (73-76) and again inside a set comprehension to build the key set (79-81); the print at 87 also says 'no s | fix: Load each frames file once into `frames = {vol: json.load(...)}`, derive both `mapped` and the expected key set from it; make the 87 message
- publish.py:76 The `var P = [` bracket-matching scanner is implemented three times (publish.py extract_P, generate.py main() start, generate.py furniture-rev pass), ~15 lines each, ~95% | fix: One `p_array_span(html) -> (start, end)` in tools/ used by both scripts; extract_P becomes `json.loads(html[s:e])`.
- publish.py:186 12 root scripts are copied byte-identically into deploy/main/record and deploy/share/record and all three copies are git-tracked (11 commits each on publish.py, identical | fix: Derek's call: (a) retire site-as-distribution — remove the 12 copies from the sync (191) and the must-list (379-383), delete bootstrap.py's 
- rules/checks/check_exhaustion.py:44 _media_no exists twice with different regexes (check_route_log.py:34-36 `\d{3}`, check_exhaustion.py:44-46 `\d+`). | fix: Single helper using `\d+`.
- rules/checks/check_negatives.py:182 The same regex search on the same stripped string is computed twice in adjacent lines. | fix: `m = cat.search(...) if cat else None; if m and st["label"] != "STRONG": ...`
- rules/checks/check_reader_policy.py:30 `_after` is byte-identical in check_identity.py:47-49 and check_reader_policy.py:30-33 (100%); check_review.py:44-45 is a one-line forwarding wrapper around check_identit | fix: One helper (e.g. rules/checks/_common.py with _after, _media_no, load_json, load_jsonl) imported by all; callers already put rules/checks on
- scratch/anc_p2.py:8 The results-page printer (split innerText, strip, start printing after a header marker, cap at N lines) is copied 7 times with three different markers: anc_marr.py:20-32, | fix: `dump_results(marker, limit)` in a shared scout helper (or in browser_worker as `read_after(marker)`); anc_p2.py's dump() is already that fu
- scratch/anc_search2.py:8 The React-safe native value setter JS is carried in 7 files: fill() in anc_marr.py:5-10 and anc_search2.py:8-13 are byte-identical AST bodies; anc_search.py:5-23 (SET), f | fix: One `set_value(selector, value)` in tools/browser_worker.py (it already owns evaluate); the scouts import it. Would also have prevented the 
- scratch/c046_bands2.py:3 Five variants of the same ink-row-profile experiment on one NARA page (c046_bands, bands2, bands3, lines, lines2); bands/bands2 share 12 of 22 lines; all five open the sa | fix: Keep one parametrised `band_profile(path, crop, thr, k, min_h, merge_gap)` or archive all five; the experiment's conclusion (band coordinate
- scratch/escalate_audit.py:78 Seven drivers re-implement 'build reading_engine ask argv, subprocess.run, take the stdout tail, log it': engine_batch1.py:25-32, engine_reread.py:24-36, engine_round2.py | fix: A `tools/engine_driver.py` with `run_jobs(jobs, workers, sink)` where sink is one of {print, jsonl_append(path)}; each existing driver becom
- scratch/german_batch4.py:18 Nine german_batch scripts are one script with a different WORK list: `say` has an identical AST body in 8/9 (batch2 differs only by `__import__('time')`), `fetch` is iden | fix: Archive all nine (outputs live in scratch/tk_results/ and scratch/german_batch.log) or collapse to one driver `german_batch.py --work <name>
- scratch/integrate_tonight.py:11 integrate_tonight.py is 137/145 lines identical to integrate_canonical.py (only the R path and the absence of E0207-E0209 differ); integrate_round2.py shares 55/75 lines  | fix: Delete integrate_tonight.py and integrate_round2.py; archive integrate_canonical.py behind a SystemExit guard (see bug).
- scratch/jj_shot.py:5 cdp_click and the 'find the Zoom in button rect' JS are duplicated between jj_click_zoom.py (rect_of/cdp_click/transform, lines 5-13) and jj_shot.py (cdp_click/zoom, line | fix: Delete jj_click_zoom.py; if zoom-then-screenshot is still needed, promote jj_shot.py's zoom() into tools/browser_worker.py as `click_button_
- scratch/n11/cut.py:12 Six ad-hoc PIL contact-sheet/crop-preview builders and two identical tile-wait loops. | fix: `tools/proof_sheet.py` (tiles from region strings, labels ARE the region strings, as wordsheet.py already does) and `anc_capture.capture(url
- scratch/n2/record_n2.py:27 Pixel-to-fractional-box helper re-implemented in at least 11 files in 3 shapes; five later scripts skip rounding entirely, so readings.json mixes 4-dp and 16-digit floats | fix: One `crop.box_px(image_or_dims, x, y, w, h) -> [4-dp fractions]` in crop.py; normalize in crop.record.
- scratch/n2/record_n2c.py:26 engine_summary() is a verbatim copy of record_n2.py:64-76; the 'both strong readers passed' preflight against runs.json is re-implemented 8 more times with two different  | fix: `reading_engine.passing_readers(target_id) -> set` and `reading_engine.ledger_summary(target_ids) -> str`; delete the copies.
- scratch/obit_open.py:5 Four implementations of the same Ancestry-61843 search flow: React-value setter JS appears as obit_flow.set1 (:5-15), obit_open.FILL (:5-16), obit_sweep.fill (:5-10), obi | fix: Keep obit_flow.py (the one neg_evidence.py imports) and delete obit_open/obit_sweep/obit_sweep2/obit_capture, or fold capture() into obit_fl
- scratch/polly_sweep.py:11 zoom() defined 3 times (pan_shots:10, polly_sweep:9, recapture:5 - 3 body hashes); pan_shots.py:12 and polly_sweep.py:11 carry the identical 300-char 'Zoom in' button JS  | fix: Import zoom from pan_shots in polly_sweep and recapture (as strip_shots does) or move zoom/drag into tools/browser_worker.py.
- scratch/prep_de/cut_row_crops.py:35 PAGE-XML TextLine parser copied 100% between cut_hblock_crops.line_regions and cut_row_crops.line_regions, 91% between cut_owed_0013_cells.lines and cut_owed_0406_bands.l | fix: One tools/page_xml.py (or import make_control.parse_lines) returning [(text, x0, x1, y0, y1)]; the four cutters become one script with a JSO
- scratch/register_4sep_pm.py:22 add_media is defined 11 times across the register family (AST body hash: 7 byte-identical copies 3d90d531 in 4sep_batchBE:14, 4sep_fixes:14, 4sep_pm:22, batch3_night:13,  | fix: One tools/media.py::ingest(src, media_id) that copies JPEG losslessly, transcodes PNG, writes the thumb, returns sha16; scripts import it.
- scratch/register_4sep_pm2.py:23 sha_of x5 (2 bodies: 86f4bbc8 in 4sep_fixes:22, 4sep_pm:29; 81f49dea in 4sep_pm2:23, batch3_night:20, batch_4sep_night2:11 - differ only by an os.path.basename), sha16 x3 | fix: Same shared helper module as add_media (sha16(path), add_if_absent(list, key, item)).
- scratch/rt20/band2.py:1 band2.py is band.py with side='L' baked in (71% file-similar, main() 72%), but band.py already handles 'L' at L11; the column-ink run-merge loop is re-implemented in 5 fi | fix: Delete band2.py; keep prof.py as the single ink-profile tool (rows/cols/cut) and, if the differing thresholds (band 0.02/28/18, extent 0.006
- scratch/rt20/stage_blind2.py:1 stage_blind2.py is stage_blind.py with DEST/runs-file/slot-prefix changed (52% file-similar); both are superseded by tools/reader_isolation.py named in CLAUDE.md | fix: Delete both (see the rmtree bug); reader_isolation.py owns blind staging.
- scratch/rt21/ask.py:76 Six hand-built argv lists for `reading_engine.py ask` (rt26/ask_rt29.py:56, rt20/ask_rt20.py:58, ask_rt20_r2.py:83, ask_de1777.py:43, rt21/ask.py:76, prep_de/ask_fable_13 | fix: Expose reading_engine.ask(spec) -> run_id as an importable function (certify.py would use it too) and make the per-route ask scripts data (a
- scratch/rt21/register.py:159 sha16() copied 3x at 100% and add_media() 3x at 58-64% (rt26/register_rt29.py:93/97, rt20/register_rt20.py:66/70, rt21/register.py:159/163): copy capture -> snap/main/med | fix: tools/media_ingest.add_media(src, media_name) -> (sha16, size); the hash-after-copy assert is deliberate (keep it), the three copies are not
- scratch/rt21/register2.py:21 jload/jsave copied verbatim 8 times (100% identical) and the same json.dump(open(...,'w')) inline in 21 of 85 files; every copy is an unlocked, non-atomic rewrite of reco | fix: One tools/record_io.py with load()/save() (temp file + os.replace, under the same lock crop.record uses); scratch scripts import it. For the
- scratch/rt22/search.py:28 Four Ancestry search scrapers (rt22/search.py, search2.py, search3.py, kn2/search.py) and two ingest loops (rt23/ingest.py, kn2/ingest.py) differ only in the query list,  | fix: `tools/anc_search.py --queries file.json` and `reading_engine.py answer --prefix <p>`; keep query lists as data in the rt folders.
- scratch/rt26/ftraw.py:16 FamilySearch full-text fetch implemented 3x (rt26/ft.py:36 search, rt26/ftraw.py:16 search at 80% line-similarity, rt18/ftapi.py:26 search) plus 3 HTML-scrape variants of | fix: Keep rt26/ft.py (or promote it to tools/fs_fulltext.py, since sweep/probe/ftfacets import it); delete ftraw.py, rt18/ftapi.py, fulltext.py, 
- scratch/vision_test/engine/m351-c3-name__cowork-opus__20260910_160027/enhance.py:6 Reader-written helper scripts inside two run folders redefine stretch() 3x, flatten() 5x and gamma() 4x, all hardcoding the absolute run-folder path; four unused imports. | fix: Leave in place; add scratch/vision_test/engine/README noting run-folder *.py are reader artifacts; exclude `scratch/vision_test/engine/**` f
- snap/share/index.html:6 Two hand-maintained 1 MB page shells (main and share) that differ in only 12 lines and must be edited in lockstep; the share shell was last touched 2 Sep, the main shell  | fix: Keep one shell; have generate.py accept `--site share` (or HK_SITE) and inject the banner, CSS and stub itself, so the read-only variant is 
- tools/build_ledger.py:109 The 12-line 'compute negative strength + legacy overclaims via check_negatives.evaluate' block is duplicated in growth_queue.py:45-56 (~90% identical, same try/except sha | fix: Add `negative_strengths(negatives, policy) -> (labels, overclaims)` to rules/checks/check_negatives.py (it already owns evaluate) and import
- tools/growth_queue.py:126 _urank() is a verbatim copy of _rank() (lines 95-102), differing only in taking an int instead of r['child_ahn']. | fix: Keep one `line_rank(ahn)` and call it from both sites.
- tools/ledger_status.py:24 ledger_status.main() and status_dashboard.ledger_line() (lines 47-63) compute the same counts and the same >24h 'prepped/certified' warning independently (~85% same logic | fix: Expose `summarize(items) -> (counts, old)` from ledger_status.py (or build_work_ledger.py) and have the dashboard import it.
- tools/night_report.py:23 `_load(n, default)` is identical in review_pack.py:28-30 and night_report.py:23-25, while atomic_json.read_json (same concern, unused) sits beside them. | fix: Use `atomic_json.read_json(REC / n, default)` in both (note read_json also swallows corrupt JSON — if that is unwanted for the packer, keep 
- tools/post_session_audit.py:69 status_dashboard.py and post_session_audit.py share three verbatim blocks: work-ledger status rollup, pin_state read, subagent_log line count. | fix: tools/ops_facts.py with ledger_counts(), pin_state(), subagent_count() used by both reports.
- tools/reading_server.py:118 crop_region re-implements reading_engine.iiif_crop (same URL template, same LANCZOS x scale, same quality=95 save, near-identical UA dict) ~80% line-for-line. | fix: reading_server.crop_region calls `reading_engine.iiif_crop(base_id, [x,y,w,h], scale, path)` (tools/ is already on its sys.path) and only ad
- tools/routes.py:25 The same 3-line JSON loader helper is defined three times: routes.py:25-27 _load(name), growth_queue.py:23-25 _load(name, default), set_gate_cutoffs.py:24-26 _load(n, def | fix: Use atomic_json.read_json(REC / name, default) everywhere.
- tools/session_start.py:62 growth_queue.build() is executed twice in one run (each re-reads the record). | fix: Build once at :56, reuse q at :62.
- tools/status_dashboard.py:24 Four `sh()` subprocess wrappers with the same body and different timeouts/signatures/returns. | fix: One `run(args, timeout=120) -> CompletedProcess` in the shared helper; callers pick .returncode/.stdout.
- tools/status_dashboard.py:34 routing_line() duplicates preflight_routing.current_routing() line-for-line (~90% identical: same SETTINGS path, same json.loads(...).get('env',{}).get('ANTHROPIC_BASE_UR | fix: status_dashboard imports `from preflight_routing import current_routing, is_anthropic`; hooks may vendor a copy if import isolation is requi
- tools/tk_broker.py:144 cmd_submit lines 144-174 are a near-verbatim copy (~30 lines, >90% identical incl. the '578865-' key prefix, ETag regex and registration JSON) of tk_pipeline.read_image l | fix: Extract `tk_pipeline.submit(path, title, col_id, model) -> docId` (upload + register, no polling) and have both read_image and cmd_submit ca
- verify_all.py:54 `get()` in verify_all.py:54-56 is a 3/3-line identical copy of verify.py:30-32, and SITES at verify_all.py:26 is identical to verify.py:22-23; the same UA-header GET also | fix: verify.py has a `__main__` guard, so verify_all.py can `from verify import get, SITES`; longer term one http helper shared by the five files

### pattern-drift
- .claude/hooks/armed-check.py:29 PROJECT_ROOT derived three different ways across the hooks. | fix: Single constant in the shared helper.
- .claude/hooks/armed-check.py:61 The git subprocess call is written five different ways across the hooks (with/without cwd, timeout, encoding, errors, returncode check). | fix: Single run_git(*args, timeout) helper returning (rc, stdout) with cwd=PROJECT_ROOT, utf-8/replace, quotepath=false; callers decide fail-open
- .claude/hooks/armed-check.py:79 Session-id sanitising differs between armed-check (strip, 40 chars) and the three baseline/gate files (replace with '_', 64 chars), so a non-UUID sid would map to differe | fix: One safe_sid() helper.
- .claude/hooks/checkpoint.py:79 Six different git-invocation wrappers; only checkpoint retries index.lock and only stop-gate handles core.quotepath, so the Stop gates can misread a path or fail on a loc | fix: One `git(args, cwd, retry_lock=True, quotepath=False)` helper.
- .claude/hooks/checkpoint.py:117 Three different DURABLE-membership predicates inside one 278-line file; the Write/Edit one matches `NEXT_SESSION.md.bak` and `CLAUDE.md.orig` as durable (measured). | fix: Single `is_durable(rel)`: exact match for file entries, `rel.startswith(d)` for entries ending in '/'; use it in bash_scan_paths, durable() 
- .claude/hooks/corrections-gate.py:157 The three Stop gates block three different ways: return 2 from main; sys.exit(2) inside a helper; sys.exit(2) in main with the detail on stderr — v2 puts the reason on st | fix: One block(reason) helper that prints the JSON to stdout AND the reason to stderr, then returns 2 from main.
- .claude/hooks/pre-tool-guard.py:660 The routing check (env ANTHROPIC_BASE_URL, then ~/.claude/settings.json env, substring 'z.ai') is implemented five times across the tree. | fix: One `tools/routing.py: routing_is_zai() -> (bool, source)` used by the three tools/ callers and by armed-check; keep the pre-tool-guard copy
- .claude/hooks/pre-tool-guard.py:666 Z.ai routing is detected by two independent implementations (plus tools/preflight_routing.py outside this scope); the hard-gate one also checks the live env var, the advi | fix: One `routing_base_url()` helper returning (env value, settings value); both callers use it. The double CHECK (advisory at start + hard gate 
- .claude/hooks/progress_gate_v2.py:201 Timestamps: session-baseline writes local ISO 'ts', v2 looks first for a 'ts_epoch' nobody writes, then re-parses ISO with strptime/mktime; breakglass_log.jsonl now holds | fix: Baseline carries ts_epoch; every breakglass_log row carries {ts, event, session, reason} with event in {CONSUMED, EXPIRED}.
- .claude/hooks/session-baseline.py:52 stdin payload parsing is implemented in seven shapes: some check isinstance(dict), some do not; some warn, some pass, one blocks. | fix: read_payload() in the shared helper returning a dict or None; each hook chooses its policy in one visible line.
- .claude/hooks/session-baseline.py:61 Baseline timestamp is written as isoformat text and re-parsed with strptime by the gate, which also looks for a `ts_epoch` the baseline never writes; four other hooks use | fix: session-baseline writes `ts_epoch: time.time()`; v2 reads only that and drops the strptime branch (also removes the ValueError path in bug 4
- .claude/scheduled_tasks.json:6 Two night-shift prompts with contradictory instructions: the cron prompt says publish/commit/push and ingest the German prep; the bat prompt says 'Do not deploy' and only | fix: One canonical prompt file (e.g. tools/night_prompt.txt) that the bat reads via `set /p` or `type`, and recreate the cron from the same text 
- arith.py:35 arith.py and sweep.py load record/ and execute the entire gate at import time (arith.py:35,63-125; sweep.py:36-40,57-184), while ocrcheck.py keeps logic in functions and  | fix: Wrap in main() returning (BROKEN, CHECKED, UNCHECKABLE) / FLAGS; keep the __main__ printing. publish.py already runs them as subprocesses so
- arith.py:44 Five different year regexes across four files, with different upper bounds. | fix: One YEAR_RE constant (with word boundaries) in the shared module.
- build.py:24 ROOT resolution is written three ways across the root tools: `import os as _os` alias (build.py:24-25, verify.py:24-25 which already imported os at :20, publish.py:33-34) | fix: One form everywhere: `ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))`; drop the `_os` alias and the duplicat
- build.py:33 File I/O conventions differ line to line within the same file: encoding given (:33, :314, :446, :487) vs omitted (:52, :194, :519); newline='\n' given (:194, :314) vs omi | fix: Two helpers (`read_json(path)` / `write_text(path, s)`) with utf-8 + LF baked in, used by all four files; tools/atomic_json.py already exist
- build.py:451 Pass/fail tallying uses a mutated module global with `global fails` in build.py (PLW0603) while verify_all.py appends to a results list and counts at the end; the count c | fix: Drop `global fails`; at :518 compute `fails = sum(1 for v in V if v.startswith("[FAIL]"))`.
- build.py:508 The same concern — counting an HTML class marker for a check — is done three ways: a plain variable (:504), a chr()-chain spelling 'class="ev"' inside an f-string (:508), | fix: `n_ev = page.count('class="ev"')` above the chk, use it in both the predicate and the detail string.
- build.py:917 Six different file-write idioms across the pipeline (atomic helper, json.dump with newline, open without encoding, open without newline) for outputs that are hash-compare | fix: Route every output through tools/atomic_json (utf-8, LF, atomic) — the helper already exists and publish.py imports it.
- crop.py:43 Image path resolution is implemented with four different BASES tuples across the subsystem (plus a fifth in publish.py:772-775); two are stale. | fix: One `find_media(rel)` in a small shared module (e.g. tools/media_paths.py) with the crop.py order; import it from all five sites. Add the ne
- generate.py:30 Root/shell resolution differs across the seven files: four honour HK_ROOT, three (no_guess_audit, view, bootstrap) hard-code dirname(__file__); only generate.py honours H | fix: One `hk_paths.py` exposing ROOT/REC/OUT/SNAP/SCRATCH with the HK_ROOT override, imported by all.
- generate.py:114 The parent-name tokenizer is implemented twice in the same file with different exclusion lists (tier() drops only 'née', det_for()._names_me drops 'née' and 'nee'). | fix: One `parentage_events_naming(p)` helper used by both -- and per the bug above, replace the name heuristic with ahn arithmetic so the tokeniz
- glyph.py:129 Four ways of writing record/ files in one subsystem: crop.py:109-114 tmp+fsync+os.replace under a lock; glyph.py:129 and tworead.py:89 bare json.dump on an unclosed handl | fix: Shared atomic_write_json()/locked() (lift crop.py's) used by glyph.py and tworead.py; look.py's single-line append is acceptable but should 
- no_guess_audit.py:25 Volume lists disagree: no_guess_audit.py enumerates five Matricula volumes, bootstrap.py downloads three. | fix: Publish a record/archives/manifest.json (or glob matricula_*_frames.json in the deploy tree) and have all three consumers read it.
- ocrcheck.py:106 Thresholds duplicated and drifted between ocrcheck.py and its importer: minimum transcription length 40 here vs 60 in publish.py:811; the 0.25 agreement floor appears at  | fix: Expose MIN_TRANSCRIPTION and MIN_AGREEMENT constants from ocrcheck and import them in publish.py.
- publish.py:33 Root/path resolution is copy-pasted into four scripts with an odd `import os as _os` alias in three of them (after `import os` already exists), and plain `os` in the four | fix: A tiny `tools/paths.py` exporting ROOT/REC/OUT/SNAP/DEPLOY; drop the `_os` aliases.
- publish.py:146 JSON loading is done three ways in one file: 8 opens without encoding vs 5 with encoding='utf-8'; f-string paths vs os.path.join; conflicts.json loaded 3x (677, 910, 981) | fix: One _rec(name) -> json helper (utf-8, os.path.join, cached per run) used everywhere; tools/atomic_json.read_json already exists and could be
- publish.py:207 Subprocess gates are invoked four different ways: run() with cwd=BUILD; bare subprocess.run with no cwd (7 sites); with/without HK_ROOT env; alternating PY and sys.execut | fix: Route every helper through a single _gate() (cwd=BUILD, HK_ROOT set, both streams captured, Traceback detection) — same helper proposed for 
- publish.py:963 Record writes are atomic in one place and plain in three, while the import comment at line 38 promises kill-safe record outputs. | fix: Use write_atomic(_hf, _now, indent=1) and write_atomic(_resume, _new, raw=True) (signature: write_atomic(path, obj, raw=False, indent=2)); d
- rules/checks/check_attribution.py:91 Argument validation differs: check_cutoff_lock.py:64-66 and check_negatives.py:231-232 check argc and print __doc__ (exit 2); the other nine unpack `sys.argv` blindly and | fix: Same argc guard + __doc__ in every check (a shared `usage()` in the common helper).
- rules/checks/check_claims.py:28 Refusal vocabulary differs per check: REFUSED/OK/RESULT (identity, review, route_log, reader_policy, attribution, route), "[L] "/"[R] "/"[T] " (cutoff_lock, negatives, ex | fix: One prefix convention (REFUSED <id> ...) so rules_gate and humans can grep one token; it also makes the hollow-test fix above trivial.
- rules/checks/check_cutoff_lock.py:30 routes_log.jsonl is loaded by two different loaders: _routes (list, swallows bad lines into a placeholder) vs check_route_log.load_routes (dict by route_id, raises on a b | fix: One JSONL loader with one policy for a corrupt line (fail loudly - rule 20), returning the list; check_route_log builds its dict from it.
- rules/checks/check_negatives.py:78 Style: 9 semicolon-joined statements (E702) only in this file; `json.load(open(...))` without a context manager in every file (24x SIM115) - consistent, so not drift, but | fix: Optional: a shared load_json(path) helper; split the semicolon lines.
- scratch/bg_matricula_fetch.py:13 Repo-root / tools path resolution done five different ways across the set: cwd-relative `sys.path.insert(0,'tools')` (31 files), `os.path.dirname(__file__)` (11), `ROOT = | fix: A tiny `tools/paths.py` (ROOT, TOOLS, SCRATCH, RECORD derived from __file__) imported by every scratch script; delete the hard-coded C:/ lit
- scratch/bg_matricula_fetch.py:30 Four timestamp formats and two timezones across logs that are all committed: '%H:%M:%S ' local (german_batch say), datetime.now().isoformat(timespec='seconds') local (c03 | fix: One `now_iso()` helper (UTC with Z, or local with offset) used by every log writer; the record's own tools presumably already have one — reu
- scratch/engine_round2.py:79 JSON persistence is done four ways: `json.dump(x, open(p,'w'))` unclosed/non-atomic (engine_reread:36, engine_round2:79, g12_bands:88, bg_nara_8184:49, integrate_* x6), ` | fix: Route every read-modify-write through reading_engine._load/_save (or a public tools/jsonio.py wrapping them); g12_bands' RESULTS rewrite und
- scratch/ftdna_pull.py:28 ftdna_pull re-implements tab management against a hard-coded 'http://127.0.0.1:9333' (twice), imports websocket itself and assigns browser_worker's private _ws, instead o | fix: Add `new_tab()`/`close_tab(id)` to browser_worker (using PORT) and call them; drop the private _ws assignment.
- scratch/levi_1900.py:10 browser_worker.read_text's dict return is consumed three ways: str(dict) (levi_* x4, capture_scout_evidence), .get('text') (ftdna_browser_login), and never ['text']. | fix: Use ['text'] everywhere, or add `read_text_str()` to browser_worker.
- scratch/n2/ask_n2.py:54 Eleven 'ask' launchers are the same subprocess loop around reading_engine.py with the control spec built three ways and the output filtered two ways. | fix: `reading_engine.py ask-batch --plan plan.json` (targets, controls, readers) so a session writes data, not a loop.
- scratch/n2/record_n2.py:84 record/*.json load/save implemented ~7 ways across the set, none atomic, none using the tmp+os.replace+lock writer that crop.py already has; the trailing-newline concern  | fix: A single `record_io.load(name)` / `record_io.save(name, obj)` (utf-8, indent=1, ensure_ascii=False, trailing newline, tmp+os.replace under t
- scratch/n2/update_next_session_n2.py:52 Six one-off scripts string-edit NEXT_SESSION.md, each with its own anchor/replace idiom; one types the scorecard by hand while two compute it from record/. | fix: `tools/next_session.py append --section <md-file>` with the scorecard always computed; or stop scripting prose edits.
- scratch/n3/register_n3.py:70 add_media() copied into 8 register scripts with three behaviours (byte-copy + sha assert; byte-copy without assert; PIL re-encode) and two 'captured' timestamp derivation | fix: `media.register_capture(src_path, media_id, captured_ts, route_id) -> (sha16, dims)` in one module, byte-copy + assert only.
- scratch/n3/register_n3.py:266 Next-id minting for events/conflicts/negatives is done five ways; three scripts hardcode the next id. | fix: `record_ids.next(prefix)` in one module; forbid literal new ids in register scripts via a gate.
- scratch/n5/register_n5.py:170 Person-by-ahn lookup written four ways; the `ahn[0] == 64` form would also match a multi-ahn person whose first ahn is 64. | fix: `persons.by_ahn(a)` helper that asserts exactly one hit.
- scratch/night1/fix_caption_refs.py:11 The 'media/NNN -> image NNN' prose rewrite is implemented four times with three different regexes, each chasing publish.py's whitespace-tokenized link check instead of fi | fix: Make publish.py's broken-image check match `media/\d{3}_[\w.-]+\.(jpg|jpeg|png)` and stop rewriting prose.
- scratch/prep_de/HANDOFF.md:832 193 machine-generated cost lines (the verbatim content of cert_costs_lines.txt, including absolute Windows paths) pasted into the hand-off prose, plus a superseded 4c par | fix: Replace :832-1024 with the totals paragraph (:826-830) and a pointer to scratch/prep_de/cert_costs_lines.txt; move the superseded 4c text (:
- scratch/prep_de/ask_fable_13sep.py:18 Path resolution done five ways: 37 rt* files hardcode r"C:\Users\derek\hunter-knotts"; 6 prep_de files derive ROOT via 2-3 nested dirname()s; 2 use pathlib parents[2]; 4  | fix: tools/paths.py exposing ROOT/SCRATCH/RECORD from __file__; scripts import it (or, for per-round scratch, accept and only fix prep_de, which 
- scratch/prep_de/cut_controls_13sep.py:66 Timestamp/stamp formatting differs across writers of the same manifest: time.strftime('%Y%m%d_%H%M%S') + '%Y-%m-%dT%H:%M:%S' (cut_controls_13sep) vs datetime.now().strfti | fix: One stamp()/now_iso() helper in the shared manifest writer; include a per-process counter or microseconds in card names.
- scratch/prep_de/cut_hblock_crops.py:98 manifest.jsonl has two row schemas written by files in this subsystem: 'file' absolute Windows path + 'native' [w,h] + 'delivered' [dw,dh] (cut_hblock_crops, cut_row_crop | fix: Normalise on write (basename, native = [x,y,w,h] or a separate 'native_size'), rename the timestamp field, and run a one-time migration; doc
- scratch/register_bybee_batch2.py:17 record/ path resolution done three ways across the 20 register scripts: WS + r"\record\x.json" backslash concatenation (14 files), os.path.join(WS,"record",...) (audit_ba | fix: One RECORD = Path(__file__).resolve().parents[1]/'record' helper; or archive the scripts.
- scratch/rt21/probe.py:13 browser_worker imported three ways: sys.path.insert(0, "tools") relative to cwd (15 files), sys.path.insert(0, r"C:\...\tools") absolute (14 rt18/rt20 files), and a names | fix: Standardise on the __file__-relative form (probe.py's) in any script that survives archiving.
- scratch/tk_read.py:29 Two Transkribus clients with different APIs and auth: tk_read.py uses processing/v1 (Metagrapho) + Keycloak password grant with client 'transkribus-api-client'; tk_pipeli | fix: Delete tk_read.py (superseded); it also hard-codes Derek's email at :60 in a help string.
- tools/alignment_check.py:23 Repository root is hardcoded as an absolute Windows path while every other file in the subsystem derives it from __file__. | fix: `ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`.
- tools/audit_targets.py:35 Source-record key access drifts across tools for keys that do not exist in the record: audit_targets tries 'source_id' then 'id' and 'image' then 'file'; build_ledger:80  | fix: Use 'id' and 'image' only; if an alternate schema is ever intended, define it in one place.
- tools/certify.py:31 Repo root resolution differs per file: certify hard-codes r'C:\Users\derek\hunter-knotts'; tk_broker uses Path(__file__).resolve().parents[1]; browser_worker chains os.pa | fix: One `ROOT = Path(__file__).resolve().parents[1]` idiom in all four (mcp_doctor: default to its own repo root + argv).
- tools/identity.py:64 Timestamp formats drift: identity.py writes date-only, route.py/queue_ledger/build_* write isoformat(timespec='seconds'), close_print.py:40 uses strftime; check_cutoff_lo | fix: One `now_iso()` helper in atomic_json (or a tiny tools/common.py) returning isoformat(timespec='seconds').
- tools/ledger_status.py:16 Path resolution drifts: hardcoded absolute Windows path (ledger_status:16, close_print:27), pathlib parents[1] (build_work_ledger, queue_ledger), os.path.dirname(dirname( | fix: ROOT = Path(__file__).resolve().parents[1] in all twelve.
- tools/login_recipes.py:66 JS string literals are built with Python repr() here but with json.dumps() in browser_worker.read_text (line 148); repr is not a JS encoder (e.g. it may emit a bare non-p | fix: Use json.dumps(sel) / json.dumps(val) everywhere JS is templated.
- tools/night_run.bat:122 The 'durable paths to bank' list is maintained twice: the bat's 16-line git add block and checkpoint.py's DURABLE tuple, already diverging (the hook banks scratch/read_lo | fix: Keep one list (e.g. tools/durable_paths.txt) read by checkpoint.py and iterated by the bat with `for /f`; or drop the bat's block and call `
- tools/reader_isolation.py:36 The Z.ai routing check is implemented five times: reader_isolation.routing_is_zai and .claude/hooks/pre-tool-guard.py:660 routing_is_zai are near-verbatim (~95%); tools/p | fix: One `routing_is_zai()` in tools/preflight_routing.py (already the named preflight) imported by reader_isolation, reading_engine.run_claude, 
- tools/reader_isolation.py:98 The rule-26a leak regex is a subset copy of reading_engine._LEAK (missing 'is probably' and 'expect(ed) shape') and has no control-word check, although reading_engine.que | fix: `from reading_engine import question_leaks` and call it (controls=[] for a positional question; parse the key's expects is NOT allowed here,
- tools/reading_server.py:132 Two writers of scratch/mcp_crops/manifest.jsonl use different schemas: reading_server stores an absolute 'file' path and native=image size / delivered=size; make_control  | fix: One `log_crop(base_id, file_basename, region_native, scale, purpose, ...)` helper (in preprocess.py or a new crops.py) used by both; migrate
- tools/route.py:26 JSON/JSONL loading is implemented seven different ways across the subsystem: try/except OSError,ValueError (queue_ledger:39-44), exists-else-None (build_ledger:35-39, rou | fix: One reader (atomic_json.read_json / a new read_jsonl) with an explicit 'strict' flag for record files that must fail loudly.
- tools/session_start.py:84 JSON reading done three ways, two without an encoding. | fix: atomic_json.read_json (or the strict variant) everywhere.
- tools/set_gate_cutoffs.py:81 Record writes drift: build_work_ledger, build_ledger, queue_ledger, negative, identity use atomic_json.write_atomic; route.py:71 uses plain append; set_gate_cutoffs.py:81 | fix: write_atomic / append_line everywhere a record/ file is touched.
- tools/status_dashboard.py:19 ROOT resolved four different ways across the 14 files, two of them hardcoded to C:\Users\derek\hunter-knotts. | fix: One tools/hk_paths.py exporting ROOT and REC (Path), imported by all; keep the hardcoded PROJECT in launch_guard.patched.py:24 (a global hoo
- tools/vault.py:47 JSON persistence is done four different ways: tk_broker tmp+os.replace via Path; certify open().write+os.replace; vault json.dump(open(...,'w')) with no encoding and no c | fix: A shared `tools/_io.py` with load_json/save_json_atomic(encoding='utf-8'); replace the six call sites.

### unnecessary-abstraction
- .claude/hooks/pin_reinject.py:177 main_wrapped() is a one-line forwarder to handle(). | fix: Call handle() in the selftest.
- generate.py:78 OPEN_CONFLICT is a module global set via `global` in main() and read once; det_for() separately re-derives the same unresolved-conflict filter per person. | fix: Make open_conflict_ahns() return a dict ahn -> [conflicts] once, pass it to det_for(), drop the global.
- generate.py:363 A one-off class `_R` with only __getitem__ exists purely so `ROMAN[i]` reads like the list it replaced. | fix: Call `ROMAN_(i + 1)` at 371 and 718 and drop the class; move ROMAN_ to module level.
- publish.py:72 _len_staged() is a one-line wrapper around len() used once. | fix: Inline len(_dirty) and delete the function.
- scratch/n2/record_n2.py:770 Three different placeholder-to-id substitution schemes for the same concern (event/conflict/negative ids unknown until minted): a recursive fix() walk over the whole pers | fix: Mint ids first (`record_ids.next("E", n)`), write real ids into the prose, drop fix().
- scratch/rt25/register.py:34 rt25/register.py was gutted into a data module (no main, no entry point) imported by register2.py through a sys.path insert under the generic module name 'register'; it k | fix: Merge register.py into register2.py (or rename to rt25_data.py without imports/side effects).
- tools/preprocess.py:49 One-line private wrapper that only forwards to cv2.integral. | fix: Call cv2.integral directly (moot if sauvola moves to boxFilter per the memory bug).

## 5. Visual asset status
(pending)

## 6. Remediation plan  (Phase 3, written 14:45 from the VERIFIED set)
Order: restore execution + never-rule enforcement -> gate correctness ->
publish/build correctness -> tool correctness -> consolidation -> docs.
Each step: read the region, patch minimally, prove by a check that can fail
(selftest / replay / stub run / ruff), log in section 7. record/ data
corrections are BLOCKED (record lane) and listed under 6.7.

### 6.1 P0 never-rule 8 / credit path (critical)
 1. tools/reading_server.py transkribus_read -> REFUSED stub pointing at
    tk_broker (signature kept so MCP clients do not break).
 2. tools/tk_broker.py: implement the ink-profile check (PIL ink fraction on
    the same image, refuse below threshold, record ink_fraction + ts in the
    journal); make it mandatory before submit.
 3. scratch sync spenders (german_batch*.py, tk_bband.py, tk_read.py,
    tk_pipeline.py __main__): hard SystemExit guard at top pointing at
    tk_broker; library functions untouched (tk_broker imports them).
 4. tools/night_probe.ps1: resolve claude.cmd and quote arguments; prove
    with a stub executable that echoes argv.
### 6.2 P1 gates (.claude/hooks)
 5. progress_gate_v2.py: outer exception -> block (fail closed); drop the
    v2.1 special branch so ledger movements/report/BREAK_GLASS are honoured
    on retry; stop consuming BREAK_GLASS at Stop - consume at the next
    UserPromptSubmit/SessionStart in pin_reinject.py (logged).
 6. pre-tool-guard.py:558 quoted-executable false deny; checkpoint.py:264
    p==p; checkpoint --selftest must not commit/push the live repo.
 7. night_run.bat RUNNING marker honoured by night_owner.py (scheduler
    collision); keep in-app cron (only working shift) but note.
### 6.3 P2 publish/build (root)
 8. publish.py: encoding on all JSON opens; try/finally on the shell swap;
    clean-tree exemption by full path. verify.py: filter _excluded.
 9. build.py: idmap stability vs git HEAD copy; gallery href = image.
    generate.py:761 same href fix; generate.py:115 parentage by ahn.
10. completion.py:99 negatives matched structurally. arith.py:118 exemption
    exclusive. harvest.py: re-run guard. bootstrap.SCRIPTS single source.
11. snap/share/index.html redaction selectors (source shell; deploy/ is
    regenerated by the next publish). check_reading_form wiring: test
    against record/readings.json first; if any current reading fails,
    do NOT wire (would brick publish) - report instead.
### 6.4 P3 tools
12. alignment_check unpushed detection; certify AGREE-PREFIX no longer
    unlocks register; mcp_doctor log keys; queue_ledger close() validation
    (slot open + via-id concerns the slot); reader_isolation refuse on
    rc!=0; reading_engine run_claude isolation + routing refusal, _agrees
    prefix, suggested-tier; review_ingest routing check; review_pack decoy
    readings.
### 6.5 P4 consolidation (after the cross-cutting finders return)
13. ruff --fix F401/F541 (safe); delete tools/reading_engine.py.bak_prepad;
    move root NEXT_SESSION_*.bak into NEXT_SESSION_ARCHIVE/; resolve
    route.py vs routes.py; launch_guard.patched.py reference check;
    shared helpers (json load/save, repo root, routing check) into one
    module where 3+ copies exist and call sites are mechanical.
### 6.6 P5 docs/governance
14. NEXT_SESSION.md to <=400 lines (sections moved verbatim to
    NEXT_SESSION_ARCHIVE/); INFRASTRUCTURE_DEBTS.md updated (closed +
    new); hunter-knotts memory index created; pre-commit installed into
    .git/hooks (debt #27).
### 6.7 Derek decisions / blocked (reported, not done)
 - ZCode automations (2 enabled, GLM yolo, Downloads workspace) - delete
   via ZCode UI. ZCode reading-server registration at user level with
   plaintext Transkribus password (+ NETLIFY token in an in-repo .bak) -
   move to vault, rotate both. Committed tools/venv (6,199 files) and raw
   genome/DNA exports in the repo - untrack or keep. settings.json
   permissions block for headless nights (debt #35). HK-Night Windows
   task not registered.
 - record/ data fixes (record lane): C067 schema, reading ids under
   recycled event numbers, media/378 basis enum, ZCode-authored record
   edits of 2-4 Sep reconciliation.


## 7. Execution log  (Phase 4)
- 03:05 FIX .claude/hooks/corrections-gate.py (out of order; it blocked the
  session's turn end): NOISE_MARKERS gained <command-name>, <command-message>,
  <local-command-, "Stop hook feedback:", "[CONSTRAINT PIN"; user-role entries
  with isMeta=true are skipped. Proof: replayed this session's transcript
  through the hook: rc=2 before, rc=0 after; human_messages() 5 -> 1.
  Root cause: slash-command echoes, their stdout, skill loads and hook
  feedback are user-role transcript entries; the 12 Sep marker list missed
  them. Recorded in NEXT_SESSION.md section 5 (the gate requires the mtime).
- 03:05 FIX .claude/hooks/progress_gate_v2.py: scope check
  (session_record_changes) now runs BEFORE the stop_hook_active v2.1 branch.
  Root cause: the engine sets stop_hook_active when ANY Stop hook blocked the
  prior attempt; v2.1 read it as "this gate blocked once" and demanded
  record-progress proof from out-of-scope sessions, contradicting the
  docstring contract. This is how earlier infra sessions were pushed into
  BREAK_GLASS. Proof: stop_hook_active payload rc=2 before, rc=0 after; the
  in-scope path was re-triggered with a throwaway baseline (see next entry).
  Gate selftest still passes (note: it is hollow - see slop findings).
- 14:50-15:20 P0 DONE (each proven):
  * tools/reading_server.py transkribus_read -> REFUSED stub (no network,
    signature kept). Proof: py_compile; body has no tk_pipeline call.
  * tools/tk_broker.py: ink_profile()/ink_verdict() (calibrated: real pages
    0.16-0.30, film strip 0.0002; INK_MIN 0.03, INK_LIVE 0.10), mandatory
    before upload, journaled with the job, --allow-blank-half, new `ink`
    subcommand. Proof: synthetic blank REFUSED, half-blank spread REFUSED,
    real page OK, submit on a blank refused before any upload with the
    journal unchanged (24 -> 24 rows).
  * scratch/german_batch*.py (9), scratch/tk_bband.py: SystemExit guard at
    line 1 (RETIRED, points at tk_broker). scratch/tk_pipeline.py CLI
    retired; library import intact (tk_broker still imports it). Proof:
    running a guarded script exits 1 with the message and no traceback.
  * tools/night_probe.ps1: resolves claude.exe via the claude.cmd shim
    (falls back to claude.exe on PATH), pre-quotes argv. Proof: exe path
    Test-Path True; a python argv echo launched the same way received 6
    elements with the prompt and allowlist intact.
- 15:20 P1 DONE (each proven):
  * .claude/hooks/pre-tool-guard.py: QUOTED_LITERAL_CMD exempts a fully
    quoted literal command word from SPLICED_CMD_RECURSIVE. Proof: the two
    quoted-interpreter commands now allow; three real splice/deletion forms
    still DENY; V5 selftest passes.
  * .claude/hooks/checkpoint.py: p==p removed; --selftest banks into a
    throwaway git repo (was: 2 real commits + a push to GitHub per run).
    Proof: selftest ALL PASS, HEAD unchanged before/after.
  * tools/night_owner.py + tools/night_run.bat: out/night_running.marker
    (ACTIVE while a shift runs; the shift's own processes carry
    HK_NIGHT_SHIFT=1 and ignore it). Proof: marker -> ACTIVE rc 1; own env
    -> QUIET; marker removed -> QUIET.
- NOTE for heredoc-fed Python in this shell: a doubled backslash reaches
  Python as a single backslash; use forward slashes in Windows paths.

# APPENDIX A - 2. Dependency map  (Phase 1 readers, written 06:40; findings themselves are in sections 3-4 after verification)

### hooks-guard
Purpose: The machine-enforcement layer of the constitution inside the Claude Code harness: .claude/settings.json wires every hook event; pre-tool-guard.py (PreToolUse on Bash|Write|Edit|MultiEdit|NotebookEdit) denies destructive deletions, writes outside the project, whole-tree staging (`git add -A/--all/.`), and record/ writes while routing is Z.ai; checkpoint.py (PostToolUse, same matcher) auto-commits ("banks") changed files under durable prefixes and pushes to origin every 10 min; tools/git-hooks/commit-msg (installed byte-identical at .git/hooks/commit-msg, via install.sh) rejects commit subjec...
Files read: 7; not read: []
Entrypoints (7):
  - .claude/settings.json: read by Claude Code at session start. Events wired: SessionStart -> session-baseline.py, armed-check.py (timeout 60), matcher 'compact' -> pin_reinject.py; UserPromptSubmit -> pin_reinject.py (3...
  - .claude/hooks/pre-tool-guard.py: PreToolUse hook. stdin contract: UTF-8 JSON object {tool_name:str, tool_input:object, ...}; reads ONLY tool_name and tool_input (tool_input.command for Bash; tool_input.file_path for W...
  - .claude/hooks/checkpoint.py: PostToolUse hook. stdin contract: JSON {tool_name, tool_input, ...}; for Bash it ignores tool_input entirely and scans `git status --porcelain` for durable-prefix paths (debounced 90 s und...
  - tools/git-hooks/commit-msg: git commit-msg hook; git invokes `sh .git/hooks/commit-msg <msgfile>`; the sh wrapper exec's the hardcoded Python310 interpreter with an inline heredoc script reading sys.argv[1]. Exit 1 bl...
  - tools/git-hooks/install.sh: manual `sh tools/git-hooks/install.sh` from the repo root; cp + chmod into .git/hooks.
  - .git/hooks/commit-msg: the active copy (core.hooksPath unset, so .git/hooks is live); diff against tools/git-hooks/commit-msg = IDENTICAL.
  - ~/.claude/settings.json (outside repo, keys inspected only): a GLOBAL PreToolUse hook launch-guard.py runs before the project guard; env has no ANTHROPIC_BASE_URL (routing is anthropic-direct right now).
Internal deps (16):
  - .claude/settings.json -> .claude/hooks/pre-tool-guard.py (PreToolUse command, line 53)
  - .claude/settings.json -> .claude/hooks/checkpoint.py (PostToolUse command, line 64)
  - .claude/settings.json -> .claude/hooks/session-baseline.py, armed-check.py, pin_reinject.py, subagent_log.py, stop-gate.py, progress_gate_v2.py, corrections-gate.py (other events; outside this subsystem)
  - .claude/settings.json -/-> .claude/hooks/progress-gate.py (v1 still on disk, no longer referenced; progress_gate_v2.py:2 says it replaces it)
  - .claude/hooks/pre-tool-guard.py -> reads ~/.claude/settings.json env.ANTHROPIC_BASE_URL (routing_is_zai, line 670) and os.environ ANTHROPIC_BASE_URL (line 666)
  - .claude/hooks/pre-tool-guard.py -> os.stat/isdir on candidate write targets under PROJECT_ROOT (check_write_target 621-624)
  - .claude/hooks/checkpoint.py -> executes `git -C <root> status/add/diff/commit/push` (git(), line 84-88)
  - .claude/hooks/checkpoint.py -> reads/writes .claude/session-state/checkpoint_state.json(+.tmp) and push_state.json (lines 124-135, 146-152)
  - .claude/hooks/checkpoint.py --selftest -> writes scratch/tk_results/.checkpoint_selftest, commits it, commits its removal, pushes (lines 252-259 via bank()->maybe_push())
  - .claude/hooks/checkpoint.py -> every `git commit` it makes is filtered by .git/hooks/commit-msg (subject policy applied to auto-generated 'checkpoint: <paths>' subjects)
  - tools/git-hooks/install.sh -> copies tools/git-hooks/commit-msg to .git/hooks/commit-msg
  - .git/hooks/commit-msg <- invoked by git for commits from checkpoint.py, tools/close_print.py, publish.py, humans
  - NEXT_SESSION.md lines 181-197 (gates table) and 302-303 (22.5) document these hooks; RECOVERY_STATE_TRACKER.md:78 records the PLR0124 finding
  - tools/launch_guard_selftest.py -> subprocess-runs tools/launch_guard.patched.py (default) or ~/.claude/hooks/launch-guard.py; both byte-identical; adjacent global guard, not wired in project settings.json
  - pattern-drift edge: pre-tool-guard.routing_is_zai (660-673) duplicated by tools/reader_isolation.py:37-41, tools/preflight_routing.py:28-42, tools/status_dashboard.py:35-41, .claude/hooks/armed-check.py:76-85
  - hooks import nothing from tools/ (stdlib only) - intentional isolation, keep it
External deps (7):
  - Python 3.10.6 at C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe (hardcoded in settings.json x10 and commit-msg:9)
  - git CLI on PATH (checkpoint.py subprocess); repo remote origin = https://github.com/derekluxe-coder/hunter-knotts.git (push target of maybe_push)
  - sh (Git Bash) for the commit-msg wrapper and install.sh
  - Claude Code hook protocol (stdin JSON, hookSpecificOutput.permissionDecision, exit codes, $CLAUDE_PROJECT_DIR available but unused)
  - ~/.claude/settings.json (global; read at every guarded tool call for routing)
  - stdlib only: json, os, re, sys, pathlib, subprocess, time, tempfile
  - ruff 0.16.7 / pyflakes in .claude/venv (lint only)
Reads (8): ~/.claude/settings.json (env.ANTHROPIC_BASE_URL); os.environ ANTHROPIC_BASE_URL; .claude/session-state/checkpoint_state.json; .claude/session-state/push_state.json; git status --porcelain / git diff --cached --name-only HEAD output; stat/isdir of candidate write targets (nlink check); commit message file ($1) in commit-msg; tools/git-hooks/commit-msg (install.sh)
Writes (6): checkpoint.py: .claude/session-state/checkpoint_state.json.tmp -> checkpoint_state.json (os.replace), push_state.json; git index (`git add -- <paths>`), commits on the current branch with subject 'checkpoint: <paths>[:60]', `git push origin main` (debounced 600 s); checkpoint.py --selftest: scratch/tk_results/.checkpoint_selftest (created, committed, git rm --cached, committed, unlinked) + an undebounced real push; pre-tool-guard.py --selftest: %TEMP%/guard_v5_*/settings.json, never removed (7 leaked dirs measured); pre-tool-guard.py: stdout JSON deny payload; stderr warnings; install.sh: .git/hooks/commit-msg; commit-msg: stderr only
Executed: RAN: `python .claude/hooks/pre-tool-guard.py --selftest` -> 19/19 PASS, "V5 SELFTEST PASS", exit 0 (covers only the v5 additions: git-add-all regex, record-write regex, routing detection; the ~600 lines of deletion/write-target logic have no selftest on disk - the "13/13 battery" named in commit 20039c6 is not in the tree). NOT RUN, deliberately: `python .claude/hooks/checkpoint.py --selftest` - it is not read-only: lines 252-259 do a real `git add` + `git commit` twice against the live repo, and because line 246 redirects STATE_DIR to a fresh temp dir, maybe_push() (line 179 -> 155) always performs a real `git push origin main`. History shows 12 prior runs (12 "checkpoint: selftest clean...
Raw findings: 17 bugs, 10 slop (pending verification)
Notes: WHAT A REPAIR PLANNER MUST KNOW. (1) checkpoint.py --selftest is NOT read-only - I refused to run it; do not let any automation run it until bug 1 is fixed (each run = 2 commits on main + 1 push, and it has already swept unrelated staged files into a 'selftest' commit, 68c56ef). (2) The live guard denied three of my read-only audit commands; any test battery for the guard must be written from token lists (e.g. \"-del\"+\"ete\", labels without 'git add -A' or '> b:') or the guard denies running its own tests - this is why the '13/13 battery' from commit 20039c6 is probably not on disk. Persist my 48+10 cases as tools/guard_selftest.py before touching any regex. (3) Judged DELIBERATE, not slop: fail-open on unparseable stdin vs fail-closed on wrong types (documented lines 8-10); the blanket `except Exception` in checkpoint.py main (FAIL-SILENT contract line 20; ruff BLE001 is noise here); match_patterns vs match_patterns_quote_aware; the hook's own routing_is_zai copy (hooks must stay stdlib-only); denying `find -delete` / `rm -rf` tokens even inside interpreter heredoc text (the docstring's stated scope); the commit-msg name-shape rule rejecting ordinary Title-Case subjects; the ssh/interpreter payload re-scanning; the checkpoint hook committing record/ regardless of routing (the guard blocks the write first). (4) The four guard regex bugs (spliced-command, var-indirect, rm long options, comparison-as-redirect) share one root: 'any flag containing r' and 'quoted first token...

### hooks-gates
Purpose: The Claude Code hook harness that machine-enforces the constitution: SessionStart snapshots (baseline for the progress gate, armed-state warnings), constraint re-injection after compaction (PIN.md), subagent lineage logging, and three independent Stop gates (pre-commit must pass; a session that touched record/ must show a queue-ledger movement, a filed report, or a fresh single-use BREAK_GLASS; Derek's mid-session corrections must be absorbed into NEXT_SESSION.md). settings.json wires them; PIN.md is the payload of the re-injection hook; rules/HOOK_INSTRUCTIONS.md is a (completed) 4 Sep wor...
Files read: 11; not read: []
Entrypoints (12):
  - .claude/settings.json -> read by the Claude Code engine; every hook is launched as "C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe" <hook> with a JSON payload on stdin (hardcoded absolute interprete...
  - .claude/hooks/session-baseline.py -> SessionStart, all sources, no explicit timeout (engine default 60 s); writes .claude/session-state/<sid>.json
  - .claude/hooks/armed-check.py -> SessionStart, all sources, timeout 60; also `--selftest` (fixture-only). No `--help`: any other argv runs the live path
  - .claude/hooks/pin_reinject.py -> SessionStart with matcher "compact" (timeout 60) AND UserPromptSubmit (timeout 30); also `--selftest`
  - .claude/hooks/subagent_log.py -> SubagentStop, timeout 30 (payload fields agent_type/agent_id verified populated in 36 live lines)
  - .claude/hooks/stop-gate.py -> Stop, timeout 960
  - .claude/hooks/progress_gate_v2.py -> Stop, timeout 300; also `--selftest`
  - .claude/hooks/corrections-gate.py -> Stop, timeout 60
  - .claude/hooks/progress-gate.py (v1) -> NOT registered anywhere (settings.json Stop entries are stop-gate.py:86, progress_gate_v2.py:95, corrections-gate.py:104); only references are progress_gate_v2.py:21 'REVERT: rep...
  - .claude/PIN.md -> read by pin_reinject.py:75 and printed to stdout (added to context)
  - rules/HOOK_INSTRUCTIONS.md -> human-read work order; referenced only by publish.py:103 comment; both changes it prescribes are already applied (publish.py:102, :220-223)
  - Stop hooks fire at the END OF EVERY ASSISTANT TURN, not at session end; all three run in parallel as independent processes on each Stop event
Internal deps (12):
  - .claude/settings.json -> executes .claude/hooks/session-baseline.py, armed-check.py, pin_reinject.py, pre-tool-guard.py, checkpoint.py, subagent_log.py, stop-gate.py, progress_gate_v2.py, corrections-gate.py
  - .claude/hooks/pin_reinject.py -> reads .claude/PIN.md; reads/writes .claude/session-state/pin_state.json; stats/reads/deletes .claude/BREAK_GLASS; appends .claude/session-state/breakglass_log.jsonl
  - .claude/hooks/session-baseline.py -> writes .claude/session-state/<sid>.json (read by progress_gate_v2.py:154-155 and progress-gate.py:144-145); reads record/persons.json, record/negatives.json, record/identities.json...
  - .claude/hooks/progress_gate_v2.py -> reads .claude/session-state/<sid>.json; reads record/queue_ledger.json (written by tools/queue_ledger.py:138-148, movement keys slot/action/via/kind/ts_epoch); reads .claude/sessio...
  - .claude/hooks/progress-gate.py (v1) -> reads the same baseline; executes tools/night_owner.py (exit 1 = ACTIVE); reads record/persons.json, negatives.json, identities.json; reads .claude/session-reports/<sid>.txt
  - .claude/hooks/corrections-gate.py -> stats NEXT_SESSION.md (mtime); reads ~/.claude/projects/**/<sid>.jsonl (transcript_path from payload first)
  - .claude/hooks/stop-gate.py -> executes .claude/venv/Scripts/python.exe -m pre_commit; requires .pre-commit-config.yaml; runs git diff --name-only -z HEAD (whole shared working tree)
  - .claude/hooks/armed-check.py -> reads .claude/scheduled_tasks.json (fields tasks[].id/createdAt/lastFiredAt/recurring verified present) and ~/.claude/settings.json env.ANTHROPIC_BASE_URL; writes .claude/session-state/...
  - .claude/hooks/subagent_log.py -> appends scratch/subagent_log.jsonl (banked by checkpoint.py; counted by tools/status_dashboard.py:141 and tools/post_session_audit.py)
  - tools/status_dashboard.py:123-138, tools/post_session_audit.py:84-95, tools/daily_check.py:73-76 -> read .claude/BREAK_GLASS age, pin_state.json, breakglass_log.jsonl (consumers of hook outputs)
  - rules/HOOK_INSTRUCTIONS.md -> describes publish.py [3b] and the _tools list; rules_gate.py; record/rules.json
  - CLAUDE.md:37-41 and .claude/PIN.md:8-9 and NEXT_SESSION.md:206-207 -> the BREAK_GLASS contract that progress_gate_v2.py and pin_reinject.py implement (CLAUDE.md omits the single-use clause that PIN.md and NEXT_SESSION...
External deps (7):
  - Python 3.10 at C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe (hardcoded in settings.json; system interpreter, stdlib only)
  - .claude/venv/Scripts/python.exe with pre-commit installed (stop-gate.py); pre-commit hooks repo github.com/pre-commit/pre-commit-hooks v6.0.0 (network on first environment install; two of its hooks auto-rewrite files)
  - git (all gates; shared working tree; origin/main for armed-check)
  - powercfg (Windows-only; armed-check.py:93)
  - Claude Code hook protocol: stdin JSON (session_id, transcript_path, stop_hook_active, hook_event_name, source), exit 2 = block, other non-zero = non-blocking error; env CLAUDE_CODE_STOP_HOOK_BLOCK_CAP=24, PYTHONUTF8=1
  - ~/.claude/settings.json (routing detection: 'z.ai' in ANTHROPIC_BASE_URL) and ~/.claude/projects/<project>/<sid>.jsonl transcripts (corrections-gate)
  - ruff 0.16.7 and pyflakes in .claude/venv (used for this audit only)
Reads (14): .claude/session-state/<sid>.json; .claude/session-state/pin_state.json; .claude/BREAK_GLASS (stat + text); .claude/PIN.md; .claude/session-reports/<sid>.txt; .claude/scheduled_tasks.json; ~/.claude/settings.json (env.ANTHROPIC_BASE_URL only); ~/.claude/projects/**/<sid>.jsonl; NEXT_SESSION.md (mtime only); record/queue_ledger.json; record/persons.json, record/negatives.json, record/identities.json, record/routes_log.jsonl (session-baseline; v1 gate); .pre-commit-config.yaml; git status --porcelain, git diff --name-only, git rev-parse HEAD, git log origin/main..HEAD; powercfg /q SCHEME_CURRENT SUB_SLEEP STANDBYIDLE
Writes (10): .claude/session-state/<sid>.json (+ .<sid>.tmp) and deletion of .claude/session-state/*.json older than 7 days (session-baseline.py); .claude/session-state/pin_state.json (+ pin_state.tmp) (pin_reinject.py); .claude/session-state/breakglass_log.jsonl (append: pin_reinject.py sweep, progress_gate_v2.py consume); .claude/BREAK_GLASS deletion (pin_reinject.py when >12 h; progress_gate_v2.py on every granted use); .claude/session-state/routing-<sid>.txt (armed-check.py); .claude/session-reports/ directory creation (session-baseline.py); scratch/subagent_log.jsonl (append, subagent_log.py); stdout context injection: PIN.md text (pin_reinject.py) ; stdout JSON {decision: block, reason} (three S...
Executed: Read every line of all 11 files. Static: ruff 0.16.7 (E,F,W,B,RET,SIM,UP,PLW; E501 ignored) reports 44 findings across the 8 hooks, all cosmetic except: F401 armed-check.py:20 unused `glob`; F541 progress-gate.py:147; B904 progress_gate_v2.py:125; RET503 progress_gate_v2.py:130; E741 `l` at armed-check.py:64 and progress_gate_v2.py:116; SIM115 unclosed files x9 (armed-check, session-baseline:72). pyflakes: only the F401 and F541. Selftests under the registered interpreter (Python310): armed-check --selftest 5/5 PASS; pin_reinject --selftest 5/5 PASS (I verified .claude/BREAK_GLASS was ABSENT first, because that selftest's first three handle() calls hit the real path); progress_gate_v2 --s...
Raw findings: 16 bugs, 19 slop (pending verification)
Notes: CONFIRMATIONS THE ORCHESTRATOR ASKED FOR. (1) progress-gate.py (v1) is confirmed unregistered; settings.json registers only progress_gate_v2.py for Stop (line 95). Classified dead-code kept as a documented revert path; deleting it requires rewriting v2:21 and dropping session-baseline's four v1-only fields. (2) progress_gate_v2.py:125-130 — B904 is cosmetic (the message embeds `e`), RET503 is a real fragility: main() has no terminal return because block() sys.exits from inside a helper typed `-> int`; see the medium bug at line 58. (3) FAIL-SILENT audit per hook: armed-check hides git/powercfg/stamp failures (67-68, 83-84, 102-103) — the unpushed check is the one that matters (medium bug). corrections-gate warns on every skip except unparseable timestamps (107-108, low). pin_reinject hides unlink/log failures (70-71). progress_gate_v2 hides unlink/log failure in audit_breakglass (87-88, medium) and, worse, has NO handler at all for unexpected exceptions (high: exit 1 = fail open, contradicting its docstring). session-baseline: blanket `except Exception` at 35-36, 46-47, 93 is documented fail-open for a SessionStart hook — deliberate, but its consequence under v2 is now fail-CLOSED for the next record touch (medium bug at line 9). stop-gate warns on every skip; fine. subagent_log prints and continues; fine. progress-gate v1: `except Exception` everywhere — the pattern v2 replaced; unregistered. (4) BREAK_GLASS consistency: TTL 12 h agrees in pin_reinject:36, v2:46, status_d...

### publish
Purpose: publish.py is the single-command build/render/sync/gate/verify/deploy pipeline: it runs build.py, renders both front pages from their snap/ shells via generate.py, syncs record/, scripts, database.html and media into deploy/main and deploy/share, runs ~30 completeness and judgement gates (integrity, no-guess, rules, attribution, exhaustion, verification ledger, sweep, arith, tworead, OCR, GEDCOM, tree parity), writes the scorecard and RESUME.md blocks, rebuilds record/deploy_manifest.json, and on --deploy enforces a clean git tree, uploads both trees through netlify.py and re-verifies the l...
Files read: 5; not read: []
Entrypoints (9):
  - publish.py (no flags) = READY mode: [0] tool-change ledger -> [1] build.py (fail-fast) -> [2] render both shells -> [3] sync to deploy/main+share -> [3b] integrity/no_guess/rules_gate/attribution/exhaustion/verificati...
  - publish.py --verify-live (without --deploy): the entire READY pipeline (including all record/ and deploy/ rewrites) minus RESUME.md regeneration, then verify_live() fetches both live sites and compares
  - publish.py --deploy [--verify-live]: READY pipeline, then [8] clean-tree guard (git status --porcelain -- record deploy tools *.py, basenames in _DERIVED exempt; --i-know-the-tree-is-dirty bypass), netlify.py main, ne...
  - netlify.py <tree> <main|share> [--dry-run]: called by publish.py [8] via run_quiet(); needs NETLIFY_AUTH_TOKEN or HK_NETLIFY_TOKEN; optional HK_NETLIFY_SITE_ID_MAIN/SHARE
  - tools/close_print.py: step 1 runs publish.py (dry), step 2 commits explicit paths + pushes, step 3 runs publish.py --deploy --verify-live, step 3b commits record/ deploy/ derived outputs, step 4 alignment_check.py
  - CLAUDE.md session-start order item 5 ('gate before close-out: python publish.py'); .claude/scheduled_tasks.json nightly prompt ('confirm python publish.py reports READY'); tools/night_run.bat allowlists Bash(python pu...
  - bootstrap.py downloads record/publish.py and 18 other scripts from https://dmhtree.netlify.app/record/ (the reason the .py copies are shipped)
  - out/VALIDATION.txt: written by build.py:519 every build, copied by publish.py:184 to deploy/*/record/VALIDATION.txt
  - record/VALIDATION.txt: only ever placed there by bootstrap.py:35 (downloads it from the site); nothing in the pipeline refreshes it
Internal deps (17):
  - publish.py -> imports tools/atomic_json.py (write_atomic) at line 38
  - publish.py -> imports rules/checks/check_attribution.py (evaluate) at 227-228
  - publish.py -> imports rules/checks/check_exhaustion.py (evaluate) at 240
  - publish.py -> imports ocrcheck.py (check) inside try at 809-811
  - publish.py -> executes build.py (137), generate.py x2 (156), integrity.py (200), no_guess_audit.py (209), rules_gate.py (219), completion.py (297), sweep.py (745), arith.py (840), tworead.py (858), verify.py --manifes...
  - publish.py -> hashes 48 files in the _tools ledger (95-107): root scripts, tools/*.py, rules/checks/*.py, record/policy.json, record/priorities.json (entry 'prose.json' points at a nonexistent root file)
  - publish.py -> reads-output-of build.py: out/persons_joined.json, out/index.html, out/index_main.html (via generate.py), out/hunter-knotts.ged, out/VALIDATION.txt
  - publish.py -> reads-output-of completion.py: record/completion.json (copied at 303-306)
  - publish.py -> reads-output-of verify.py --manifest: record/deploy_manifest.json (copied at 1014-1017)
  - publish.py -> reads-output-of tools/build_ledger.py: record/verification_ledger.json (254-255)
  - generate.py -> reads snap/main/index.html as SHELL unless HK_SHELL is set (generate.py:32); publish.py swaps that file in place (153-159) instead of using HK_SHELL
  - tools/close_print.py -> executes publish.py (dry, then --deploy --verify-live) and writes/reads scratch/night/DEPLOY_ALARM.txt
  - tools/daily_check.py -> reads scratch/night/DEPLOY_ALARM.txt (written by publish.py 1153-1161) and reports standing alarms
  - tools/alignment_check.py -> reads record/deploy_manifest.json produced in the publish run
  - verify.py -> reads record/deploy_manifest.json; SELF_REFERENTIAL exclusion set (verify.py:41-43) overlaps publish.py's exclusion sets at 526 and 1132
  - bootstrap.py -> reads-output-of publish.py sync: downloads deploy/*/record/*.py, record/*.json, VALIDATION.txt from the live site
  - netlify.py -> reads the deploy/<site> tree passed by publish.py; no other internal imports
External deps (9):
  - Netlify REST API https://api.netlify.com/api/v1 (sites list, deploy create with SHA-1 digests, file PUT, deploy poll)
  - env NETLIFY_AUTH_TOKEN or HK_NETLIFY_TOKEN (required for any netlify.py run including --dry-run)
  - env HK_NETLIFY_SITE_ID_MAIN / HK_NETLIFY_SITE_ID_SHARE (optional site-id override)
  - env HK_ROOT (publish.py root override, passed to integrity.py/completion.py), HK_SHELL (generate.py, unused by publish.py)
  - env PYTHONUTF8=1 — set only in .claude/settings.json; not set at Windows user/machine level (verified via registry query)
  - live sites https://dmhtree.netlify.app/ and https://dmhtree-share.netlify.app/ (verify_live fetches index, database.html, 8 record files, 4 newest images)
  - git CLI (clean-tree guard, line 1135)
  - tesseract via ocrcheck.py (optional; any failure is swallowed)
  - Python stdlib only: json, subprocess, shutil, hashlib, urllib, tempfile, datetime, re, html
Reads (8): snap/main/index.html, snap/share/index.html (shells); out/persons_joined.json, out/index.html, out/index_main.html, out/hunter-knotts.ged, out/VALIDATION.txt; record/events.json, sources.json, readings.json (3x), verification_ledger.json, prose.json, persons.json (size), conflicts.json (3x), negatives.json, RESUME.md, .tool_hashes.json, .last_scorecard.json, completion.json, deploy_manifest.json; record/*.json|*.md|*.jsonl and record/archives/* (sync), every file in record/ (byte-identity check); deploy/main/** and deploy/share/** (parity, image references, chart P arrays); snap/main/media|mediacat/* (source for images missing from a deploy tree); root *.py (human-claim regex scan, lines ...
Writes (13): deploy/{main,share}/index.html (rendered front pages); deploy/{main,share}/database.html; deploy/{main,share}/record/*.json|*.md|*.jsonl, record/archives/*, 12 root scripts, persons_joined.json, hunter-knotts.ged, VALIDATION.txt, completion.json, RESUME.md, deploy_manifest.json; deploy/{main,share}/media|mediacat/* (copied from snap/main when absent); record/hunter-knotts.ged, record/persons_joined.json (copied from out/ at 171-174); record/RESUME.md (SCORECARD and TARGETS marker blocks, 963 and 1003, non-atomic); record/.last_scorecard.json (write_atomic, 917); record/.tool_hashes.json (non-atomic json.dump, 1090, success only); snap/main/index.html (temporarily overwritten with the shar...
Executed: Ran `python netlify.py --help`: hit the argv<3 branch, printed the module docstring, exit 1, no token read and no network call (token() is only reached after argv validation). Did NOT run publish.py: it has no argparse/--help path and executes build.py at line 137 on import, so every invocation is a write. pyflakes on publish.py and netlify.py: no findings. ruff: 75 findings, all in publish.py (SIM115 unclosed open() ~20x, BLE001 blind except at 814/829/1044/1064/1074/1081, PLW1510 subprocess.run without check at 745/840/858/1135, DTZ005 naive datetime.now at 1155, FURB167, I001). Verified by cmp that all 12 deploy/*/record/*.py copies are byte-identical to root; git tracks deploy/ (1036 ...
Raw findings: 14 bugs, 11 slop (pending verification)
Notes: DELIBERATE, NOT SLOP: (1) the layered byte checks — record/ vs both trees (517-537), main vs share parity (866-883), and live-vs-tree in verify_live (1067-1076) — each closes a distinct recorded incident and the file's stated design is completeness at every boundary; (2) each of the dozen judgement gates (integrity, no_guess, rules_gate, attribution, exhaustion, verification ledger, sweep, arith, tworead, GEDCOM, conflict marks, grade-lowering, human-claim regex) guards a named incident and is not redundant with another; (3) close_print's two-pass dance (dry run, commit, then --deploy --verify-live) is what makes deploy-what-is-committed work today — the second pass re-runs the entire pipeline (~all gates twice per close print), which is inefficiency by design rather than slop; (4) hollow-test: not applicable — neither file has a selftest, and no assertion-free tests were found.  MODE MAP AND WRITE SET are in entrypoints/writes. Key facts a repair planner needs: (a) --verify-live is NOT read-only (bug at 899) and shares 100% of the write path with READY; (b) --deploy --verify-live is the only combination close_print uses, and there --verify-live's sole effect is _VERIFY_ONLY=True which suppresses RESUME.md regeneration — the name is misleading but the behaviour is right (deploys the committed RESUME.md); (c) a direct `publish.py --deploy` without --verify-live regenerates RESUME.md's date block and deploys it uncommitted because RESUME.md is in _DERIVED; (d) the run leaves...

### build-integrity
Purpose: Four root-level scripts that turn record/*.json into deliverables and gate them. build.py (521 lines, module-level script): mints permanent P-ids into record/idmap.json, joins events onto persons, writes out/persons_joined.json, out/hunter-knotts.ged (living suppressed), out/index.html (becomes database.html on both sites) and out/VALIDATION.txt with 19 self-checks; exit 1 on any FAIL. integrity.py (721 lines, module-level, read-only): the judgement gate over record/ — checks A (contradiction), B (impossible dates), C (unnamed identity), D (uncorroborated), E (stale conflict), F (orphan quo...
Files read: 4; not read: []
Entrypoints (4):
  - build.py: `python build.py` (no args; everything runs at import, no main guard). Called by publish.py:136 `run([PY, "build.py"])`, which is called by tools/close_print.py:68/106 (nightly, out-of-session). Deployed byt...
  - integrity.py: `python integrity.py` (HK_ROOT env optional). Called by publish.py:207 as a subprocess (publish fails on nonzero or on 'Traceback' in output, publish.py:287-289) and by verify_all.py:45. Deployed to reco...
  - verify.py: `python verify.py --manifest <deploy_root>` (called by publish.py:1024 with deploy/main; WRITES record/deploy_manifest.json) or `python verify.py` (network verify of both sites; called by verify_all.py:50)....
  - verify_all.py: `python verify_all.py [--offline]`, manual only. Not in publish.py _tools, not deployed, not in bootstrap SCRIPTS; only references are 'Claude outputs/hunter-knotts-attribution-audit.md' and tools/close...
Internal deps (11):
  - build.py -> reads record/persons.json, record/events.json, record/sources.json, record/conflicts.json, record/negatives.json, record/idmap.json; tests existence of snap/main/<source id> (build.py:477); imports no proj...
  - build.py -> writes record/idmap.json (atomic via record/.idmap.*.tmp), out/persons_joined.json, out/hunter-knotts.ged, out/index.html, out/VALIDATION.txt
  - integrity.py -> imports look.py (opened_units) via sys.path.insert(0, ROOT) (integrity.py:263-264); look.py reads record/read_log.jsonl
  - integrity.py -> imports rules/checks/check_identity.py, check_review.py, check_route_log.py, check_reader_policy.py, check_cutoff_lock.py, check_negatives.py (integrity.py:664-666); signatures verified to match the ca...
  - integrity.py -> reads record/events.json, persons.json, conflicts.json, negatives.json, sources.json, veins.json, RESUME.md, policy.json, identities.json, reviews.json, readings.json, routes_log.jsonl (twice: check_cu...
  - verify.py -> reads record/deploy_manifest.json (verify mode); walks <deploy_root> and writes record/deploy_manifest.json (--manifest mode)
  - verify_all.py -> subprocess rules/checks/check_attribution.py with out/persons_joined.json + record/sources.json (verify_all.py:40-42); subprocess integrity.py (45); subprocess verify.py (50); imports rules/checks/che...
  - publish.py -> build.py (136), integrity.py (207), verify.py --manifest (1024); copies out/index.html to deploy/*/database.html (189) and out/persons_joined.json into record/
  - bootstrap.py -> downloads build.py, verify.py, integrity.py (not verify_all.py) from the live record/ tree
  - tools/close_print.py -> publish.py (which -> build.py/integrity.py/verify.py); git-adds verify.py, verify_all.py, integrity.py, build.py by explicit path
  - out/persons_joined.json (build.py) -> consumed by verify_all.py stage 1 and by publish.py; deployed as record/persons_joined.json and fetched back by verify_all.py stage 4
External deps (5):
  - Python 3.10.6 (system `python` and .claude/venv both 3.10.6) — build.py:494-495 and :508 carry workarounds for the 3.10 f-string backslash/nested-quote limitation
  - stdlib only: json, os, re, html, hashlib, sys, datetime, tempfile, unicodedata, random, urllib.request, subprocess
  - https://dmhtree.netlify.app/ and https://dmhtree-share.netlify.app/ (verify.py:22-23, verify_all.py:26) — verify.py no-arg mode and verify_all.py stages 3-4 make live HTTPS GETs with UA 'Mozilla/5.0', timeout 90s
  - PYTHONUTF8=1 environment variable — required for correct UTF-8 handling in all four files (see bug on encoding); set only by .claude/settings.json:4 and by tools/*.py (close_print.py:26 etc.), NOT a persistent user/sy...
  - ruff / pyflakes in .claude/venv (dev-time only)
Reads (20): record/persons.json; record/events.json; record/sources.json; record/conflicts.json; record/negatives.json; record/idmap.json; record/veins.json; record/RESUME.md; record/policy.json; record/identities.json; record/reviews.json; record/readings.json; record/routes_log.jsonl; record/read_log.jsonl (via look.py); record/deploy_manifest.json; scratch/vision_test/engine/runs.json; snap/main/<source id> (existence only, build.py:477); deploy/main/** (walked by verify.py --manifest); out/persons_joined.json and out/hunter-knotts.ged (build.py re-reads its own GEDCOM at :487; verify_all.py:41 passes persons_joined to check_attribution); https://dmhtree.netlify.app/<manifest path> and https://dmh...
Writes (8): record/idmap.json (build.py:54-61, atomic replace via record/.idmap.<rand>.tmp); out/persons_joined.json (build.py:194, LF, no encoding arg); out/hunter-knotts.ged (build.py:314, utf-8 LF); out/index.html (build.py:446, utf-8, CRLF on Windows — measured 60 CRLF; byte-copied by publish.py:189 to deploy/*/database.html); out/VALIDATION.txt (build.py:519, no encoding, CRLF on Windows — measured 27 CRLF); record/deploy_manifest.json (verify.py:101, --manifest mode; no newline arg — measured 2069 CRLF; committed as-is under .gitattributes `* -text`); __pycache__/*.pyc for the four files and imported modules (side effect of any run); integrity.py and verify_all.py write nothing (verified: no wr...
Executed: ruff (venv 0.x, default rules): 50 findings across the 4 files — build.py 14 (I001, F401 hashlib, 6x SIM115, SIM905, 4x FURB167, UP031), integrity.py 23 (I001 x2, 12x SIM115, 3x BLE001, 5x FURB167, SIM102), verify.py 7, verify_all.py 6 (3x PLW1510, UP031, BLE001, I001). Explicit `--select B007,PLW0603`: build.py:146 B007 `pid` unused and build.py:451 PLW0603 `global fails` both confirmed. pyflakes: 1 finding (build.py:21 hashlib unused). RAN `python integrity.py` with HK_ROOT set (read-only, verified no writes): exit 0, 'hard errors : 0', 'warnings : 220', printed only 25; in-process exec with sys.exit stubbed gives the full distribution C=2 D=42 F=29 COVERAGE=64 I=7 J=71 R=5, OPENED=87 u...
Raw findings: 11 bugs, 12 slop (pending verification)
Notes: MEASURED VS INFERRED: everything under execution_status and every bug's failure_scenario that says 'measured' was observed by running the read-only scripts or a read-only Python probe; nothing was edited, committed, or published, and record/ was only read. The prior 'collapsed' claim is not supported for this subsystem: all four files compile, integrity.py exits 0 with 0 hard errors, verify_all --offline passes, VALIDATION.txt is 19/19. The real problems are guards that cannot fire or are mis-pointed, not crashes.  JUDGED DELIBERATE (not slop): (1) verify_all.py stage 4 re-running the attribution guard on data fetched from both live sites duplicates stage 1 by design ('belt and suspenders', docstring :14-15). (2) integrity.py:703 blanket except around the N/O/P/Q/L/R block converting any crash to err('N', 'the judgement gates CRASHED') and :616 for veins.json — rule 20 'a check that dies is not a check that passed'. (3) verify.py:84 / verify_all.py:67 broad excepts around network calls record the error as a value and fail the stage. (4) All three module-level scripts (build.py, integrity.py, verify_all.py) executing at import with no main guard — a house style; the cost is that they cannot be imported for testing (I had to exec integrity.py with sys.exit stubbed to see the full warning list). (5) Grandfathering (GRANDFATHER_CUTOFF 'E0071' string comparison, integrity.py:199/204) works for 4-digit zero-padded ids and is documented policy.  FOR THE REPAIR PLANNER: (a) build....

### generate-completion
Purpose: Front-page generation and its satellite checks. generate.py rebuilds the whole `var P = [...]` card array of the chart page from the database (out/persons_joined.json + record/{events,sources,conflicts,prose}.json) into a frozen HTML shell (snap/main/index.html), then patches shell furniture (column cap, board width, nav buttons, zoom/find UI, counts, Rev stamp) and self-verifies. completion.py computes the twelve-item thoroughness checklist per person and writes record/completion.json. no_guess_audit.py is a publish gate over the machine-reading logs (scratch/skip_log.jsonl, scratch/read_l...
Files read: 7; not read: []
Entrypoints (8):
  - generate.py: `python generate.py` (no args, no argparse; loads JSON at import; env HK_ROOT, HK_SHELL). Run by publish.py:157 `run([PY, "generate.py"])` once per site after publish.py:156 swaps each site's shell into s...
  - completion.py: `python completion.py` (no args; env HK_ROOT). Run by publish.py:303 at step [3c]; writes record/completion.json, copied to deploy/*/record at publish.py:314-316.
  - no_guess_audit.py: `python no_guess_audit.py` -> exit code. Run by publish.py:211; rc!=0 -> `fail("no-guess audit FAILED ...")` blocks publish.
  - audit.py: manual only, `python audit.py`; fetches https://dmhtree.netlify.app/ (page, database.html, record/hunter-knotts.ged). NOT executed by publish.py (only listed in the _tools ledger publish.py:101-102 and synce...
  - view.py: manual, `python view.py <image> <unit> [note]`; imports look.py; writes view_out/<stem>__<label>.png and (via look.note) appends record/read_log.jsonl.
  - bootstrap.py: manual cold start per its docstring: `curl -s https://dmhtree.netlify.app/record/bootstrap.py -o bootstrap.py && python3 bootstrap.py` in an empty directory; downloads record/, scripts, both shells, medi...
  - harvest.py: manual, RUN ONCE migration (`python harvest.py`); writes record/persons.json and record/prose.json.
  - All seven files are copied to deploy/<site>/record/ by publish.py:186 and served publicly; publish.py:382 hard-requires record/bootstrap.py, completion.py, audit.py, generate.py, harvest.py in both deploy trees.
Internal deps (10):
  - publish.py -> executes generate.py (line 157), completion.py (303), no_guess_audit.py (211); copies all seven to deploy/*/record (186); requires five of them in deploy (382).
  - generate.py -> reads out/persons_joined.json (produced by build.py), record/events.json, record/sources.json, record/conflicts.json, record/prose.json, snap/main/index.html; writes out/index_main.html.
  - generate.py:264 -> reads record/prose.json keyed by ahn; harvest.py:71,79 writes record/prose.json keyed by person id (mismatch, see bugs).
  - completion.py -> reads out/persons_joined.json, record/events.json, record/negatives.json; writes record/completion.json (copied by publish.py:314-316).
  - audit.py -> reads out/persons_joined.json, record/{events,sources,conflicts}.json; parses the `var P` array that generate.py emits on the live page.
  - no_guess_audit.py -> reads scratch/skip_log.jsonl, scratch/read_log.jsonl (appended by scratch/tk_pipeline.py:41, scratch/g12_bands.py:89, scratch/s1880_bands.py:75, scratch/prep_de/pull_0017.py:55), scratch/tk_result...
  - view.py -> imports look.py; look.note() appends record/read_log.jsonl (look.py:45). integrity.py:311-329,638 reads that record/ log. .claude/hooks/checkpoint.py:49 checkpoints scratch/read_log.jsonl (a different file).
  - bootstrap.py -> downloads record/* incl. persons_joined.json, prose.json; downloads the 19 SCRIPTS (incl. all seven here) from <MAIN>/record/; downloads snap/main + snap/share shells; reads record/sources.json; seeds ...
  - harvest.py -> reads snap/main/index.html and record/persons.json; writes record/persons.json, record/prose.json (consumed by generate.py:40).
  - generate.py, audit.py, harvest.py, publish.py:81 -> four copies of the same `var P = [` bracket parser (generate.py has it twice: 270-282 and 782-793).
External deps (5):
  - Python 3.10.6 stdlib only for generate.py, completion.py, audit.py, no_guess_audit.py, bootstrap.py, harvest.py
  - Pillow (PIL.Image) for view.py:42
  - HTTPS: https://dmhtree.netlify.app/ (audit.py:16, bootstrap.py:27), https://dmhtree-share.netlify.app/ (bootstrap.py:28), via urllib.request
  - Environment: PYTHONUTF8=1 from .claude/settings.json:4 -- every text open() in all seven files omits encoding=, so correct handling of umlauts depends on this variable (measured: utf8_mode=1 only because the harness s...
  - ruff/pyflakes in .claude/venv (lint only)
Reads (13): out/persons_joined.json (generate, completion, audit); record/events.json (generate, completion, audit); record/sources.json (generate, audit, bootstrap); record/conflicts.json (generate, audit); record/prose.json (generate; optional); record/negatives.json (completion); record/persons.json (harvest); snap/main/index.html (generate via HK_SHELL default; harvest); scratch/skip_log.jsonl, scratch/read_log.jsonl, scratch/tk_results/coverage_ledger.json (no_guess_audit); record/archives/matricula_<vol>_frames.json for 5 volumes (no_guess_audit); live https://dmhtree.netlify.app/ index, database.html, record/hunter-knotts.ged (audit); live record/*, record/archives/*, scripts, media/, mediacat...
Writes (7): out/index_main.html (generate); record/completion.json (completion); record/persons.json, record/prose.json (harvest -- destructive, run-once); record/read_log.jsonl via look.note (view); view_out/<stem>__<label>.png (view); record/*, record/archives/*, all 19 scripts at repo root, snap/main/index.html, snap/share/index.html, snap/main/media/*, snap/main/mediacat/*, deploy/{main,share}/** (bootstrap); no_guess_audit.py and audit.py write nothing
Executed: py_compile: all seven compile. ruff (F,E,W,B,RET,SIM) + pyflakes run from .claude/venv: F401 unused imports audit.py:11 sys, :12 defaultdict; completion.py:19 sys, :20 Counter; no_guess_audit.py:18 math; bootstrap.py:25 hashlib; F841 bootstrap.py:166 `ok`; F841 (pyflakes) bootstrap.py:84 `_e`; F541 completion.py:156; RET503 bootstrap.py:50 and harvest.py:33; SIM102 completion.py:101, generate.py:205; E741 audit.py:68, generate.py:195; plus many SIM115/E401/E701/E702 style hits. Ran `python no_guess_audit.py` (read-only): rc=0, "coverage ledger enumerates all 1245 mapped frames (174 machine reads logged)" / "every skip proven, logs intact". Ran `python view.py` with no args: prints usage v...
Raw findings: 12 bugs, 17 slop (pending verification)
Notes: What I judged deliberate and did NOT flag: generate.py's post-generation self-checks at 807-815 and 823-825 (re-verifying the cap, board width, nav buttons and prose carry after the regexes ran) are the constitution's 'verify after the fact' pattern; the never-lower tier rule; the abort on unrenderable tags (333-342); the per-site double run of generate.py driven by publish.py. The record/ vs scratch/ read_log split may be deliberate (human-view log vs machine-read log) but the identical filename is listed as drift because the docstrings contradict each other.  Facts a repair planner must know: (1) generate.py's SHELL is always snap/main/index.html; publish.py copies each site's shell there in turn and restores the main shell from TMP afterwards, so nothing generate.py writes ever feeds back into the shell -- but both shells have ALREADY been refreshed from a deployed page at some point (they contain zoomctl, findbox, data-ahn, hascf and one cfmark span, and say Wd=PADL+10*COLW), which is why the cfmark patch now double-applies and the Rev counter is stuck at 188. (2) The bracket parser must be extracted once and reused in five places; do not fix it in one file only. (3) harvest.py is superseded and dangerous; retiring it requires edits to publish.py:186 and :382 and bootstrap.py:41-43, all outside this subsystem. (4) bootstrap.py cannot currently complete a cold start because publish.py never ships 8 of its 19 required scripts -- the fix belongs in publish.py's sync list ...

### ocr-image
Purpose: Eight standalone, root-level verification tools built 31 Aug - 5 Sep 2026 after specific misreadings (1839-for-1829 stone, Bruenner/Brueckner confusions). Three are publish.py gates run as subprocesses (sweep.py: biology/consistency sweep over record/*.json, fails publish on IMPOSSIBLE; arith.py: internal-arithmetic check of ages vs years in event quotes, fails publish on BROKEN; tworead.py: two-pass crop comparison, now effectively a reporter for the reading-engine ledger). ocrcheck.py is imported by publish.py and cross-checks transcriptions against tesseract where the machine can read pr...
Files read: 13; not read: ['tessdata/*.traineddata (binary model files; directory listed only, as the assignment specified)']
Entrypoints (11):
  - arith.py: `python arith.py` (no args; runs entire check at import time, prints, exit 1 if BROKEN). Invoked as subprocess by publish.py:840; publish fails on exit!=0.
  - sweep.py: `python sweep.py` (no args; runs at import time; exit 1 if any IMPOSSIBLE). Subprocess from publish.py:745; publish fails on crash or IMPOSSIBLE.
  - tworead.py: `python tworead.py` (compare + engine-ledger summary; exit 1 on disagreement) or `python tworead.py --prepare <image> <x0,y0,x1,y1> <A|B> [out]`. Subprocess from publish.py:858.
  - ocrcheck.py: `python ocrcheck.py` (report over record/sources.json, always exit 0); imported by publish.py:806 which calls ocrcheck.check(source) per source and fails publish if a legible source agrees <25%.
  - crop.py: `python crop.py` (list readings) or `python crop.py --check <reading_id>` (regenerate crop to %TEMP%/recheck.png). crop.record(...) is called programmatically (tools/certify.py:322 prints the invocation). Its...
  - look.py: `python look.py <image> [unit] [note]`; imported by view.py:34 (look.note with shown_px) and integrity.py:264 (`from look import opened_units`) for the COVERAGE gate.
  - glyph.py: `python glyph.py` lists refs; add_reference()/compare()/verdict() have NO callers anywhere in the repo (grep confirmed).
  - htr.py: `python htr.py [image]` (no arg = run control only); read()/control() have NO callers anywhere in the repo.
  - All eight: presence-checked by publish.py:739-740 (missing = publish failure), hashed into record/.tool_hashes.json via publish.py:105, listed for cold-start download in bootstrap.py:43; crop/arith/sweep/tworead also ...
  - ocrcheck_result.txt: no entrypoint; no code reads or writes it (stale 4 Sep redirect of ocrcheck.py stdout).
  - tessdata/: no entrypoint; no code, script or env var references it.
Internal deps (13):
  - (none of the eight files imports another; they share code only by copy-paste)
  - publish.py -> subprocess sweep.py (line 745), arith.py (840), tworead.py (858)
  - publish.py -> import ocrcheck (806) -> ocrcheck.check(source)
  - publish.py -> reads record/readings.json written by crop.py (765-797 sha gate; 243, 261 form/exhaustion gates)
  - integrity.py -> import look (264) -> look.opened_units() for COVERAGE gate
  - view.py -> import look (34) -> look.note(path, unit, note, shown_px)
  - rules/checks/check_reading_form.py -> reads record/readings.json (crop.py envelope, lines 10, 45)
  - tools/certify.py:322 -> prints a `crop.record(...)` command for the operator
  - tworead.py -> reads scratch/vision_test/engine/runs.json written by tools/reading_engine.py (tworead.py:141-150)
  - crop.py:82-92,117-118 -> hand-copy of tools/reading_engine.py:_locked (112-132), not an import
  - look.py:69 <-> view.py:45 duplicate the same >2200px spread heuristic; view.py passes its own per_page as shown_px
  - bootstrap.py:43 -> download list naming all eight; tools/close_print.py:79-80 -> hash list naming crop/arith/sweep/tworead
  - arith.py -> record/events.json; sweep.py -> record/events.json, persons.json, sources.json, conflicts.json, negatives.json; ocrcheck.py -> record/sources.json; glyph.py -> record/glyph_refs.json, record/glyphs/; look....
External deps (7):
  - Pillow 9.5.0 (crop, glyph, htr, look, ocrcheck, tworead) - present in PATH python 3.10.6, ABSENT in .claude/venv
  - numpy 1.26.2 (glyph, htr)
  - torch 2.1.2+cu121 + transformers 4.44.2 (htr) + HuggingFace model microsoft/trocr-base-handwritten downloaded to ~/.cache/huggingface on first use
  - tesseract binary via env TESSERACT_EXE (set: C:\Program Files\Tesseract-OCR\tesseract.exe, exists, ships eng+osd only); not on PATH; no <workspace>/tesseract/ bundle
  - fonts: /usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf or C:/Windows/Fonts/arial.ttf (htr.control)
  - env PYTHONUTF8=1 from .claude/settings.json (ocrcheck's subprocess text decoding silently depends on it)
  - arith.py and sweep.py: stdlib only
Reads (10): record/events.json (arith, sweep); record/persons.json, record/sources.json, record/conflicts.json, record/negatives.json (sweep); record/sources.json (ocrcheck __main__; publish passes sources in); record/readings.json (crop); record/glyph_refs.json + record/glyphs/<ref_id>.png (glyph) - the png dir is MISSING on this workspace, 0 of 5 refs resolvable; record/read_log.jsonl (look.opened_units / under_native_units); record/tworead.json (tworead) - has never existed on this workspace; scratch/vision_test/engine/runs.json (tworead summary; 483 runs, keys controls_ok/target_id/reader all present); images: crop.py & ocrcheck.py search ROOT/deploy/main, ROOT/snap/main, ../deploy/main[, ROOT]; ...
Writes (9): record/readings.json via tmp .readings.*.tmp + os.replace, guarded by record/readings.json.lock (crop.record); %TEMP%/recheck.png or caller path (crop.regenerate); record/glyph_refs.json (bare json.dump, non-atomic) and record/glyphs/<ref_id>.png (glyph.add_reference); record/read_log.jsonl append (look.note); record/tworead.json (bare json.dump, non-atomic) (tworead.save_reading); /tmp/tworead_<variant>.png (POSIX path; resolves to C:\tmp on Windows) or caller path (tworead.prepare); %TEMP%/_ocrcheck.png fixed name, overwritten per source (ocrcheck.ocr); ~/.cache/huggingface model files on first htr run; arith.py, sweep.py: nothing
Executed: Lint (.claude/venv python 3.10.6): ruff --select F,B,E9 -> 7 findings: crop.py:91 B904; glyph.py:67 F401 sys; glyph.py:95 F401 numpy; htr.py:39 F401 os; htr.py:101 F401 PIL.Image; htr.py:141 F821 `said`; ocrcheck.py:171 B007 `agree`. pyflakes agrees (5 findings). ruff --select ALL: 448 style findings (untriaged; docstring/annotation rules). Read-only runs (venv python; these paths do not import PIL): arith.py exit 0 - 0 BROKEN, 22 VERIFIED (includes 'E0144 ... 1833-1949 = 116 years, plausible' and E0170 printed twice), 96 UNCHECKABLE; sweep.py exit 0 - 181 flags (0 IMPOSSIBLE, 1 OVERREACH, 116 WEAK, 14 DEBT; WEAK lines include 'quote never names elder', '(family)', 'Martha)', 'father', 'f...
Raw findings: 19 bugs, 25 slop (pending verification)
Notes: WHAT A REPAIR PLANNER MUST KNOW. (1) The prior claim that htr.py:141 is a crash path is refuted by measurement: `said if False else s` never evaluates `said`; bytecode loads only `s`. Fix `{s!r}` for lint hygiene only. (2) crop.py:91 B904 is real but cosmetic (SystemExit suppresses traceback chaining); `from None` fixes it. (3) The eight files import nothing from each other; all sharing is copy-paste. Introducing a shared helper module is the single highest-leverage repair (kills the BASES drift, two stale resolvers, five crop copies, five year regexes, three write patterns, one lock copy) - but any new module MUST be added to publish.py:739 presence list and bootstrap.py:43 download list or a cold-start workspace breaks (publish.py:736 records exactly that failure). Every edit here will also surface on record/.tool_hashes.json (publish.py:105); that is expected. (4) Runtime interpreter is the PATH Python 3.10.6 (PIL 9.5.0, numpy, torch, transformers all present); .claude/venv lacks PIL and is only fit for lint. (5) Deliberate, NOT slop: the long WHY docstrings in every file (they record failure history, not what the code does); glyph.py kept on disk as a documented rejected method (its own docstring and events.json:3780 say so); htr.py's control-first structure (rule 26); crop.regenerate()'s sha WARNING coexisting with publish.py's hard sha gate (human tool vs gate); check_reading_form.py validating the crop.py envelope separately. (6) Fixing arith.py:118 and the ages_in ...

### rules
Purpose: rules_gate.py is RESUME rule 12 made executable: it loads record/rules.json (70 entries), refuses any entry without a proof.status in {ENFORCED, ENFORCED-EXISTING, TYPE-H, UNENFORCED} with non-empty proof.test, any missing required field or duplicate id, and then re-proves the 11 checks under rules/checks/ by running each as a subprocess twice from a hard-coded FIXTURE_PROOFS table (lines 45-112): the planted-violation fixture must exit 1 and its stdout+stderr must contain every listed offender string; the clean fixture must exit 0; any "Traceback" or subprocess exception counts as CRASH (r...
Files read: 54; not read: []
Entrypoints (10):
  - rules_gate.py: CLI `python rules_gate.py [path/to/rules.json]` (default record/rules.json); exit 0/1
  - rules_gate.py: subprocess from publish.py:220 in stage [3b] (`_rg = subprocess.run([sys.executable, os.path.join(BUILD, "rules_gate.py")]...)`; rc!=0 -> fail())
  - rules_gate.py: subprocess from tools/daily_check.py:67 (`rc, out = sh([PY, os.path.join(ROOT, "rules_gate.py")])`)
  - rules_gate.py + all 11 checks: on the publish.py:102-109 tool-change ledger (_tools) -> any edit prints CHANGED and must be reported (rule 8); tools/close_print.py:80 git-adds rules_gate.py and rules/ explicitly
  - check_identity.py, check_review.py, check_route_log.py, check_reader_policy.py, check_cutoff_lock.py, check_negatives.py: imported by integrity.py:666 (sys.path insert rules/checks) and run via evaluate() on the live ...
  - check_attribution.py: imported by publish.py:229 (evaluate(persons, sources)); subprocess + import from verify_all.py:40/:58 on out/persons_joined.json + record/sources.json
  - check_exhaustion.py: imported by publish.py:242 (evaluate(record/readings.json) with default cutoff)
  - check_identity.py: imported by tools/identity.py:28 and tools/review_pack.py:23; check_review.py: imported by tools/review_pack.py:23; check_negatives.py: imported by tools/negative.py:23, tools/build_ledger.py:112, t...
  - check_route.py, check_claims.py, check_reading_form.py: NO live consumer - executed only by rules_gate.py on fixtures
  - Each check: CLI with positional file args per its docstring; check_cutoff_lock (argv!=5) and check_negatives (argv not in 4,5) print __doc__ and exit 2; the other nine use main(*sys.argv[1:N]) / sys.argv[1] and raise ...
Internal deps (16):
  - rules_gate.py -> record/rules.json (json.load)
  - rules_gate.py -> rules/checks/check_route.py, check_claims.py, check_reading_form.py, check_identity.py, check_review.py, check_route_log.py, check_reader_policy.py, check_cutoff_lock.py, check_negatives.py, check_exh...
  - rules_gate.py -> rules/fixtures/jobs_fixture.json, jobs_clean.json, claims_fixture.jsonl, claims_clean.jsonl, evidence/, readings_fixture.json, readings_clean.json (args)
  - rules_gate.py -> rules/fixtures/gates/{events,identities,sources,reviews,readings,negatives,exhaustion,attribution_sources}_{fixture,clean}.json, attribution_persons_fixture.json, conflicts_fixture.json, runs_fixture....
  - check_review.py -> check_identity.py (import; uses _after and evaluate for the thin set)
  - check_review.py -> rules/fixtures/gates/transcripts/RV901-903.txt (os.path.exists(root + transcript)); live: scratch/reviews/*.txt
  - check_claims.py -> rules/fixtures/evidence/*.txt (os.path.isfile)
  - check_reader_policy.py, check_negatives.py -> scratch/vision_test/engine/runs.json (live, via integrity.py) / gates/runs_fixture.json (gate)
  - check_identity.py, check_review.py, check_route_log.py, check_reader_policy.py, check_cutoff_lock.py, check_negatives.py -> record/policy.json (live via integrity.py) / gates/policy*.json (gate)
  - check_exhaustion.py -> (no policy dep) own CUTOFF_MEDIA=341 constant
  - publish.py -> rules_gate.py (subprocess), check_attribution.py, check_exhaustion.py (import)
  - integrity.py -> check_identity, check_review, check_route_log, check_reader_policy, check_cutoff_lock, check_negatives (import); reads record/routes_log.jsonl twice (once via _ck._routes, once via _cl.load_routes)
  - verify_all.py -> check_attribution.py (subprocess + import)
  - tools/identity.py -> check_identity; tools/review_pack.py -> check_identity, check_review; tools/negative.py, tools/build_ledger.py, tools/growth_queue.py -> check_negatives
  - tools/daily_check.py -> rules_gate.py (subprocess)
  - record/rules.json entries -> reference each check by path in proof.test (documentation edges only)
External deps (3):
  - Python stdlib only: json, os, re, sys, subprocess, html, unicodedata (no third-party imports anywhere in rules_gate.py or rules/checks/)
  - sys.executable (same interpreter) for the 22 subprocess runs; 60 s timeout each
  - No network, no binaries, no services
Reads (3): record/rules.json (rules_gate); rules/fixtures/** (34 files, all referenced; evidence/*.txt via claims fixtures, transcripts/*.txt via reviews fixtures); live via callers: record/policy.json, record/events.json, record/identities.json, record/reviews.json, record/readings.json, record/conflicts.json, record/sources.json, record/negatives.json, record/routes_log.jsonl, scratch/vision_test/engine/runs.json, scratch/reviews/*.txt, out/persons_joined.json
Writes (1): none - rules_gate.py and every check only print (verified: `git status --short rules/ rules_gate.py` clean after running the gate; only rules/checks/__pycache__ is created and it is gitignored)
Executed: Ran `python rules_gate.py` (read-only): exit 0; "RULES GATE - 70 rules loaded"; all 11 fixture proofs printed "ok" (route J-002; claims C-002; reading_form RD-007,RD-102; identity E0303,E0304; review RV903,E0302,E0304; route_log media/403,media/404; reader_policy E0302-father,E0304-burial,E0305-occ,BANNED,AFTER the ban; cutoff_lock ID901,RV903,RT9001; negatives N901,N902,claude-sonnet,50%,reopen_when,closes_slot 331,E0306; exhaustion E9001-name,E9002-word; attribution P9002); COUNTS: 70 stamped, 0 unstamped; "RULES GATE PASSED". ruff 0.16.7 (--select E,F,B,W,C4,SIM, line-length 200) on rules_gate.py + rules/checks: 52 findings = 24 SIM115 (json.load(open()) without context manager, consis...
Raw findings: 8 bugs, 15 slop (pending verification)
Notes: DISCOVERY MODEL: rules_gate.py does not scan rules/checks/; every proven check is a hand-written tuple in FIXTURE_PROOFS (lines 45-112). Today all 11 check_*.py files have exactly one tuple and all 34 fixture files are used (evidence/*.txt via claims_*.jsonl, transcripts/*.txt via reviews_*.json). A future check_*.py dropped into the folder without a tuple is silently unproven - a planner might add a scan that fails on any check_*.py absent from FIXTURE_PROOFS. Fixture pairing: gates/policy_fixture.json is shared by N/O/P/Q/R; conflicts_fixture.json and runs_fixture.json and routes_fixture.jsonl are shared by bad+clean runs (by design - the violations live in the other files).  LIVE WIRING (what the constitution actually enforces): integrity.py:666-702 runs L, N, O, P, Q, R on the record every run (all six wrapped in one try/except -> err(\"N\", CRASHED) per rule 20 - deliberate); publish.py:229/242 runs S and T; rules_gate.py itself runs at publish.py:220. check_route.py, check_claims.py and check_reading_form.py have NO live consumer - see the high bug. check_route_log deliberately skips sources without on_server (an image_pending document needs no route) - confirm that is intended.  JUDGED DELIBERATE, NOT SLOP: the double run (violation + clean) per check; the belt-and-braces crash detection (rc == -1 AND \"Traceback\" in output); check_review re-running check_identity.evaluate to get the thin set (a dependency, not duplication); integrity's outer try/except; `except Fi...

### tools-reading
Purpose: The controlled-reading pipeline: reading_engine.py is RESUME rule 26 as code (blind folder with randomized control crops before the target, one vote per reader per target, VOID on control failure, append-only runs.json/reliability.json ledgers, external readers via pending.json -> answer). make_control.py manufactures same-hand CONTROL CANDIDATE cards from PAGE XML + frame images into scratch/mcp_crops with a CLAHE witness. reader_isolation.py spawns a blind `claude -p` reader from a temp dir with a Z.ai routing refusal. preprocess.py is the witness-variant library (clahe/bilateral/sauvola/...
Files read: 9; not read: []
Entrypoints (8):
  - tools/reading_engine.py: CLI `ask --id --base|--image --region --scale --pad --question --script --reader --new-evidence --control 'name=;base=|image=;region=;expect=;scale=;pad='` | `log` | `answer --run [--transcrip...
  - tools/make_control.py: CLI `--stem <tk_results stem> [--frame] [--top] [--min-freq] [--scale] [--words] [--force]` | `--backfill-clahe` | `--selftest`. Run by hand during certification prep (NEXT_SESSION 22.x); its ct...
  - tools/reading_server.py: FastMCP stdio server, `tools/venv/Scripts/python.exe tools/reading_server.py`; registered in ~/.zcode/cli/config.json (1 mention, count only) so ZCode/GLM sessions can call its tools; spawned ...
  - tools/reader_isolation.py: CLI `"question" --image X [--image Y ...] [--prompt-file <run>/prompt.txt] [--model] [--out]`. Named in CLAUDE.md as THE reader path, but NEXT_SESSION 22.13(7) and the later item (6) at line...
  - tools/preprocess.py: library only; imported by make_control.clahe_variant (lazy, line 228) and reading_server.preprocess_image (line 147).
  - tools/alignment_check.py: CLI, no args, no argparse; executed by tools/close_print.py:138 (close-out step 4) and tools/daily_check.py:109.
  - tools/fan_out.py: CLI `jobs.json --workers N --tier bulk|scan`; job files emitted by tools/audit_targets.py:83. Dormant: last fanout_*.jsonl and fanout run folders are 3 Sep 2026 (Sonnet removed 5 Sep).
  - tools/reading_engine.py.bak_prepad: not invoked by anything (grep across repo finds only RECOVERY_STATE_TRACKER.md:33 listing it).
Internal deps (19):
  - tools/fan_out.py -> imports tools/reading_engine.py (ENG, build_blind_folder, make_prompt, run_claude, parse_final, _agrees)
  - tools/reading_engine.py -> imports tools/atomic_json.py (write_atomic) for runs.json/reliability.json/key.json/pending.json
  - tools/reading_engine.py -> reads record/policy.json (readers.banned_readers, readers.offsite_upload_ok)
  - tools/reading_engine.py -> writes scratch/vision_test/engine/runs.json which rules/checks/check_reader_policy.py (check Q) reads
  - tools/reading_engine.py -> reads control cards produced by tools/make_control.py (scratch/mcp_crops/ctrl_*.jpg) when certify.py passes image= controls
  - tools/make_control.py -> imports tools/preprocess.py (clahe) inside clahe_variant
  - tools/make_control.py -> reads scratch/tk_results/<stem>.page.xml (written by reading_server.transkribus_read / tk_broker) and scratch/matricula/<stem>.jpg
  - tools/make_control.py <-> tools/reading_server.py: both append scratch/mcp_crops/manifest.jsonl (different schemas, see slop)
  - tools/reading_server.py -> imports tools/preprocess.py (apply)
  - tools/reading_server.py -> imports scratch/tk_pipeline.py (token, COLID, read_image, MODEL, KURRENT_SPEC, EARLY_KURRENT) via sys.path insert of scratch/ at line 35 (file is git-tracked)
  - tools/reading_server.py -> imports tools/browser_worker.py (status/start/navigate/read_text/screenshot/evaluate) and tools/login_recipes.py (ensure_logged_in)
  - tools/reader_isolation.py -> consumes reading_engine's <run>/prompt.txt (--prompt-file) and c1/c2/t1.jpg; its --out reply becomes <run>/transcript.txt for `reading_engine.py answer`
  - tools/reader_isolation.py -> gated by ~/.claude/hooks/launch-guard.py; staged replacement tools/launch_guard.patched.py + tools/launch_guard_selftest.py
  - tools/reader_isolation.py routing_is_zai duplicates .claude/hooks/pre-tool-guard.py:660 routing_is_zai, tools/preflight_routing.py:27 current_routing, tools/status_dashboard.py:34 routing_line
  - tools/certify.py -> executes tools/reading_engine.py ask/answer (subprocess) and reads scratch/vision_test/engine/<run>/pending.json,transcript.txt
  - tools/audit_targets.py -> writes scratch/vision_test/engine/audit_jobs.json for tools/fan_out.py
  - tools/close_print.py:138, tools/daily_check.py:109 -> execute tools/alignment_check.py
  - tools/server_selftest.py -> spawns tools/reading_server.py with tools/venv python
  - publish.py:106 -> hashes tools/reading_engine.py onto the tool ledger (_tools list)
External deps (11):
  - Pillow (system python 9.5.0; tools/venv also) - crops, LANCZOS upscale
  - numpy + opencv-python (system cv2 4.11.0; tools/venv cv2 5.0.0) - preprocess.py
  - fastmcp 4.0.2 - ONLY in tools/venv (absent from .claude/venv and system python); reading_server.py cannot run elsewhere
  - `claude` CLI binary - reading_engine.run_claude (`-p --model --allowedTools Read --effort`), reader_isolation (`-p --allowedTools Read --append-system-prompt`); --bare exists but is deliberately not used
  - https://files.transkribus.eu/iiif/2/<base>/x,y,w,h/full/0/default.jpg (IIIF crops: reading_engine.iiif_crop, reading_server.crop_region/eye_test_inline)
  - https://transkribus.eu/TrpServer/rest/search/fulltext (reading_server.kws_search, Bearer token from tk_pipeline)
  - Transkribus HTR upload (reading_server.transkribus_read -> scratch/tk_pipeline.read_image; ~1 credit/page)
  - https://dmhtree.netlify.app and https://dmhtree-share.netlify.app (alignment_check live canaries)
  - git (alignment_check `git status --porcelain`)
  - ZCode desktop app (~/.zcode/cli/config.json registers reading_server; zcode-glm courier reader)
  - Chrome research profile via browser_worker (reading_server browser_* tools; not exercised)
Reads (12): scratch/vision_test/engine/runs.json, reliability.json (reading_engine ask/answer/log; reload under runs.json.lock); scratch/vision_test/engine/<run>/pending.json, <run>_key.json, <run>/transcript.txt (answer); record/policy.json -> readers block (reading_engine._policy_readers); scratch/tk_results/<stem>.page.xml or <stem>.jpg.page.xml (make_control.parse_lines); all *.page.xml with a prefix (reading_server.page_witnesses); scratch/matricula/<stem>.jpg or --frame (make_control); scratch/mcp_crops/manifest.jsonl (make_control carded-words + --backfill-clahe; reading_server.health_check line count); any --image path / IIIF base (reading_engine.fetch_crop); job controls' image/base (fan_out...
Writes (9): scratch/vision_test/engine/runs.json, reliability.json (atomic via write_atomic, under runs.json.lock O_EXCL lockfile); scratch/vision_test/engine/r####_<ts>/{c1..cN.jpg, t1.jpg, prompt.txt, pending.json (external), transcript.txt, courier_paste.txt (zcode-glm)} and scratch/vision_test/engine/r####_<ts>_key.json (moved out of the folder by os.rename); scratch/vision_test/engine/<jobid>__fanout-<tier>__<ts>/ (fan_out; descriptive name) and fanout_<tier>_<ts>.jsonl; scratch/mcp_crops/ctrl_<ts>_<nn>.jpg, ctrl_<ts>_<nn>_clahe.jpg + manifest.jsonl appends (make_control); scratch/mcp_crops/crop_<stamp>.jpg, eye_test_line.jpg + manifest.jsonl appends (reading_server); <src>__<label>.jpg beside t...
Executed: Ran (all read-only): `python tools/reading_engine.py --help` (prints docstring + subcommands, rc 0); `python tools/reading_engine.py --selftest` -> 22/22 PASS, "ENGINE SELFTEST PASS", rc 0; `python tools/make_control.py --help` rc 0; `python tools/make_control.py --selftest` -> 8/8 PASS in a tempdir, rc 0; `python tools/reader_isolation.py --help` rc 0; `python tools/fan_out.py --help` rc 0; `import preprocess` OK (METHODS bilateral/clahe/otsu/sauvola). alignment_check.py has no --help and was NOT run (network + git); reading_server.py was NOT launched (stdio server would block) but `tools/venv` imports fastmcp 4.0.2 / cv2 5.0.0 / PIL fine, and fastmcp is ABSENT from .claude/venv and syst...
Raw findings: 16 bugs, 18 slop (pending verification)
Notes: DELIBERATE, NOT SLOP (judged): (1) `answer` re-applying the identical control check, one-vote rule and ledger append that `ask` applies for in-process readers - constitutional double gate. (2) `_save` via write_atomic PLUS the `_locked` reload-under-lock - both were bought by measured losses (3 Sep lost 10 entries; 11 Sep 709-writer test). (3) The `READERS['claude-sonnet']` entry kept with banned=True so 156 historical sonnet runs still parse, and `_banned()` merging policy.json with the table. (4) make_control writing a CLAHE witness as a separate file and its `except Exception` that prints WARN (explicitly 'LOUD, not silent'). (5) fan_out NOT writing runs.json (leads, not votes, per its docstring). (6) reading_server's browser_* one-liners are MCP tool registrations, not a forwarding layer. (7) tools/launch_guard.patched.py is a staged install for Derek (NEXT_SESSION 22.13(7)), not a stale .patched artefact - outside my files, mentioned for the .bak classification contrast.  STATE THE PLANNER MUST KNOW: (a) The constitutionally named reader path (reader_isolation.py) is DEAD until the launch-guard patch is installed by hand; readers currently run as in-harness Explore subagents (NEXT_SESSION line 764-770). Certification therefore uses the pending/answer external path (cowork-opus, cowork-fable), which never calls run_claude - so bug 3 (run_claude in-repo cwd) bites only `ask --reader claude-opus` and fan_out today. (b) check Q (rules/checks/check_reader_policy.py:39-47) ...

### tools-transkribus-vault
Purpose: Three loosely related concerns: (1) tk_broker.py is the constitution's only sanctioned path for spending Transkribus HTR credits — async submit (S3 presign -> multipart POST -> uploads/s3 registration with recognitionStartParameters), a JSONL journal, a rolling-24h credit cap, and a reconcile sweep that recovers server-side orphans at zero cost; it borrows auth/upload machinery from scratch/tk_pipeline.py and password-grant token minting from scratch/prep_de/mint_token.py. (2) certify.py is the certification conveyor: eye-confirm gate -> two blind reader asks via tools/reading_engine.py -> ...
Files read: 16; not read: []
Entrypoints (11):
  - tools/tk_broker.py: CLI `python tools/tk_broker.py submit <image> [--model N] [--title T] | status | collect | reconcile` (default: status; unknown cmd prints docstring, exit 2). Mandated by CLAUDE.md never-rule 8 and...
  - tools/certify.py: CLI `status | eye <n> <card>.. | ask <n> [q#] [--new-evidence R] | collect <n> | register <n> | step <n> | selftest`; spawns `tools/reading_engine.py ask/answer` as subprocesses. Referenced by NEXT_S...
  - tools/mcp_doctor.py: CLI `python tools/mcp_doctor.py [workspace_dir ...]`, standalone, exit 0 always; referenced only by RECOVERY_STATE_TRACKER.md.
  - tools/vault.py: CLI `set|get|del <name> | dump-names`; imported by tools/login_recipes.py and scratch/ftdna_browser_login.py; invoked by SETUP_VAULT.cmd and LOGIN_ONCE.md instructions.
  - tools/login_recipes.py: library only — `ensure_logged_in(service)` imported by tools/reading_server.py MCP tool `ensure_logged_in` (line 275).
  - tools/browser_worker.py: library only — imported by tools/reading_server.py MCP tools browser_status/start/navigate/read/screenshot/evaluate (lines 223-265) and by ~37 scratch scripts (anc_*.py, fs_*.py, ftdna_*.py, c...
  - tools/vault_services.json: data file read/written only by vault.py (currently ["ftdna", "gedmatch"]).
  - SETUP_VAULT.cmd: double-click; loops tools\venv\Scripts\python.exe tools\vault.py set over familysearch ancestry fold3 newspapers.
  - tools/START_RESEARCH_BROWSER_CLEAN.cmd: double-click; launches Chrome on tools/browser-profile WITHOUT the debug port (manual sign-in).
  - tools/LOGIN_ONCE.md: human instructions; no code.
  - scratch/tk_jobs.jsonl: written by tk_broker; read by tools/status_dashboard.py:118, tools/post_session_audit.py:77, and auto-banked by .claude/hooks/checkpoint.py:49 (DURABLE list).
Internal deps (20):
  - tools/tk_broker.py -> imports scratch/tk_pipeline.py (API, COLID, MODEL, UA, _req, auth_headers) via sys.path.insert(ROOT/scratch)
  - tools/tk_broker.py -> imports scratch/prep_de/mint_token.py (mint) lazily in _remint()
  - tools/tk_broker.py -> reads/rewrites scratch/tk_jobs.jsonl; writes scratch/tk_results/<stem>.txt and <stem>.page.xml
  - scratch/tk_pipeline.py -> reads ~/.zcode/tk_tokens.json, ~/.zcode/tk_session.json, ~/.zcode/cli/config.json (mcp.servers.reading-server.env TRANSKRIBUS_USER/PASSWORD); writes tk_tokens.json (atomic), tk_session.json, ...
  - scratch/prep_de/mint_token.py -> reads ~/.zcode/cli/config.json; writes ~/.zcode/tk_tokens.json (NON-atomic)
  - tools/status_dashboard.py, tools/post_session_audit.py, .claude/hooks/checkpoint.py -> read scratch/tk_jobs.jsonl
  - tools/build_work_ledger.py -> reads scratch/tk_results/ (broker + sync-path output)
  - no_guess_audit.py (wired into publish.py) -> reads scratch/skip_log.jsonl, scratch/read_log.jsonl (written by tk_pipeline only, never by tk_broker)
  - tools/certify.py -> subprocess tools/reading_engine.py ask --reader cowork-opus|cowork-fable / answer --run
  - tools/certify.py -> reads scratch/prep_de/certify_steps.json, scratch/vision_test/engine/runs.json, engine/<run>/pending.json, engine/<run>/transcript.txt, scratch/mcp_crops/<card>.jpg, the step frame image; writes sc...
  - tools/certify.py -> prints (does not run) commands for crop.py (record()), tools/identity.py, tools/review_pack.py, tools/queue_ledger.py, tools/close_print.py, tools/build_work_ledger.py
  - tools/login_recipes.py -> imports tools/browser_worker.py, tools/vault.py
  - tools/vault.py -> reads/writes tools/vault_services.json
  - tools/reading_server.py -> imports tools/browser_worker.py, tools/login_recipes.py, scratch/tk_pipeline.py (read_image = sync credit path; token = refresh path)
  - scratch/ftdna_browser_login.py -> imports tools/browser_worker.py, tools/vault.py (fetch)
  - scratch/anc_*.py, fs_*.py, ftdna_*.py (~36 files) -> import tools/browser_worker.py
  - tools/browser_worker.py -> launches Chrome with --user-data-dir=tools/browser-profile; writes scratch/browser_shots/*.png
  - tools/START_RESEARCH_BROWSER_CLEAN.cmd -> same tools/browser-profile directory as browser_worker.PROFILE
  - SETUP_VAULT.cmd -> tools/venv/Scripts/python.exe tools/vault.py
  - tools/mcp_doctor.py -> reads ~/.zcode/cli/log/zcode-*.jsonl, ~/.zcode/cli/config.json (structure only), <ws>/.zcode/config.json; message references tools/server_selftest.py
External deps (11):
  - Transkribus TrpServer REST https://transkribus.eu/TrpServer/rest — GET collections/{COLID}/list, GET collections/{COLID}/{docId}/fulldoc, POST uploads/s3?collId= (with recognitionStartParameters = the credit spend), P...
  - Transkribus upload presign https://api-upload.transkribus.org/s3/params -> presigned S3 multipart POST to spec['url'] (ETag parsed from XML)
  - Transcript PAGE-XML download at the fulldoc-supplied transcript url (files.transkribus.eu); IIIF tiles https://files.transkribus.eu/iiif/2/... (reading_server/reading_engine)
  - Keycloak https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token — client transkribus-webui-app (refresh grant, tk_pipeline.token) and transkribus-api-client (password grant, mint_token.mint)
  - Transkribus Metagrapho https://transkribus.eu/processing/v1 (scratch/tk_read.py POST /processes — separate submit path)
  - COLID 2495613; models 579509 (Text Titan II default), 27457 (German_Kurrent_17th-18th), 37789 (Early Kurrent M1); upload key prefix '578865-'
  - Python: Pillow (PIL.Image), keyring (Windows Credential Manager backend), websocket-client (`import websocket`), stdlib urllib/json/xml.etree; fastmcp in reading_server
  - Chrome C:\Program Files\Google\Chrome\Application\chrome.exe with --remote-debugging-port=9333 (CDP HTTP /json, /json/version + websocket Page.navigate / Runtime.evaluate / Page.captureScreenshot)
  - Sites: ident.familysearch.org, ancestry.com/signin, fold3.com/login (recipes); familytreedna.com, gedmatch (scratch)
  - ZCode CLI/desktop files under ~/.zcode (logs, cli/config.json, tk_tokens.json, tk_session.json)
  - Windows Credential Manager entries 'hunter-knotts:<name>' and 'hunter-knotts:<name>:username'
Reads (16): scratch/tk_jobs.jsonl; scratch/tk_results/<stem>.txt (existence, reconcile skip test); image passed to submit (PIL dimensions + raw bytes); scratch/prep_de/certify_steps.json; scratch/prep_de/certify_progress.json; scratch/vision_test/engine/runs.json; scratch/vision_test/engine/<run_id>/pending.json, transcript.txt; scratch/mcp_crops/<card>.jpg (existence); step frame image (certify register, PIL size); tools/vault_services.json; ~/.zcode/cli/log/zcode-*.jsonl (mcp_doctor); ~/.zcode/cli/config.json (mcp_doctor: key structure; tk_pipeline/mint_token: TRANSKRIBUS_USER/PASSWORD — contents not inspected in this audit); C:/Users/derek/hunter-knotts/.zcode/config.json, C:/Users/derek/Downloads...
Writes (10): scratch/tk_jobs.jsonl (tmp + os.replace, whole-file rewrite); scratch/tk_results/<safe_stem(title)>.txt and .page.xml (overwrites silently); scratch/prep_de/certify_progress.json (tmp + os.replace); tools/vault_services.json (non-atomic json.dump); scratch/browser_shots/<name or shot_<epoch>>.png; tools/browser-profile/ (Chrome user-data-dir, created by start()); Windows Credential Manager entries (vault set/del); via mint_token.mint(): ~/.zcode/tk_tokens.json (NON-atomic open('w')); via tk_pipeline: ~/.zcode/tk_tokens.json (atomic), ~/.zcode/tk_session.json, scratch/read_log.jsonl, scratch/skip_log.jsonl — the broker itself never appends to read_log/skip_log; stdout only: mcp_doctor.py, ...
Executed: Ran (read-only): `python tools/certify.py selftest` -> 7/7 PASS, exit 0 (but 3 of the 7 are hollow, see slop). `python tools/tk_broker.py help` -> prints docstring, exit 2; `python tools/tk_broker.py status` -> "24 job(s): 24 collected, 0 open; 24 credits in last 24h (cap 60)", exit 0 (importing scratch/tk_pipeline has no side effects; no network touched). `python tools/vault.py` -> docstring, exit 2; `python tools/vault.py dump-names` -> "ftdna, gedmatch". `python tools/mcp_doctor.py` -> exit 0; observed "last MCP STARTUP @ ?" and ZERO per-server lines although the startup record reports serverCount 5 (confirms bug on timestamp/context keys); user config audit: "ancestry: disabled". Did ...
Raw findings: 18 bugs, 16 slop (pending verification)
Notes: TRANSKRIBUS CALL MAP (tk_broker): auth = tk_pipeline.auth_headers(): Bearer from ~/.zcode/tk_tokens.json if exp > now+120s, else Cookie JSESSIONID from ~/.zcode/tk_session.json (sid() never validates; re-login only when the file is unreadable) via POST TrpServer/rest/auth/login with creds from ~/.zcode/cli/config.json mcp.servers.reading-server.env. _remint() = mint_token.mint(): password grant to Keycloak client transkribus-api-client, ~300 s life, written non-atomically. Submit lifecycle: PIL height check -> GET api-upload.transkribus.org/s3/params?filename=578865-<ms>/<name> -> multipart POST to presigned S3 url (ETag parsed) -> POST TrpServer/rest/uploads/s3?collId=2495613 with recognitionStartParameters{modelId} (THIS is the credit spend; server starts HTR immediately) -> journal row. Collect: GET collections/2495613/<docId>/fulldoc -> pageList.pages[0].tsList.transcripts[0].{state,url} -> GET url (PAGE-XML) -> if no <TextLine> mark collected as 'terminal-empty' (no file written, so reconcile re-fetches it every run at 0 credits) else write tk_results/<stem>.txt + .page.xml. Reconcile: collect, then _remint, GET collections/2495613/list, for titles matching ^\d{5}_\d{2}_\d{4} without a local .txt -> collect with 401-remint retry, proactive remint every 40 docs. Credit cap: TK_CREDIT_CAP env (default 60) vs count of journal rows with submitted_ts in the last 86400 s. INK-PROFILE CHECK: NOT in tk_broker or anywhere in tools/*.py as a gate — it exists only as a manual in...

### tools-ledgers
Purpose: The ledger layer of the constitution: (a) work_ledger (build_work_ledger.py + ledger_status.py) tracks expensive artifacts on disk (Transkribus transcripts, crops, captured media, German prep) and whether the record references them; (b) queue_ledger.py is the definition-of-done spine the Stop gate reads (slots close only via a validated event/negative/identity id, hash-chained); (c) growth_queue.py computes the open parent slots from the record and feeds queue_ledger seed, session_start and routes.py; (d) build_ledger.py derives record/verification_ledger.json (single-witness counts, grandf...
Files read: 19; not read: []
Entrypoints (12):
  - tools/build_work_ledger.py: CLI `python tools/build_work_ledger.py [build]` (writes record/work_ledger.json), `set WL-xxxx --status|--by|--deploy`, `get WL-xxxx`; manual only, no hook/scheduler calls it (grep found on...
  - tools/ledger_status.py: CLI `python tools/ledger_status.py`; documented in NEXT_SESSION.md:864; the same computation is duplicated inline in tools/status_dashboard.py ledger_line() (lines 47-63), which is what the das...
  - tools/queue_ledger.py: CLI `seed|show|verify|close --slot N --via ID [--session] [--since EPOCH]|block ...|--selftest`; consumers: .claude/hooks/progress_gate_v2.py movements_since() reads record/queue_ledger.json mov...
  - tools/growth_queue.py: CLI `python tools/growth_queue.py [--all|--json]`; imported by tools/session_start.py (lines 55-62, build() called twice) and tools/routes.py main(); subprocess `--json` from queue_ledger.py seed()
  - tools/routes.py: CLI `python tools/routes.py <ahn>... | --top N`; imported by tools/session_start.py line 61 (routes_for)
  - tools/route.py: CLI `python tools/route.py --slot --person --question --record --holder --why|--hypothesis --confirm-if --kill-if [--lane] [--vein] | --list [N]`; appends record/routes_log.jsonl; consumers rules/check...
  - tools/negative.py: CLI `show --id|--all`, `stamp --id|--all`, `template`, `open-routes`; referenced by growth_queue.py print text and NEXT_SESSION.md
  - tools/identity.py: CLI `--person --source... --by --fact TYPE CLAIM SRC... [--note] | --list [ahn]`; NEXT_SESSION.md:52
  - tools/audit_targets.py: CLI, no args; writes scratch/vision_test/engine/audit_jobs.json; no caller found anywhere except git-history archives; output file last written Sep 3
  - tools/set_gate_cutoffs.py: CLI `[--confirm]`; currently REFUSES (identities/reviews/routes non-empty) — effectively frozen
  - tools/build_ledger.py: CLI, no args; NEXT_SESSION.md:63 (run before publish); publish.py:257 fails if its output is missing but never regenerates it
  - tools/close_print.py: CLI `[--skip-deploy]`; NEXT_SESSION.md:193/495; runs publish.py, git add/commit/push, publish.py --deploy --verify-live, tools/alignment_check.py
Internal deps (16):
  - tools/build_work_ledger.py -> imports tools/atomic_json.write_atomic
  - tools/build_ledger.py -> imports tools/atomic_json.write_atomic; imports rules/checks/check_negatives (evaluate) inside try; reads scratch/vision_test/engine/runs.json
  - tools/queue_ledger.py -> imports tools/atomic_json.write_atomic; subprocess-executes tools/growth_queue.py --json (seed); reads-output-of nothing else
  - tools/growth_queue.py -> imports rules/checks/check_negatives (evaluate) inside try; reads scratch/vision_test/engine/runs.json
  - tools/routes.py -> imports tools/growth_queue (build) when --top
  - tools/negative.py -> imports rules/checks/check_negatives (strength, _neg_no, HEADER_RE); imports tools/atomic_json.write_atomic; reads scratch/vision_test/engine/runs.json
  - tools/identity.py -> imports rules/checks/check_identity (evaluate); imports tools/atomic_json.write_atomic
  - tools/close_print.py -> executes publish.py (dry and --deploy --verify-live), tools/alignment_check.py, git
  - tools/audit_targets.py -> writes scratch/vision_test/engine/audit_jobs.json consumed by tools/fan_out.py (per its printed hint)
  - tools/set_gate_cutoffs.py -> none (stdlib only); its output policy.cutoffs is read by build_ledger.py, negative.py, identity.py, rules/checks/check_cutoff_lock.py
  - tools/ledger_status.py -> reads-output-of tools/build_work_ledger.py (record/work_ledger.json)
  - tools/status_dashboard.py (outside set) -> reads-output-of build_work_ledger.py; duplicates ledger_status.py logic
  - .claude/hooks/progress_gate_v2.py (outside set) -> reads-output-of queue_ledger.py (movements[].ts_epoch only; never calls verify_chain)
  - tools/session_start.py (outside set) -> imports growth_queue and routes
  - publish.py (outside set) -> reads-output-of build_ledger.py (grandfathered_single_source); close_print.py drives publish.py
  - tools/post_session_audit.py (outside set) -> imports queue_ledger.verify_chain (only caller; not wired in .claude/settings hooks)
External deps (6):
  - Python stdlib only in all 12 files (json, os, re, sys, subprocess, hashlib, argparse, datetime, time, tempfile, shutil, pathlib)
  - git binary (close_print.py: add/commit/push/diff)
  - Netlify (indirectly: close_print.py -> publish.py --deploy -> netlify.py)
  - Windows-specific hardcoded paths C:\Users\derek\hunter-knotts in ledger_status.py:16 and close_print.py:27
  - scratch/vision_test/engine/runs.json (reading-engine ledger) read by build_ledger.py, growth_queue.py, negative.py
  - scratch/tk_results/*.txt (501 files / 398 stems), scratch/mcp_crops/manifest.jsonl (596 rows), snap/main/media (261 files), scratch/prep_de/HANDOFF.md read by build_work_ledger.py
Reads (12): build_work_ledger.py: every record/*.json and record/*.jsonl except work_ledger.json (as text, substring search); record/work_ledger.json (previous manual fields); scratch/tk_results/*.txt names+mtimes; scratch/mcp_crops/manifest.jsonl; snap/main/media/*; scratch/prep_de/*; build_ledger.py: record/events.json, readings.json, sources.json, persons.json, policy.json, identities.json, reviews.json, negatives.json, routes_log.jsonl, verification_ledger.json (previous overrides/grandfathered); scratch/vision_test/engine/runs.json; queue_ledger.py: record/queue_ledger.json; record/events.json | negatives.json | identities.json (id existence + mtime); stdout of growth_queue.py --json; growth_que...
Writes (10): build_work_ledger.py -> record/work_ledger.json (atomic, indent=1); build_ledger.py -> record/verification_ledger.json (atomic, indent=1); queue_ledger.py -> record/queue_ledger.json (atomic, indent=1); --selftest writes only under a tempdir (verified); route.py -> record/routes_log.jsonl (plain append, NOT atomic); negative.py stamp -> record/negatives.json (atomic; result header only); identity.py -> record/identities.json (atomic); set_gate_cutoffs.py --confirm -> record/policy.json (plain json.dump + separate newline append, NOT atomic; currently refuses); audit_targets.py -> scratch/vision_test/engine/audit_jobs.json (plain dump); close_print.py -> scratch/night/close_print.log, scra...
Executed: Ran read-only: `ledger_status.py` -> "397 prepped | 0 certified | 287 registered | 0 deployed / WARNING: 397 items prepped/certified but unapplied for >24 hours" (oldest 12.1 d). `queue_ledger.py show` -> 123 open | 0 closed | 0 movements | chain intact over 0 movements (seeded 2026-09-11T18:37:47). `queue_ledger.py verify` -> intact. `queue_ledger.py --selftest` (tempdir only, real ledgers untouched) -> 7/7 PASS; assertions are real (tamper test flips `via`, --since test manipulates mtime), not hollow. `set_gate_cutoffs.py` dry -> current E0301/341/N042, computed E0331/381/N046, REFUSED (gates in use) as designed. `growth_queue.py` and `--json` -> valid JSON, 123 empty slots, 30 undocume...
Raw findings: 19 bugs, 19 slop (pending verification)
Notes: WHERE THE 397 COMES FROM / WHAT 'APPLY' MEANS: the number is computed twice from record/work_ledger.json — tools/ledger_status.py:29-33 and tools/status_dashboard.py ledger_line() lines 56-62 (the dashboard's string 'prepped/certified unapplied >24h'). 'Applied' = status 'registered', which build_work_ledger.py DERIVES by testing whether the artifact's stem/filename occurs as a substring in any record/*.json(l) (work_ledger.json excluded to avoid self-reference); 'certified' and 'deployed' are manual `set` values. The 397 = 351 transkribus_read + 45 crop + 1 german_prep, all 12 days old; 0 certified, 0 deployed, 287 registered (all 261 document_capture + 26 TK). Measured: the test cannot succeed for the artifact types it flags (naming mismatch — see high bug), the on-disk ledger is a 12 Sep snapshot nobody regenerates (live count is 440/727), and status_dashboard/ledger_status never print the ledger's age. A repair planner should treat the warning as a metric bug first, not a work backlog.  routes.py vs route.py VERDICT: they do NOT overlap. routes.py = read-only advice generator (given an ahn, print which determinate records/holders/lanes would name the parents; created 5 Sep commit a1316fe). route.py = the writer that appends one route line to record/routes_log.jsonl with a route_id (created 6 Sep commit 95279e9) and is what check_route_log/check_cutoff_lock consume. Only shared concern is the word 'route'; recommend renaming routes.py to route_advice.py (and updating se...

### tools-ops
Purpose: Operational tooling around the record: session bring-up reports (status_dashboard, session_start, daily_check, post_session_audit), the one-writer and routing preflights that gate record work (night_owner, preflight_routing), the blind-review packer/ingester with a planted decoy (review_pack, review_ingest), the per-line night report (night_report), the atomic JSON writer used by record writers (atomic_json), the global launch-folder PreToolUse guard and its selftest (launch_guard.patched, launch_guard_selftest), a browser login-state probe (sessions_check), and a stdio handshake test for t...
Files read: 14; not read: []
Entrypoints (14):
  - tools/review_pack.py: CLI `--kind verifier|second_opinion [--events E.. ] [--seed N]`, also `--selftest` (tempdir-isolated); listed in publish.py:107 tool-hash set; documented NEXT_SESSION.md:58. Imports rules/checks/...
  - tools/review_ingest.py: CLI `--pack PKG --transcript file --reviewer {opus,fable,zcode} --model-id id`; run by hand after a blind review; publish.py:107 hash set; writes record/reviews.json via atomic_json.write_atomic.
  - tools/night_owner.py: CLI, exit 0 QUIET / 1 ACTIVE, `--minutes N --ignore a,b`; env JOB (exported by out/runner.ps1:30). Called by tools/session_start.py:28 (subprocess, exit code ignored), tools/night_run.bat step 2 ...
  - tools/night_report.py: CLI `--since ISO | --hours N [--persons-before file]`, read-only; named in progress_gate_v2.py:222 block message, progress-gate.py:171, session-baseline.py; publish.py:107 hash set.
  - tools/status_dashboard.py: CLI no args, exit 0 always; CLAUDE.md session-start step 1; not invoked by any hook or script.
  - tools/session_start.py: CLI no args; CLAUDE.md step 2; .claude/scheduled_tasks.json prompt; publish.py:106 hash set; imports tools/growth_queue.py and tools/routes.py at runtime.
  - tools/daily_check.py: CLI, exit 0 pass / 1 warn / 2 fail; NEXT_SESSION.md:100 step 3 only. NO programmatic caller (grep .py/.bat/.ps1/.cmd: none) despite docstring lines 5-7 claiming dashboard + night runner call it.
  - tools/preflight_routing.py: CLI, exit 0 direct / 1 non-Anthropic, `--quiet`; tools/night_run.bat step 1 (errorlevel -> abort); tools/reader_isolation.py:78 names it in a message.
  - tools/sessions_check.py: CLI no args; ORPHANED (referenced only by RECOVERY_STATE_TRACKER.md and record/archives/git_history_before_github_2026-09-04.txt); imports tools/browser_worker.py and starts Chrome on tools/br...
  - tools/post_session_audit.py: CLI `[--since ISO]`; NEXT_SESSION.md only; imports tools/queue_ledger.verify_chain; writes .claude/session-reports/audit_<ts>.txt.
  - tools/atomic_json.py: library (write_atomic; read_json and append_line unused); `--selftest`. Imported by tools/review_ingest.py, identity.py, negative.py, queue_ledger.py, build_ledger.py, build_work_ledger.py, readi...
  - tools/launch_guard.patched.py: PreToolUse hook reading stdin JSON {tool_name,cwd}; installed copy is C:/Users/derek/.claude/hooks/launch-guard.py (global settings); byte-identical today (diff exit 0). The repo copy is...
  - tools/launch_guard_selftest.py: CLI `[path-to-guard.py]`, defaults to the STAGED copy; 11 subprocess cases.
  - tools/server_selftest.py: CLI no args; spawns tools/reading_server.py with tools/venv/Scripts/python.exe AT MODULE IMPORT (line 16); recommended by tools/mcp_doctor.py:130.
Internal deps (14):
  - tools/review_pack.py -> imports rules/checks/check_identity.py (_after), rules/checks/check_review.py (evaluate); reads record/{policy,events,sources,readings,reviews,conflicts,identities}.json; resolves images under ...
  - tools/review_ingest.py -> imports tools/atomic_json.py (write_atomic); reads out/_tmp/review/<PKG>_key.json (output of tools/review_pack.py), record/policy.json, record/reviews.json; writes record/reviews.json, scratc...
  - tools/night_owner.py -> reads out/runner.log and out/jobs/ (+running/) written by out/runner.ps1; reads scratch/vision_test/engine/ run folders written by tools/reading_engine.py; reads mtimes of every file in record/...
  - tools/night_report.py -> reads record/priorities.json, record/routes_log.jsonl, record/sources.json, record/persons.json, record/identities.json, record/reviews.json, record/negatives.json, optional --persons-before s...
  - tools/status_dashboard.py -> reads ~/.claude/settings.json, record/work_ledger.json (tools/build_work_ledger.py output), record/.last_scorecard.json (publish.py output), scratch/tk_jobs.jsonl (tools/tk_broker.py outpu...
  - tools/session_start.py -> executes tools/night_owner.py (subprocess); imports tools/growth_queue.py (build, print_queue) and tools/routes.py (routes_for); reads record/policy.json, record/RESUME.md, record/conflicts.j...
  - tools/daily_check.py -> executes tools/queue_ledger.py show (verified read-only), rules_gate.py (no writes found), tools/alignment_check.py (network), git; reads record/queue_ledger.json, record/work_ledger.json, .cla...
  - tools/preflight_routing.py -> reads ~/.claude/settings.json env.ANTHROPIC_BASE_URL and process env; invoked by tools/night_run.bat
  - tools/sessions_check.py -> imports tools/browser_worker.py (status, start, navigate, read_text -> Chrome on tools/browser-profile/, port 9333); reads tools/vault_services.json (21-byte list of service names)
  - tools/post_session_audit.py -> imports tools/queue_ledger.py (verify_chain); reads record/queue_ledger.json, record/work_ledger.json, scratch/tk_jobs.jsonl, .claude/session-state/pin_state.json, .claude/session-state/...
  - tools/atomic_json.py -> stdlib only; imported by tools/review_ingest.py:20, tools/identity.py:30, tools/negative.py:25, tools/queue_ledger.py:36, tools/build_ledger.py:28, tools/build_work_ledger.py:40, tools/reading_...
  - tools/launch_guard.patched.py -> stdlib only; executed by tools/launch_guard_selftest.py; installed as ~/.claude/hooks/launch-guard.py; its hk_blind_* exception exists for tools/reader_isolation.py temp dirs
  - tools/launch_guard_selftest.py -> executes tools/launch_guard.patched.py (default) or a given guard path via subprocess
  - tools/server_selftest.py -> executes tools/reading_server.py via tools/venv/Scripts/python.exe (fastmcp lives in tools/venv)
External deps (8):
  - Python 3.10.6 stdlib only across all 14 files (no third-party imports)
  - git (status_dashboard, session_start, daily_check, post_session_audit)
  - Windows schtasks / Task Scheduler task HK-Night (status_dashboard.night_line)
  - ~/.claude/settings.json env.ANTHROPIC_BASE_URL (preflight_routing, status_dashboard)
  - Chrome research profile tools/browser-profile/ on port 9333 via tools/browser_worker.py (sessions_check)
  - Network: familysearch.org, ancestry.com, fold3.com, newspapers.com, gedmatch.com, familytreedna.com (sessions_check page loads); dmhtree.netlify.app, dmhtree-share.netlify.app and GitHub via tools/alignment_check.py (...
  - tools/venv/Scripts/python.exe + fastmcp (server_selftest -> reading_server.py); note the orchestrator's venv is .claude/venv, a second venv
  - Windows %DATE% format ('Mon 09-14-2026') for scratch/night/night_*.log names consumed by daily_check:132
Reads (11): record/policy.json, events.json, sources.json, readings.json, reviews.json, conflicts.json, identities.json (review_pack); policy.json, reviews.json (review_ingest); record/priorities.json, routes_log.jsonl, sources.json, persons.json, identities.json, reviews.json, negatives.json (night_report); record/work_ledger.json, record/.last_scorecard.json, record/queue_ledger.json, record/RESUME.md, record/conflicts.json (status_dashboard, session_start, daily_check, post_session_audit); record/* file mtimes (night_owner); out/_tmp/review/<PKG>_key.json (review_ingest); out/runner.log, out/jobs/, out/jobs/running/ (night_owner, session_start); scratch/vision_test/engine/ run folders, runs.json, ...
Writes (8): record/reviews.json (review_ingest, via write_atomic) — the only record/ data write in this subsystem; scratch/reviews/RVnnn.txt verbatim transcript with header (review_ingest); out/_tmp/review/PKGnnn_<kind>/{package.json,prompt.txt,media/itemNN.ext} and out/_tmp/review/PKGnnn_<kind>_key.json (review_pack); scratch/night/BLOCKERS.txt append on FAIL (daily_check) — no reader exists; .claude/session-reports/audit_<YYYYmmdd_HHMMSS>.txt (post_session_audit); target path + same-dir .tmp then os.replace (atomic_json.write_atomic); Chrome process launch + navigation side effect (sessions_check via browser_worker.start); reading_server.py process spawn (server_selftest, at import)
Executed: RAN: `python tools/launch_guard_selftest.py` -> 11/11 PASS, exit 0 (against tools/launch_guard.patched.py); additionally `diff tools/launch_guard.patched.py ~/.claude/hooks/launch-guard.py` -> identical (exit 0, both 4343 bytes). `python tools/atomic_json.py --selftest` -> PASS (writes=660, target parses, no temp litter, LF only), tempdir only. `python tools/review_pack.py --selftest` -> PASS 6/6 in a tempdir with ROOT swapped; `git status --porcelain` unchanged afterwards. `--help` OK for review_pack, review_ingest, night_report. `python tools/night_owner.py` (read-only) -> QUIET exit 0. `python tools/preflight_routing.py` -> anthropic-direct exit 0. ruff (F,E9,B,W6) + pyflakes -> 5 unus...
Raw findings: 9 bugs, 20 slop (pending verification)
Notes: CORRECTIONS TO THE ORCHESTRATOR'S PREMISES. (1) sessions_check.py does NOT read ~/.zcode or ~/.claude/projects: it imports tools/browser_worker.py (Chrome on tools/browser-profile/, port 9333 — started if down), loads six research-site homepages and tests 'Sign In'/'Sign Out' markers, and reads tools/vault_services.json (21 bytes: ["ftdna","gedmatch"] — names only). Its only ~/.zcode mention is a restore hint string at line 35. ~/.claude/projects/**/*.jsonl is read (mtime only, last 15 min) by status_dashboard.live_sessions (lines 89-100) and by .claude/hooks/corrections-gate.py:29 (not in my set); ~/.zcode is read by tools/mcp_doctor.py:30-31 and tools/reading_server.py:70-71 (tk token/session paths; not in my set; contents not opened). sessions_check.py is orphaned (no live doc references) and opens Chrome as a side effect of a 'check' — I did not run it. (2) launch_guard.patched.py is referenced only by launch_guard_selftest.py:25 (default target), its own docstring, NEXT_SESSION.md:649/771, RECOVERY_STATE_TRACKER.md:33 and one session report; it is byte-identical to the installed ~/.claude/hooks/launch-guard.py today. (3) atomic_json adoption: write_atomic is used by 8 writers (review_ingest, identity, negative, queue_ledger, build_ledger, build_work_ledger, reading_engine, publish.py:917). Direct `json.dump(` remains in tools/review_pack.py (package/key under out/_tmp — not record/), tools/queue_ledger.py (alongside write_atomic; probably a selftest fixture), tools/au...

### night-shift
Purpose: Unattended nightly record session. register_night_task.ps1 installs a Windows Task Scheduler task "HK-Night" (daily 01:03, WakeToRun) whose action is tools/night_run.bat; set_night_hour.ps1 re-times that task. night_run.bat runs preflight_routing.py (Anthropic-only), night_owner.py (one-writer rule), a 4-turn headless permission probe (tools/night_probe.ps1 wrapping `claude -p` in an isolated, time-boxed process), then a bounded 200-turn `claude -p --model opus` shift with an explicit --allowed-tools allowlist, and finally a WIP bank (explicit-path `git add` list, commit, push). .claude/sch...
Files read: 10; not read: []
Entrypoints (8):
  - tools/night_run.bat — Task Scheduler action of task HK-Night (registered 11 Sep by register_night_task.ps1; NOT registered now); no arguments; can also be run by hand from cmd. Hard-codes PY=C:\Users\derek\AppData\Loc...
  - tools/night_probe.ps1 — invoked only by night_run.bat:90: `powershell -NoProfile -ExecutionPolicy Bypass -File tools\night_probe.ps1 -ProbeLog <path> -AllowTools "<list>" [-TimeoutSec 300]`; exit code = child claude r...
  - tools/register_night_task.ps1 — run once by hand (`powershell -File tools\register_night_task.ps1`); Register-ScheduledTask HK-Night + powercfg RTCWAKE=1.
  - tools/set_night_hour.ps1 — run by hand: `powershell -File tools\set_night_hour.ps1 -Hour 4 -Minute 7`; rewrites Triggers[0].StartBoundary of HK-Night.
  - .claude/scheduled_tasks.json — written by Claude Code's in-app CronCreate (task 48fc75ea, cron "3 1 * * *", createdAt 2026-09-09 20:25, lastFiredAt 2026-09-14 01:33); read by .claude/hooks/armed-check.py (SessionStart...
  - out/runner2.cmd — double-clicked by Derek; runs `powershell -NoProfile -ExecutionPolicy Bypass -File out\runner.ps1`.
  - out/runner.ps1 — infinite loop; picks out/jobs/*.cmd by name, moves to out/jobs/running/, sets env JOB/LOG, runs `cmd.exe /c out\run_one.cmd`; single instance via Global\ClaudeJobRunner_hunter_knotts mutex.
  - out/run_one.cmd — `@call "%JOB%" >> "%LOG%" 2>&1` then `exit /b %errorlevel%`; only ever invoked by runner.ps1:32.
Internal deps (18):
  - tools/register_night_task.ps1 -> (Task Scheduler action) tools/night_run.bat
  - tools/set_night_hour.ps1 -> mutates the HK-Night task created by tools/register_night_task.ps1 (no file edge; fails with ErrorActionPreference=Stop if the task is absent, which it is now)
  - tools/night_run.bat -> executes tools/preflight_routing.py (rc 1 aborts to bank)
  - tools/night_run.bat -> executes tools/night_owner.py (rc 1 = ACTIVE, aborts to bank)
  - tools/night_run.bat:90 -> executes tools/night_probe.ps1 (-ProbeLog scratch/night/probe_<DATE>.log, -AllowTools HKTOOLS)
  - tools/night_probe.ps1 -> launches `claude -p` whose prompt runs tools/night_owner.py; writes <ProbeLog>, <ProbeLog>.err, <ProbeLog>.timeout
  - tools/night_run.bat:92 -> reads-output-of tools/night_probe.ps1 (findstr QUIET|ACTIVE in probe log)
  - tools/night_run.bat:107 -> launches `claude -p` shift whose prompt reads NEXT_SESSION.md; stream -> scratch/night/shift_<DATE>.log; line 110 greps that file for 'requires approval'
  - tools/night_run.bat:122-140 -> git add record, scratch/tk_results, scratch/mcp_crops, scratch/matricula, scratch/prep_de, scratch/night, scratch/INFRASTRUCTURE_DEBTS.md, tools (incl. tracked tools/venv), CLAUDE.md, .c...
  - tools/night_owner.py -> reads out/runner.log, out/jobs/*.cmd, out/jobs/running/*.cmd, scratch/vision_test/engine/*, record/* mtimes; honours env JOB exported by out/runner.ps1:30
  - out/runner2.cmd -> out/runner.ps1 -> out/run_one.cmd -> out/jobs/<name>.cmd; writes out/runner.log, out/jobs/<name>.log, moves .cmd -> running/ -> .done
  - .claude/hooks/armed-check.py:30 -> reads .claude/scheduled_tasks.json (expiry <48h and lastFiredAt >26h warnings)
  - tools/status_dashboard.py:68-75 -> `schtasks /query /tn HK-Night`, falls back to .claude/scheduled_tasks.json
  - tools/daily_check.py:21,117-133 -> reads newest (by mtime) scratch/night/night_*.log for 'permission probe OK'; appends scratch/night/BLOCKERS.txt; reads scratch/night/DEPLOY_ALARM.txt
  - tools/close_print.py:29 -> writes scratch/night/close_print.log and scratch/night/DEPLOY_ALARM.txt (other writers into the same directory)
  - .claude/hooks/checkpoint.py:44-49 -> parallel banker: auto-stages scratch/night/, tools/, .claude/hooks/, NEXT_SESSION.md, record/ etc. after each tool call (duplicate of the bat's WIP list)
  - .claude/hooks/progress-gate.py:34,90-100 and progress_gate_v2.py -> run tools/night_owner.py
  - NEXT_SESSION.md:210-240 -> documents HK-Night/night_run.bat/48fc75ea; is the instruction source the shift prompt points at
External deps (9):
  - Windows Task Scheduler via ScheduledTasks PowerShell module (Register-ScheduledTask, Get-ScheduledTask, Set-ScheduledTask, Get-ScheduledTaskInfo, New-ScheduledTaskAction/Trigger/SettingsSet); schtasks.exe (dashboard)
  - powercfg.exe (/requestsoverride needs elevation; /SETACVALUEINDEX ... RTCWAKE)
  - cmd.exe batch semantics (byte-offset resume, findstr, %DATE% locale format = 'Mon 09/14/2026')
  - Windows PowerShell 5.1 (powershell.exe -NoProfile -ExecutionPolicy Bypass; Start-Process; System.Threading.Mutex)
  - claude CLI: npm shims C:\Users\derek\AppData\Roaming\npm\claude (extensionless sh script, FIRST on PATH), claude.cmd, claude.ps1 -> node_modules\@anthropic-ai\claude-code\bin\claude.exe; flags -p, --model opus, --max-...
  - Anthropic API via claude CLI (weekly quota; 13 Sep probe hit 'weekly limit')
  - Python 3.10 at C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe (hard-coded in night_run.bat and .claude/settings.json); tools/venv/Scripts/python.exe (in allowlist)
  - git + remote https://github.com/derekluxe-coder/hunter-knotts.git (push origin main every run)
  - Claude Code in-app cron (CronCreate) for 48fc75ea; Claude Code hooks (SessionStart/PreToolUse/PostToolUse/Stop) fire inside the -p shift
Reads (8): ~/.claude/settings.json (preflight_routing.py, env.ANTHROPIC_BASE_URL); NEXT_SESSION.md (by the shift session); scratch/night/probe_<DATE>.log (findstr verdict); scratch/night/shift_<DATE>.log (denial grep); out/runner.log, out/jobs/, out/jobs/running/, scratch/vision_test/engine/, record/* mtimes (night_owner.py); .claude/scheduled_tasks.json (armed-check.py, status_dashboard.py); scratch/night/night_*.log newest-by-mtime and BLOCKERS.txt (daily_check.py); out/jobs/*.cmd (runner.ps1)
Writes (8): scratch/night/night_<Ddd MM-DD-YYYY>.log (append, whole run); scratch/night/probe_<DATE>.log, probe_<DATE>.log.err, probe_<DATE>.log.timeout (night_probe.ps1); scratch/night/shift_<DATE>.log (full stream-json of the 200-turn shift; not yet produced — no shift has started); scratch/night/BLOCKERS.txt (append on probe failure / partial denial); git index + commit 'night run WIP checkpoint (record, harness, night artifacts)' + push origin main (every run, even when nothing to commit the push still runs); Task Scheduler task HK-Night; power scheme RTCWAKE AC/DC=1 (register_night_task.ps1) — RTCWAKE currently 1/1; out/runner.log, out/jobs/<name>.log, out/jobs/<name>.done, out/jobs/running/<nam...
Executed: Read-only. Ran: static PowerShell parse (System.Management.Automation.Language.Parser::ParseFile) of night_probe.ps1, register_night_task.ps1, set_night_hour.ps1, out/runner.ps1 -> 0 parse errors each. `python .claude/hooks/armed-check.py --selftest` (consumer of scheduled_tasks.json) -> ALL 5 PASS. Get-Help on night_probe.ps1 -> no comment-based help (uses # comments). Empirical PowerShell check of set_night_hour.ps1:10 string semantics -> prints "at 4:7.ToString('00')." (method not invoked). `Get-ScheduledTask -TaskName HK-Night` -> NOT registered; Microsoft-Windows-TaskScheduler/Operational has no HK-Night events (log evidently disabled), and no file in the repo mentions unregistering ...
Raw findings: 12 bugs, 9 slop (pending verification)
Notes: STATE FACTS A PLANNER MUST KNOW: (1) HK-Night fired three times (12/13/14 Sep, 01:03:02 each) and produced zero productive shifts: 12 Sep = 36 tool denials, 71 turns, $4.47, the session edited night_run.bat from inside itself; 13 Sep = probe hit the weekly quota and the bat died mid-file; 14 Sep = probe launch failure (extensionless 'claude' shim). The task is now unregistered; the Task Scheduler event log holds no HK-Night events and no repo file records the removal. The in-app cron 48fc75ea is the only live scheduler (lastFiredAt 14 Sep 01:33; the 02:04 'night run:' commits came from it) and armed-check.py expects it to self-expire ~7 days after 9 Sep 20:25 (i.e. ~16 Sep). (2) The 12 Sep 'byte-offset' hazard is real and the padding still holds: real `setlocal` is at byte 2113 vs the recorded 1952 resume point; do not edit night_run.bat from a night session. (3) .claude/settings.json still has no permissions block (debt #35), so headless runs depend entirely on --allowed-tools; runner.ps1 and friends are in gitignored out/ and the channel has been dead since 8 Sep 15:22. (4) tools/venv is TRACKED (6,199 files, committed in the 4 Sep snapshot 7f960ec, largest file 85.8 MB) and not ignored; `git add tools` in the bat and the 'tools/' DURABLE prefix in checkpoint.py both sweep it. Also tracked and swept: tools/launch_guard.patched.py, tools/reading_engine.py.bak_prepad (superseded files, outside this subsystem). tools/vault_services.json is a 21-byte service-name list (vault...

### deploy-site
Purpose: Static-site publishing chain. build.py renders record/*.json into out/index.html (becomes deploy/*/database.html), out/persons_joined.json, out/hunter-knotts.ged and out/VALIDATION.txt. generate.py takes a frozen page shell (snap/main/index.html, or $HK_SHELL) and rewrites its `var P = [...]` card array plus page furniture (generation columns, jump bar, gallery, counts, zoom/find UI) from the database into out/index_main.html. publish.py orchestrates: build -> render both front pages (main and read-only share shells) -> sync record JSON/MD/JSONL, 12 .py scripts, GEDCOM, media and thumbnails...
Files read: 12; not read: []
Entrypoints (10):
  - python publish.py            -> build + render + sync + gate (dry run, no upload); writes both deploy trees, record/RESUME.md blocks, record/.last_scorecard.json, record/.tool_hashes.json, record/deploy_manifest.json
  - python publish.py --deploy   -> the above, then git clean-tree gate (record/ deploy/ tools/ *.py), netlify.py upload of deploy/main and deploy/share, then verify_live()
  - python publish.py --verify-live  -> network verification only (no writes to RESUME.md)
  - python publish.py --deploy --i-know-the-tree-is-dirty -> bypasses the clean-tree gate
  - python build.py   (no args; env HK_ROOT) -> invoked by publish.py step [1]; also copied into deploy/*/record/
  - python generate.py (no args; env HK_ROOT, HK_SHELL) -> invoked by publish.py step [2] once per site with snap/main/index.html temporarily overwritten by that site's shell
  - python verify.py --manifest deploy/main -> invoked by publish.py; python verify.py alone -> standalone live hash verification of both domains
  - python netlify.py <tree> <main|share> [--dry-run] (env NETLIFY_AUTH_TOKEN or HK_NETLIFY_TOKEN; optional HK_NETLIFY_SITE_ID_MAIN/SHARE) -> invoked by publish.py step [8]
  - deploy/main/index.html, database.html -> served at https://dmhtree.netlify.app/ ; deploy/share/* -> https://dmhtree-share.netlify.app/
  - deploy/*/index.html inline JS: script 1 (L558) localStorage-backed window.storage polyfill + P array + layout/draw/drawer editor; script 2 (L656) zoom, deep links, jump-bar replacement; script 3 (L828) find box
Internal deps (11):
  - publish.py -> subprocess: build.py, generate.py (x2), integrity.py, no_guess_audit.py, rules_gate.py, completion.py, sweep.py, arith.py, tworead.py, verify.py --manifest, netlify.py; also `git status --porcelain`
  - publish.py -> import: tools/atomic_json.write_atomic, rules/checks/check_attribution, rules/checks/check_exhaustion, ocrcheck (root)
  - publish.py -> reads: out/persons_joined.json, out/index.html, out/index_main.html, out/hunter-knotts.ged, record/{events,sources,conflicts,negatives,readings,prose,persons,verification_ledger,completion}.json, record/...
  - publish.py -> writes: snap/main/index.html (TEMPORARILY overwritten with the share shell, then restored), %TEMP%/shell_main.html, %TEMP%/shell_share.html, deploy/{main,share}/index.html, deploy/{main,share}/database.h...
  - build.py -> reads record/{persons,events,sources,conflicts,negatives,idmap}.json, snap/main/<source id> (existence); writes record/idmap.json (atomic), out/persons_joined.json, out/hunter-knotts.ged, out/index.html, o...
  - generate.py -> reads out/persons_joined.json, record/{events,sources,conflicts,prose}.json, $HK_SHELL or snap/main/index.html; writes out/index_main.html
  - verify.py -> reads deploy/main/** (walk); writes record/deploy_manifest.json; standalone mode fetches both live domains
  - netlify.py -> reads deploy/<site>/** (walk, only .DS_Store/Thumbs.db/desktop.ini skipped); POST/PUT to Netlify API
  - deploy/*/index.html -> media/* and mediacat/* (467 JSON-escaped refs in the P array + 469 src/href attrs), fonts.googleapis.com CSS; database.html -> media/*, mediacat/* (469 attrs)
  - deploy/*/record/{build,verify,publish,bootstrap,integrity,netlify,view,completion,audit,no_guess_audit,generate,harvest}.py are byte copies of the root scripts (cmp confirmed for publish.py and build.py)
  - snap/main/index.html (shell) -> is itself a previously generated page (contains zoomctl, findbox, data-ahn, cfmark, 11 nav buttons, Wd=PADL+10*COLW); snap/share/index.html = same + 12 lines (title, CSS L108-115, banne...
External deps (7):
  - Python 3.10.6 stdlib only for all five scripts (json, re, shutil, hashlib, urllib.request, subprocess, tempfile, html); machine runs with PYTHONUTF8=1 (measured utf8_mode=1) which the encoding-less writes silently dep...
  - Netlify REST API https://api.netlify.com/api/v1 (bearer token from env NETLIFY_AUTH_TOKEN / HK_NETLIFY_TOKEN; site discovery by domain dmhtree.netlify.app / dmhtree-share.netlify.app)
  - Live sites https://dmhtree.netlify.app/ and https://dmhtree-share.netlify.app/ (verify_live, verify.py)
  - Google Fonts at runtime: https://fonts.googleapis.com/css2?family=Fraunces...&family=Archivo... and fonts.gstatic.com preconnect (index.html L7-9, both sites)
  - git CLI (clean-tree gate in publish.py L1134-1138)
  - Browser localStorage (main site edit persistence via the window.storage polyfill at index.html L559)
  - node v24.13.0 present on the machine but not used by the pipeline (used here only for the syntax check)
Reads (6): record/*.json, record/*.md, record/*.jsonl, record/archives/*; out/persons_joined.json, out/index.html, out/index_main.html, out/hunter-knotts.ged, out/VALIDATION.txt; snap/main/index.html, snap/share/index.html, snap/main/media/*, snap/main/mediacat/*; deploy/{main,share}/** (parity walk, manifest walk, upload walk, gate re-reads of index.html); record/.tool_hashes.json, record/.last_scorecard.json; env: HK_ROOT, HK_SHELL, NETLIFY_AUTH_TOKEN, HK_NETLIFY_TOKEN, HK_NETLIFY_SITE_ID_MAIN/SHARE
Writes (7): deploy/main/{index.html,database.html,record/**,media/*,mediacat/*}; deploy/share/{index.html,database.html,record/**,media/*,mediacat/*}; snap/main/index.html (transient overwrite + restore, publish.py L156-159); out/{persons_joined.json,hunter-knotts.ged,index.html,index_main.html,VALIDATION.txt}; record/{idmap.json,hunter-knotts.ged,persons_joined.json,RESUME.md,.last_scorecard.json,.tool_hashes.json,deploy_manifest.json}; %TEMP%/shell_main.html, %TEMP%/shell_share.html; scratch/night/DEPLOY_ALARM.txt (half-deploy alarm)
Executed: Did NOT run publish.py, build.py, generate.py, verify.py or netlify.py in any mode (each writes on invocation; build.py/generate.py have no --help). Ran read-only: (1) `.claude/venv/Scripts/python.exe -m pyflakes` and `-m ruff check --select F,E9,B006,B007` on publish.py build.py generate.py netlify.py -> 2 findings (build.py:21 unused `hashlib`; build.py:146 unused loop var `pid`), nothing else. (2) node v24 `vm.Script` compile of all 7 inline script blocks (3 in main, 4 in share index.html) -> all parse OK, no JS syntax errors. (3) Scripted src/href + JSON-escaped media-ref existence test under each deploy tree: index.html 469 local attr refs + 467 P-array refs, database.html 469 attr r...
Raw findings: 10 bugs, 14 slop (pending verification)
Notes: WHAT IS FINE: py_compile/pyflakes/ruff are clean apart from two trivial findings; all 7 inline script blocks parse under node; every media/ and mediacat/ reference on all four pages resolves to a file and every file on disk is referenced (0 orphans); main and share database.html are byte-identical; the completeness gates in publish.py are extensive and mostly well-targeted. The prior 'collapsed' claim is not supported by anything I measured. WHAT SHARE REDACTS: nothing in the data — the P array, prose, gallery and record/ are identical on both sites; living people are already 'name only' on both. Share differs only by a title prefix, a sticky banner, 8 CSS lines and a 4-line window.storage stub — and that redaction is ineffective (bug #2). JUDGED DELIBERATE, NOT SLOP: the many overlapping gates in publish.py (chart card / database / GEDCOM / live re-fetch), the two-tree byte-parity check, the shell-level idempotency guards, and the front-page count (122 on the chart) differing from database.html (162 people) — generate.py L768-769 documents the chart-vs-database distinction. Publishing the 12 .py scripts and the whole record/ into the public trees is a stated project design ('record, scripts ... synced to both trees'), not slop — but it is the direct cause of the __pycache__ hazard (bug #5). IMPORTANT FOR THE REPAIR PLANNER: (1) deploy/*/record/__pycache__ exist NOW (created 02:49 today, after the last 02:14 publish, almost certainly by the audit's own py_compile sweep) an...

### scratch-root-A
Purpose: One-off scout, capture, batch-driver and integration scripts from the 2-5 Sep 2026 sessions. Families: anc_* (Ancestry DOM scouting + native-resolution tile capture through the research browser; anc_capture.py is the live capture recipe cited by NEXT_SESSION.md), fs_* / levi_* / jj_* / formdump / dbg_fill / capture_scout_evidence (FamilySearch and newspaper DOM probes and screenshots via tools/browser_worker.py), ftdna_* (FTDNA login via vault, match-search API discovery, full match-list pull to dna/ftdna/), german_batch1-9 + bg_matricula_fetch (Matricula frame download and synchronous Tran...
Files read: 68; not read: []
Entrypoints (13):
  - anc_capture.py: `tools\venv\Scripts\python.exe scratch\anc_capture.py [outname] [force_level]` with the viewer already open in the research browser (CDP 9333); imported by anc_batch_n2.py, scratch/night2/rb_batch.py, ...
  - anc_batch_n2.py: `python scratch\anc_batch_n2.py [only_name ...]`; imported by anc_batch_n2c.py, anc_batch_n2d.py (which override ITEMS and reset sys.argv) and scratch/n4/anc_batch_n4.py
  - anc_cat2/anc_marr/anc_p2/anc_perf/anc_rec/anc_refine/anc_related/anc_rows/anc_search/anc_search2.py: `python scratch/<name>.py` from repo root (cwd-relative sys.path 'tools'); module-level side effects on import; no r...
  - fs_ark/fs_cat/fs_census/fs_click/fs_form/fs_links/fs_marr/fs_search/fs_walkers.py, levi_1900/levi_1900_ark/levi_1910/levi_ark_verify/levi_children.py, formdump.py, dbg_fill.py, capture_scout_evidence.py, jj_shot.py (`...
  - ftdna_browser_login.py: `python scratch/ftdna_browser_login.py` (vault.fetch('ftdna') at runtime); ftdna_discover.py -> ftdna_discover2.py (writes scratch/ftdna_posts.json) -> ftdna_probe.py / ftdna_probe2.py / ftdna_...
  - german_batch.py .. german_batch9.py: `python scratch/german_batchN.py`; import scratch/tk_pipeline.py by sibling path; german_batch9.py ends with os.system(scratch/no_guess.py); german_batch9.py mentioned in scratch/R...
  - bg_matricula_fetch.py: `python scratch/bg_matricula_fetch.py <volume> <frame> [...]` from repo root (cwd-relative record/archives/ and scratch/matricula/); referenced by scratch/prep_de/HANDOFF.md
  - bg_nara_8184.py: `python scratch/bg_nara_8184.py` from repo root
  - c035_decisive.py, escalate_audit.py, engine_batch1.py, engine_reread.py, engine_round2.py, g12_bands.py, g12_followups.py (`[job_id ...]` filter): drivers that shell out to tools/reading_engine.py ask; g12_* os.chdir ...
  - c046_bands.py, c046_bands2.py, c046_bands3.py, c046_lines.py, c046_lines2.py: `python scratch/c046_*.py` from repo root (cwd-relative snap/main/media path)
  - integrate_canonical.py: `python scratch/integrate_canonical.py` — writes record/*.json directly (applied 2 Sep 2026; E0204-E0209 all present in record/events.json now); integrate_tonight.py and integrate_round2.py: su...
  - lock_test.py: `python scratch/lock_test.py` — 4 processes x 50 locked appends, exit 1 on failure
  - lookup_person.py: `python scratch/lookup_person.py` from repo root — read-only
Internal deps (29):
  - scratch/anc_batch_n2.py -> imports tools/browser_worker.py, scratch/anc_capture.py (sets anc_capture.OUT, calls anc_capture.main(), anc_capture.perf_urls())
  - scratch/anc_batch_n2c.py -> imports scratch/anc_batch_n2.py (overrides b.ITEMS, calls b.main())
  - scratch/anc_batch_n2d.py -> imports scratch/anc_batch_n2.py (same pattern)
  - scratch/anc_capture.py -> imports tools/browser_worker.py (evaluate, evaluate_await)
  - scratch/anc_cat2.py, anc_marr.py, anc_p2.py, anc_perf.py, anc_rec.py, anc_refine.py, anc_related.py, anc_rows.py, anc_search.py, anc_search2.py -> import tools/browser_worker.py
  - scratch/fs_ark.py, fs_cat.py, fs_census.py, fs_click.py, fs_form.py, fs_links.py, fs_marr.py, fs_search.py, fs_walkers.py -> import tools/browser_worker.py
  - scratch/levi_1900.py, levi_1900_ark.py, levi_1910.py, levi_ark_verify.py, levi_children.py -> import tools/browser_worker.py (navigate, read_text, evaluate_await)
  - scratch/jj_click_zoom.py, jj_shot.py -> import tools/browser_worker.py (evaluate, _call Input.dispatchMouseEvent, screenshot)
  - scratch/formdump.py, dbg_fill.py, capture_scout_evidence.py -> import tools/browser_worker.py
  - scratch/ftdna_browser_login.py -> imports tools/browser_worker.py, tools/vault.py (fetch)
  - scratch/ftdna_discover.py -> imports tools/browser_worker.py (status, connect_to, _call Page.addScriptToEvaluateOnNewDocument); writes scratch/ftdna_reqs.json
  - scratch/ftdna_discover2.py -> imports tools/browser_worker.py; writes scratch/ftdna_posts.json
  - scratch/ftdna_probe.py, ftdna_probe2.py, ftdna_probe3.py -> import tools/browser_worker.py; read scratch/ftdna_posts.json (output of ftdna_discover2.py)
  - scratch/ftdna_pull.py -> imports tools/browser_worker.py (_devtools_json, connect_to, evaluate, evaluate_await, navigate; assigns bw._ws directly); reads scratch/ftdna_posts.json; writes dna/ftdna/matches_20260904.{js...
  - scratch/german_batch.py .. german_batch9.py -> import scratch/tk_pipeline.py (read_image); read record/archives/matricula_<vol>_frames.json; write scratch/calibration/*.jpg, scratch/tk_results/*.{txt,page.xml}, scratc...
  - scratch/german_batch9.py -> os.system executes scratch/no_guess.py
  - scratch/bg_matricula_fetch.py -> reads record/archives/matricula_{03158,03159,03160,03161,03168}_frames.json; writes scratch/matricula/*.jpg + fetch_log.jsonl (consumed by g12_bands.py, g12_followups.py)
  - scratch/c035_decisive.py, escalate_audit.py, engine_batch1.py, engine_reread.py, engine_round2.py, g12_bands.py, g12_followups.py -> subprocess tools/reading_engine.py ask
  - scratch/g12_bands.py, g12_followups.py, engine_round2.py -> read control crop scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg
  - scratch/g12_bands.py -> reads scratch/matricula/03159_04_00{21..30}.jpg; appends scratch/read_log.jsonl (same file scratch/tk_pipeline.py:41 appends to); writes scratch/g12_bands_results.json
  - scratch/engine_batch1.py, engine_reread.py, engine_round2.py, g12_followups.py -> read scratch/browser_shots/*.png (outputs of browser_worker.screenshot / jj_shot.py)
  - scratch/escalate_audit.py -> reads snap/main/media/*.jpg; appends scratch/escalation_results.jsonl
  - scratch/c035_decisive.py -> reads scratch/c035/*.jpg; appends scratch/c035/decisive_results.jsonl
  - scratch/c046_bands.py, c046_bands2.py, c046_bands3.py, c046_lines.py, c046_lines2.py -> read snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg
  - scratch/lock_test.py -> imports tools/reading_engine.py (_locked, _load, _save); writes+deletes scratch/lock_test.json
  - scratch/lookup_person.py -> reads record/persons.json, record/log.md
  - scratch/integrate_canonical.py -> reads+rewrites record/sources.json, record/events.json, record/persons.json
  - scratch/integrate_tonight.py, integrate_round2.py -> read+rewrite deploy/main/record/{sources,events,persons}.json (superseded by integrate_canonical.py per its docstring)
  - external references INTO this set: NEXT_SESSION.md:43,:140 -> anc_capture.py; scratch/night2/rb_batch.py, scratch/night2/rb_urls.py, scratch/rt26/fs_capture.py, scratch/rt26/fs_tiles.py -> anc_capture.py; scratch/n4/a...
External deps (13):
  - Chrome research browser via CDP on 127.0.0.1:9333 (tools/browser_worker.py PORT=9333; ftdna_pull.py hard-codes the port twice and imports websocket-client directly)
  - websocket-client (ftdna_pull.py:37 `import websocket as _wsmod`)
  - Pillow (anc_capture, c046_*, engine_round2, g12_bands, german_batch9)
  - numpy (c046_*; g12_bands imports it unused)
  - Transkribus REST (via scratch/tk_pipeline.py: account.readcoop.eu token endpoint, api-upload.transkribus.org S3 params; model 579509 Text Titan II; spends credits synchronously)
  - Matricula Online frame URLs (base64 in record/archives/matricula_*_frames.json), fetched with urllib + UA 'Mozilla/5.0'
  - NARA catalog legacy OpaAPI endpoints https://catalog.archives.gov/OpaAPI/v1/naids/<naid>/objects and /OpaAPI/media/... (bg_nara_8184.py; endpoint liveness not verified in this audit)
  - ancestry.com search/imageviewer pages and tile descriptors (securitytoken JSON + _files/<lvl>/<x>_<y>.jpg)
  - familysearch.org search/record/results, /ark:/61903/1:1:*, catalog
  - familytreedna.com /sign-in, /my/dashboardv2, /my/familyfinder/matches, POST /my/familyfinder/matches/search (in-page fetch with session cookies)
  - reclaimtherecords.org, newspapers.library.in.gov, ssdi.rootsweb.com, kdla.ky.gov (capture_scout_evidence.py page screenshots)
  - tools/vault.py fetch('ftdna') for FTDNA credentials (never printed; verified)
  - Anthropic readers claude-opus / claude-sonnet through tools/reading_engine.py (all engine drivers)
Reads (14): record/archives/matricula_{03158,03159,03160,03161,03168}_frames.json (german_batch*, bg_matricula_fetch); record/persons.json, record/log.md (lookup_person; integrate_canonical read-modify-write); record/sources.json, record/events.json (integrate_canonical read-modify-write); deploy/main/record/{sources,events,persons}.json (integrate_tonight, integrate_round2); scratch/ftdna_posts.json (ftdna_probe, probe2, probe3, pull); scratch/matricula/<frame>.jpg (g12_bands, g12_followups); scratch/browser_shots/*.png (engine_batch1, engine_reread, engine_round2, g12_followups); scratch/stephens_{1880,1900,1930}_census.jpg (g12_followups); scratch/c035/08_00{26,27,29}.jpg (c035_decisive); snap/mai...
Writes (12): record/sources.json, record/events.json, record/persons.json — DIRECT rewrite by integrate_canonical.py (bypasses tools/queue_ledger.py, routing check, night_owner); deploy/main/record/{sources,events,persons}.json — integrate_tonight.py, integrate_round2.py (superseded); dna/ftdna/matches_20260904.json, dna/ftdna/matches_20260904.csv (ftdna_pull; 21.7 MB + 3.4 MB, tracked); scratch/ftdna_reqs.json, scratch/ftdna_posts.json (tracked), scratch/ftdna_probe_resp.json (absent); scratch/<name>.jpg stitched captures (anc_capture, anc_batch_n2*); scratch/browser_shots/<name>.png via browser_worker.screenshot (anc_batch_n2 failures, jj_*, capture_scout_evidence, ftdna_browser_login); scratch/cali...
Executed: Nothing in this set was executed: every script is side-effecting on import (browser navigation, network fetches, Transkribus credit spend, record/ writes), and none has --help/--selftest. What was run: AST parse of all 67 (all parse); `.claude/venv/Scripts/python.exe -m pyflakes` (35 findings: unused `json`/`time`/`re`/`sys`/`os`/`numpy` imports in 30 files, unused locals anc_refine.py:24 `el` and bg_nara_8184.py:59 `saved`, german_batch3.py:40 f-string without placeholders); `-m ruff check` (291 findings, dominated by SIM115 open-without-context-manager, BLE001 blind except, I001 import order); an AST body-hash scan across all 67 (results in slop items); an empirical repro of the g12_fol...
Raw findings: 15 bugs, 18 slop (pending verification)
Notes: WHAT I JUDGED DELIBERATE (not slop): (1) the repeated `--control` Georgi/B crops on every reading_engine call in c035_decisive, escalate_audit, g12_bands, g12_followups, engine_* — that is the constitution's control-word gate and must remain per call; (2) the two independent readers (claude-opus decisive vs claude-sonnet bulk) selected per job in engine_round2/g12_followups; (3) the 3-worker cap in g12_* ('standing reminder'); (4) ftdna_pull's checkpoint-after-every-page and human-paced sleeps (ToS never-rule 6); (5) the 'skip if transcript exists' idempotency in every german_batch; (6) lock_test.py is a real test (asserts 200 unique entries, non-zero exit on failure) — no hollow tests in this set. CREDENTIALS: none hard-coded. ftdna_browser_login.py pulls user/pw from tools/vault.py at runtime and prints only IN/OUT/url (verified lines 13, 32, 67, 70). ftdna_pull.py:123 hard-codes the FTDNA kit number B1292028 — an account identifier already cited in record/sources.json, not a secret. scratch/ftdna_posts.json and scratch/ftdna_reqs.json are tracked; I inspected keys only (searchRequest fields incl. kitNum/matchEKit — identifiers, no token/cookie keys). dna/ftdna/matches_20260904.json (21.7 MB, tracked) holds third-party match names/surnames/notes — a privacy consideration for anything that publishes the repo, outside this audit's scope. DIRECT record/ WRITES: integrate_canonical.py only (record/sources|events|persons.json, applied 2 Sep 2026, all ids present now); integra...

### scratch-root-B
Purpose: Six families of one-shot session scripts from 3-4 Sep 2026 plus three still-live pieces. (1) register_* (20 files, ~3,400 lines): hand-written batch registrations that load record/*.json, append/patch sources, events, persons, readings, conflicts, negatives, verification_ledger, idmap, copy captures into snap/main/media + mediacat thumbnails, and dump the JSON back. (2) nara_* (8): NARA W.8184 pension-file capture via catalog IIIF and digitalObjects parsing. (3) obit_*/pan_shots/polly_sweep/recapture/strip_shots/walker_* (30): Chrome-DevTools browser probes (Ancestry 61843 obit index, Ances...
Files read: 78; not read: []
Entrypoints (16):
  - register_*.py (20): `python scratch/register_X.py` from repo root, no args; each is a one-shot that reads and rewrites record/*.json directly (json.dump) and writes snap/main/media; all last committed 2026-09-04 (7f96...
  - scratch/tk_pipeline.py: imported as module `tk_pipeline` by tools/tk_broker.py:36 (sys.path.insert scratch) and tools/reading_server.py:92,166 (token, COLID, read_image, MODEL, KURRENT_SPEC, EARLY_KURRENT); also a syn...
  - scratch/tk_bband.py, scratch/tk_kws_brunner.py: `python scratch/tk_bband.py` (no args) - import tk_pipeline and call read_image / auth_headers directly
  - scratch/tk_read.py: `python tk_read.py pages.json [--check]`; creds from env or HKCU\Environment; superseded, no importers
  - scratch/verify_runsheet_12sep.py and _v3.py: `python scratch/verify_runsheet_12sep.py` (no args, read-only); NEXT_SESSION.md:428 cites both as the certification gate
  - scratch/s1880_bands.py: `python scratch/s1880_bands.py`; spawns tools/reading_engine.py ask x5 (2 threads, claude-sonnet) with Georgi control
  - scratch/scan_03168_index.py: `tools\venv\Scripts\python.exe scratch/scan_03168_index.py`; shell=True subprocess of tools/reading_engine.py per index frame
  - scratch/no_guess.py: `python scratch/no_guess.py`; exits 1 on unproven skips; prototype of root no_guess_audit.py (which publish.py:211 runs)
  - scratch/tray_reconcile.py / tray_reconcile_v2.py: `python scratch/tray_reconcile*.py`; v2 supersedes v1 per its docstring
  - scratch/nara_capture_batch1.py: `python scratch/nara_capture_batch1.py` (no args); produces scratch/nara_batch1_manifest.json consumed by register_nara_batch1.py
  - nara_img_probe*.py, nara_objmap.py, nara_pageurl.py, nara_parse*.py: `python scratch/<f>.py` from repo root (relative paths 'tools', 'scratch/nara_w8184/...')
  - obit_flow.py: `python scratch/obit_flow.py FIRST LAST YEAR`; obit_open.py same argv; obit_capture.py `<record_href> <shot_name>`; obit_sweep.py/obit_sweep2.py no args (hard-coded TARGETS; sweep2 takes optional index);...
  - pan_shots.py `<url> <base>`; strip_shots.py `<url> <base>` (imports pan_shots); polly_sweep.py `[done_keys_csv]`; recapture.py no args
  - walker_1908_*.py (16), walker_anc_global.py, walker_bisect.py, walker_cap570.py, walker_cap590.py: `python scratch/<f>.py` from repo root, no args; walker_bisect shells out to Tesseract
  - np_login_check.py, t_eval.py, show_state.py: no-arg probes
  - write_handoff.py, write_mission.py: no-arg one-shots that splice text into NEXT_SESSION.md; anchors no longer present (both greps return 0) so their asserts now fail - spent
Internal deps (41):
  - tools/tk_broker.py -> imports scratch/tk_pipeline.py (COLID, API, UA, MODEL, _req, auth_headers) [LIVE, outside assignment]
  - tools/reading_server.py -> imports scratch/tk_pipeline.py (token, COLID at :92; read_image, MODEL, KURRENT_SPEC, EARLY_KURRENT at :166) [LIVE]
  - scratch/tk_bband.py -> imports scratch/tk_pipeline.py (read_image); writes scratch/tk_results/<frame>.page.xml/.txt
  - scratch/tk_kws_brunner.py -> imports scratch/tk_pipeline.py (auth_headers, COLID)
  - scratch/tk_pipeline.py -> reads ~/.zcode/tk_tokens.json, ~/.zcode/tk_session.json, ~/.zcode/cli/config.json; writes tk_tokens.json (atomic), tk_session.json (non-atomic), scratch/read_log.jsonl, scratch/skip_log.jsonl
  - scratch/neg_evidence.py -> imports scratch/obit_flow.py (do_search) and tools/browser_worker.py
  - scratch/obit_capture.py -> imports scratch/obit_flow.py (UNUSED) and tools/browser_worker.py
  - scratch/strip_shots.py -> imports scratch/pan_shots.py (zoom, drag) and tools/browser_worker.py
  - tools/browser_worker.py <- imported (sys.path.insert(0,'tools')) by: nara_img_probe, nara_img_probe2, nara_objmap, nara_pageurl, neg_evidence, np_login_check, obit_capture, obit_flow, obit_open, obit_sweep, obit_sweep...
  - scratch/s1880_bands.py -> subprocess tools/reading_engine.py ask; reads snap/main/media/296_...jpg and scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__20260903_205425/c2.jpg; writes scratch/s1880_bands/...
  - scratch/scan_03168_index.py -> subprocess tools/reading_engine.py (via tools\venv\Scripts\python.exe); reads scratch/matricula/03168_01_00*.jpg and scratch/vision_test/engine/c025-wlh-1936-birth-cert__claude-opus__202...
  - scratch/nara_capture_batch1.py -> reads scratch/nara_w8184/records_search.json; writes snap/main/media/277-287_*.jpg, snap/main/mediacat/NNN_t.jpg, scratch/nara_batch1_manifest.json
  - scratch/register_nara_batch1.py -> reads scratch/nara_batch1_manifest.json (output of nara_capture_batch1.py) and scratch/nara_w8184/page_{15,19,21,22,33,34,37,40,46,48,49}.md; writes record/{sources,events,conflicts,...
  - scratch/nara_parse.py, nara_parse2.py, nara_parse3.py -> read scratch/nara_w8184/records_search.json; nara_parse2 writes scratch/nara_w8184/objmap.json
  - scratch/nara_objmap.py -> writes scratch/nara_w8184/next_data.json
  - scratch/register_c046_close.py -> depends on media/277,278,280 registered by register_nara_batch1.py and media/247; writes record/{conflicts,events,readings,sources}.json
  - scratch/register_4sep_pm2.py, register_4sep_pm3.py -> depend on media/294-304 written by register_4sep_pm.py; register_4sep_fixes.py patches entities created by pm/pm2; register_batch_4sep_night.py upgrades E0240 crea...
  - scratch/register_batch3_night.py -> reads scratch/browser_shots/fs_1920_zoom_probe.png, fs_1910_stephens_boarder2.png; writes record/{sources,events,persons,idmap,conflicts,readings}.json
  - scratch/register_4sep_batchBE.py -> reads scratch/ky994042_0598_full.jpg, ky994042_0594_full.jpg, scratch/browser_shots/kyland_cco_hunter_results.png; writes record/{sources,negatives,events,persons}.json
  - scratch/register_audit_batch3.py -> shutil.copy scratch/c035/08_0026.jpg, 08_0027.jpg -> media/260,261; writes record/{events,sources,readings,verification_ledger,negatives}.json
  - scratch/register_brunton_batch4.py -> reads scratch/ancestry_brunton1921_cert_full.jpg, ancestry_brunton_cert_full.jpg; writes record/{sources,events,persons,readings,conflicts,verification_ledger}.json
  - scratch/register_bybee_batch2.py -> relative paths record/*.json and snap/main/media/241,247 (cwd-dependent); writes record/{events,conflicts,readings,sources,negatives}.json
  - scratch/register_c025_batch6.py -> reads scratch/ancestry_wlh_1936_birth_cert.jpg, ancestry_may_mehling_1974.jpg, ancestry_harryN_stephens_1983.jpg; writes record/{sources,events,persons,readings,conflicts}.json
  - scratch/register_census_batch9.py -> reads scratch/hunter_thomas_1840_census_p237.jpg; writes record/{sources,events,persons,readings}.json
  - scratch/register_ftdna_batch1c.py -> hashes dna/ftdna/matches_20260904.json; writes record/{sources,events,conflicts,readings,persons}.json
  - scratch/register_levi_index.py -> writes record/{sources,events,persons}.json
  - scratch/register_mehling_batch1.py -> relative paths (cwd-dependent); writes record/{sources,events,persons,readings,conflicts}.json
  - scratch/register_obits_batch8.py -> reads scratch/browser_shots/{samuel_walker_obit_1944,martha_afterzoom3,evaline_knotts_obit,gilbert_brunton_obit,may_mehling_obit,harryN_stephens_obit}.png and record/idmap.json; wri...
  - scratch/register_scout_evidence.py -> reads scratch/browser_shots/n026..n030 pngs; writes record/{sources,negatives}.json
  - scratch/register_scout_negatives.py -> writes record/negatives.json
  - scratch/register_stephens_batch5.py -> writes record/{sources,events,persons,negatives}.json
  - scratch/register_walker_batch7.py -> reads scratch/samuel_walker_1944_cert.jpg; writes record/{sources,events,persons,readings,conflicts}.json
  - scratch/register_batch7_index.py -> reads scratch/matricula/03168_01_0004.jpg; writes record/{sources,events,persons,readings}.json
  - scratch/no_guess.py -> reads record/archives/matricula_{03158,03159,03160,03161,03168}_frames.json, scratch/calibration/*.jpg, scratch/tk_results/*.txt, scratch/german_batch.log; writes scratch/tk_results/coverage_led...
  - scratch/tray_reconcile.py -> reads scratch/vision_test/engine/runs.json, audit_jobs.json, <run>/prompt.txt|transcript.txt, record/{readings,events,sources,conflicts,verification_ledger,persons,persons_joined}.json, re...
  - scratch/tray_reconcile_v2.py -> reads scratch/vision_test/engine/runs.json; writes scratch/tray_reconciliation_final.json
  - scratch/verify_runsheet_12sep.py -> reads scratch/prep_de/RUNSHEET.md, HANDOFF.md, ctrl_grades_12sep_v2.json, scratch/mcp_crops/*.jpg + manifest.jsonl, scratch/{matricula,calibration}/*.jpg, scratch/tk_results/*
  - scratch/verify_runsheet_12sep_v3.py -> reads scratch/prep_de/RUNSHEET.md, ctrl_grades_12sep_v3.json, scratch/mcp_crops/*.jpg, scratch/tk_results/*.jpg
  - scratch/show_state.py -> reads record/events.json, record/persons.json
  - scratch/write_handoff.py, write_mission.py -> read+rewrite NEXT_SESSION.md
External deps (15):
  - Pillow (PIL.Image) - every register_* add_media, nara_capture_batch1, no_guess, s1880_bands, walker_bisect, tk_pipeline.read_image
  - Transkribus TrpServer REST https://transkribus.eu/TrpServer/rest (auth/login, uploads/s3, collections/<col>/<doc>/fulldoc, search/fulltext) - tk_pipeline, tk_kws_brunner
  - Transkribus S3 upload https://api-upload.transkribus.org/s3/params - tk_pipeline.read_image
  - READ-COOP Keycloak https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token - tk_pipeline.token (refresh_token grant, client transkribus-webui-app), tk_read.get_token (password grant, client tran...
  - Transkribus Metagrapho https://transkribus.eu/processing/v1 - tk_read.py only
  - ~/.zcode/tk_tokens.json (exists), ~/.zcode/tk_session.json (exists), ~/.zcode/cli/config.json (exists; TRANSKRIBUS_USER/PASSWORD under mcp.servers.reading-server.env) - tk_pipeline; contents not read
  - Windows registry HKCU\Environment via winreg - tk_read.credentials
  - NARA catalog IIIF https://catalog.archives.gov/iiif/3/<opastorage path>/full/max/0/default.jpg and catalog pages /id/54133232?objectPage=N - nara_capture_batch1, nara_img_probe*, nara_objmap, nara_pageurl
  - Ancestry.com (search/collections/61843 obit index, /search/collections/1222, /imageviewer/collections/1222) - obit_*, walker_*
  - FamilySearch search/record/results - walker_1908_fs
  - newspapers.com (/image/<id>?terms=...&match=N, article viewer) - polly_sweep, recapture, obit_capture, np_login_check
  - tools/browser_worker.py -> Chrome DevTools Protocol on port 9333 (write_handoff text) - all browser probes
  - tools/reading_engine.py -> Anthropic readers claude-sonnet / claude-opus (paid) - s1880_bands, scan_03168_index
  - Tesseract-OCR C:\Program Files\Tesseract-OCR\tesseract.exe - walker_bisect
  - tools\venv\Scripts\python.exe - scan_03168_index PY constant
Reads (15): record/{sources,events,persons,readings,conflicts,negatives,verification_ledger,idmap}.json (register_*, show_state, tray_reconcile); record/log.md, record/RESUME.md (tray_reconcile); record/archives/matricula_*_frames.json (no_guess); scratch/vision_test/engine/runs.json, audit_jobs.json, run dirs (tray_reconcile*); scratch/nara_w8184/records_search.json, page_NN.md (nara_*, register_nara_batch1); scratch/nara_batch1_manifest.json (register_nara_batch1); scratch/prep_de/RUNSHEET.md, HANDOFF.md, ctrl_grades_12sep_v2.json, ctrl_grades_12sep_v3.json (verify_runsheet*); scratch/mcp_crops/*.jpg, manifest.jsonl (verify_runsheet*); scratch/matricula/*.jpg, scratch/calibration/*.jpg, scratch/tk_...
Writes (13): record/{sources,events,persons,readings,conflicts,negatives,verification_ledger,idmap}.json - 20 register_* scripts via json.dump (direct, no queue_ledger, no night_owner); snap/main/media/<NNN>_*.jpg and snap/main/mediacat/<NNN>_t.jpg - 11 add_media copies, nara_capture_batch1, register_audit_batch3 (shutil.copy), register_brunton_batch4; scratch/nara_batch1_manifest.json (nara_capture_batch1); scratch/nara_w8184/objmap.json (nara_parse2), scratch/nara_w8184/next_data.json (nara_objmap); scratch/tk_results/<frame>.txt, .page.xml (tk_bband, tk_pipeline __main__), <name>.alto.xml/.txt (tk_read); scratch/tk_results/coverage_ledger.json (no_guess); scratch/read_log.jsonl (tk_pipeline._log_re...
Executed: Read every line of all 78 files (large ones in sed chunks). Ran read-only: `python scratch/tk_read.py` with no args -> prints docstring, exit 0, no network; `python scratch/verify_runsheet_12sep.py` -> 'problems found: 0', 2 notes, exit 0; `python scratch/verify_runsheet_12sep_v3.py` -> 'problems found: 0', exit 0. Did not run anything that writes (no register_*, no tk_*, no tray_reconcile, no no_guess, no s1880/scan). pyflakes over all 78: 26 findings (23 unused imports, 1 undefined name nara_parse2:8 `dobj`, F541 register_scout_evidence:42, F841 no_guess:58 and tk_read:109). ruff --select E9,F,B006-B011: 35 findings (same plus B007 unused loop vars in 9 files). AST-hashed every top-leve...
Raw findings: 20 bugs, 24 slop (pending verification)
Notes: WHAT IS LIVE VS HISTORY. Only three things in this set are still load-bearing: (a) scratch/tk_pipeline.py - production Transkribus auth/upload code imported by tools/tk_broker.py:36 (sys.path.insert(0, ROOT/'scratch')) and tools/reading_server.py:92,166; do NOT delete or bulk-move scratch/*.py without relocating it and updating both importers; last modified 12 Sep (bd6740b). (b) scratch/verify_runsheet_12sep.py + _v3.py (12 Sep) - cited by NEXT_SESSION.md:428 as the certification check; both currently print 'problems found: 0' and exit 0, but the base one cannot exit nonzero by construction (bug above) so 'pass' is partly hollow. (c) tray_reconcile_v2.py's hand-reviewed disposition table and the two reading_engine drivers (s1880_bands, scan_03168_index) are reproducible evidence of how E0240 and the 03168 index scan were produced - keep for provenance, they are not entrypoints anymore. Everything else (75 files) was last touched in one commit on 2026-09-04 and predates night_owner (06 Sep), queue_ledger/reader_isolation/tk_broker (11 Sep): the 20 register_* scripts are the pre-constitution registration mechanism - direct json.dump into record/*.json, hand-picked ids, no routing check, no owner check, ~10 of them not idempotent. They are historical artefacts, not slop to refactor: the right repair is quarantine (archive dir or .py.txt) plus a note in NEXT_SESSION that registrations now go only through tools/queue_ledger.py. Refactoring their 11 add_media copies into a helpe...

### scratch-subdirs-A
Purpose: Two different kinds of scratch. (1) scratch/prep_de is the German (Matricula/Transkribus) prep lane: token minting and free transcript pulls from Transkribus (mint_token, check_jobs, pull_0017, wait_pull), PAGE-XML-driven evidence-crop and control-card cutters that append to scratch/mcp_crops/manifest.jsonl (cut_*.py, seg/cut_controls_13sep), staging diagnostics and contact sheets for the eye pass (check_region_pad, dedup_check, verify_widen, make_ctrl_sheets_v3), the work-ledger triage and credit-cost staging (triage_prepped -> triage_draft.json -> cert_costs -> cert_costs_lines.txt), plus...
Files read: 88; not read: []
Entrypoints (24):
  - prep_de/ask_fable_13sep.py: `python scratch/prep_de/ask_fable_13sep.py` from repo root (cwd-relative paths); shells out to tools/reading_engine.py ask for reader cowork-fable; SUPERSEDED by `python tools/certify.py as...
  - prep_de/cert_costs.py: `python scratch/prep_de/cert_costs.py` (no args, no --help); asserts 193 pile-(c) items; writes cert_costs_lines.txt
  - prep_de/check_jobs.py: module-level script, no args; lists Transkribus collection 2495613 (needs ~/.zcode/tk_tokens.json)
  - prep_de/check_region_pad_13sep.py: no-arg read-only diagnostic; hardcoded STEM/REQ
  - prep_de/cut_controls_13sep.py, cut_hblock_crops.py, cut_owed_0013_cells.py, cut_owed_0406_bands.py, cut_row_crops.py: no-arg one-shot cutters with hardcoded BOXES/JOBS tables; append scratch/mcp_crops/manifest.jsonl
  - prep_de/dedup_check_14sep.py, verify_widen_14sep.py, make_ctrl_sheets_v3.py: no-arg staging checks/contact sheets with hardcoded card lists
  - prep_de/mint_token.py: `python scratch/prep_de/mint_token.py` (prints expiry only) AND imported as a module by tools/tk_broker.py:224-226 and prep_de/wait_pull.py:18 (live infrastructure)
  - prep_de/pull_0017.py: no-arg; pulls two hardcoded docIds
  - prep_de/wait_pull.py: `python scratch/prep_de/wait_pull.py <docId> <out_stem>` (20-min poll loop)
  - prep_de/restage_controls_13sep.py: no-arg one-shot; rewrites certify_steps.json step 1 controls
  - prep_de/seg_controls_13sep.py: no-arg read-only ranking of control candidates (prints top 20)
  - prep_de/triage_prepped.py: no-arg; reads scratch/triage_dump.json; writes triage_draft.json (HANDOFF.md:673 'regenerate: scratch/prep_de/triage_prepped.py')
  - prep_de/certify_steps.json + certify_progress.json: DATA consumed/written by tools/certify.py (STEPS/PROG at certify.py:33-34)
  - rt26/ft.py, sweep.py, probe.py, ftfacets.py, ftraw.py: argparse/argv CLIs run as `tools\venv\Scripts\python.exe scratch/rt26/<x>.py ...` from repo root (sys.path.insert(0,'tools') is cwd-relative); ftfacets/probe/swee...
  - rt26/fs_tiles.py <ark> <out.jpg> [--level N]; fs_capture.py <ark> <out.jpg>; fs_probe.py <ark>: research-browser (CDP) capture/probe tools
  - rt26/ruler.py <img> <x0> <y0> <x1> <y1> <out> [step]; words.py <img> <y0> <y1> [x0] [x1] [gap]; cuts.py (no args)
  - rt26/ask_rt29.py [substring]: builds 4x2 reading_engine asks; register_rt29.py (data module, imported), register_rt29b.py (data module, imported), register_rt29c.py (main: writes record/*), fold_rt29.py (main), fix_ch...
  - rt20/ask_rt20.py, ask_rt20_r2.py, ask_de1777.py: module-level; os.chdir to the hardcoded workspace then run reading_engine asks; write runs*.txt
  - rt20/stage_blind.py, stage_blind2.py, recover_pending.py: module-level one-shots over scratch/vision_test/engine
  - rt20/band.py <frame> <R|L> <y0> <y1> <out>; band2.py <frame> <y0> <y1> <out>; extent.py <frame> <side> <y0> <y1>; rows.py <frame> <side> [xf0 xf1]; ovcrop.py <spec.json>; anc_search.py <url> [wait]
  - rt20/register_rt20.py, negative_rt20.py, fix_verifier.py, fix_gate.py, fix_name_prose.py: module-level one-shots writing record/*.json (call main() unguarded)
  - rt18/*.py: all module-level browser scrapes; fs_dump.py <url> [wait] [chars]; fs_ft.py <query> [state] [county]; fs_item.py <koha id>; fs_probe_img.py [dgs] [i]; ftapi.py <query> [count] [--raw]; the rest take no args
  - rt21/ask.py (no args, 9 targets x 2 readers), cap.py (tile capture via scratch/anc_capture), cuts.py/cuts2.py (no args), ingest.py (runs reading_engine answer per rt21 run, quarantines two targets), prof.py rows|cols|...
  - rt21/register.py (data module imported by register2.py), register2.py/register3.py/register4.py (main-guarded record writers), fix_gate.py/fix_gate2.py (module-level record writers), fold_reviews.py (main-guarded reco...
Internal deps (30):
  - prep_de/ask_fable_13sep.py -> reads prep_de/certify_steps.json; executes tools/reading_engine.py ask; writes prep_de/certify_progress.json (same file tools/certify.py owns)
  - prep_de/restage_controls_13sep.py -> rewrites prep_de/certify_steps.json (consumed by tools/certify.py)
  - tools/certify.py -> reads/writes prep_de/certify_steps.json, prep_de/certify_progress.json (certify.py:33-34)
  - tools/tk_broker.py:224-226 -> sys.path.insert(scratch/prep_de); import mint_token; mint_token.mint()
  - tools/build_work_ledger.py:36,165-168 -> PREP_DE path; creates the 'german_prep' ledger item pointing at prep_de/HANDOFF.md; reads scratch/mcp_crops/manifest.jsonl
  - prep_de/wait_pull.py -> imports prep_de/mint_token; writes scratch/tk_results/<stem>.txt/.page.xml
  - prep_de/pull_0017.py -> writes scratch/tk_results/03161_03_0016|0017(.txt,.page.xml,[_mcp]); appends scratch/read_log.jsonl
  - prep_de/check_jobs.py, pull_0017.py, wait_pull.py, mint_token.py -> ~/.zcode/tk_tokens.json (mint writes; others read); mint_token reads ~/.zcode/cli/config.json
  - prep_de/cert_costs.py -> reads prep_de/triage_draft.json, scratch/tk_results/*, scratch/matricula/*, scratch/calibration/*, scratch/mcp_crops/manifest.jsonl; writes prep_de/cert_costs_lines.txt (pasted into HANDOFF.md...
  - prep_de/triage_prepped.py -> reads scratch/triage_dump.json, scratch/mcp_crops/manifest.jsonl, tk_results/*.txt (via ledger art paths); writes prep_de/triage_draft.json (read by cert_costs.py)
  - prep_de/seg_controls_13sep.py -> prints candidate boxes that are hand-copied into cut_controls_13sep.py BOXES (line 26-27 comment)
  - prep_de/cut_controls_13sep.py, cut_hblock_crops.py, cut_owed_0013_cells.py, cut_owed_0406_bands.py, cut_row_crops.py -> read scratch/matricula|calibration/*.jpg + scratch/tk_results/*.page.xml; write scratch/mcp_crops...
  - prep_de/dedup_check_14sep.py, verify_widen_14sep.py, make_ctrl_sheets_v3.py -> read scratch/mcp_crops/ctrl_*.jpg (+manifest); verify_widen/make_ctrl_sheets write prep_de/ctrl_sheet_*.png
  - prep_de/check_region_pad_13sep.py -> scratch/tk_results/216_folio97_1777.page.xml (re-derives reading_engine's 35% pad)
  - rt26/ftfacets.py, rt26/probe.py, rt26/sweep.py -> from rt26/ft import search[, clean]
  - rt26/ft.py, ftraw.py, fs_capture.py, fs_probe.py, fs_tiles.py; rt18/* (all 17); rt20/anc_search.py; rt21/cap.py, fs_check.py, probe.py, record_page.py -> tools/browser_worker (research Chrome CDP)
  - rt21/cap.py -> scratch/anc_capture (sets anc_capture.OUT then anc_capture.main()); writes scratch/rt21/elmer_dc1937.jpg
  - rt26/ask_rt29.py, rt20/ask_rt20.py, ask_rt20_r2.py, ask_de1777.py, rt21/ask.py -> subprocess tools/reading_engine.py ask (writes scratch/vision_test/engine/<run>/)
  - rt21/ingest.py -> subprocess tools/reading_engine.py answer; moves engine runs to out/_tmp/abandoned_rt21_leak
  - rt20/ask_*.py -> write rt20/runs.txt, runs_r2.txt, runs_de.txt -> read by rt20/stage_blind.py, stage_blind2.py, recover_pending.py
  - rt20/stage_blind*.py -> copy scratch/vision_test/engine/<run>/{prompt.txt,c*.jpg,t1.jpg} to out/_tmp/blind|blind2; write rt20/blind_manifest.json, blind2_manifest.json
  - rt20/recover_pending.py -> reads scratch/vision_test/engine/runs.json; writes engine/<run>/pending.json
  - rt26/register_rt29b.py -> from register_rt29 import ...(all unused); rt26/register_rt29c.py -> from register_rt29 import M379,...,add_media; from register_rt29b import READINGS, OFFICIANT, GROVER51, jload, jsave
  - rt21/register2.py -> from rt21/register import M376, M377, CAPTURED, SRCFILE, READINGS, add_media (mutates READINGS in place)
  - rt26/register_rt29*.py, rt20/register_rt20.py, rt20/fix_gate.py, rt21/register*.py -> import tools/look (look.note -> scratch/read_log.jsonl) and tools/crop (crop.record -> record/readings.json)
  - rt26/register_rt29.py, rt20/register_rt20.py, rt21/register.py add_media -> copy scratch capture to snap/main/media/<name>.jpg + snap/main/mediacat/<n>_t.jpg
  - rt26/register_rt29c.py, fold_rt29.py, fix_check_s.py; rt20/register_rt20.py, negative_rt20.py, fix_verifier.py, fix_gate.py, fix_name_prose.py; rt21/register2.py, register3.py, register4.py, fix_gate.py, fix_gate2.py,...
  - rt26/register_rt29c.py, rt20/register_rt20.py, negative_rt20.py, rt21/register2.py -> read scratch/vision_test/engine/runs.json for check-Q gating
  - rt26/cuts.py -> scratch/rt26/rush_marriage_1871.jpg -> out/_tmp/rt29cuts/*.jpg, out/_tmp/rt29_contact.jpg; rt21/cuts*.py -> scratch/rt21/elmer_dc1937.jpg -> scratch/rt21/*.jpg, out/_tmp/rt21_*.jpg
  - rt20/band.py, band2.py, extent.py, rows.py, ovcrop.py -> scratch/jess_pr_HI_img%03d.jpg (hardcoded naming); ovcrop reads rt20/spec1.json
External deps (11):
  - Pillow (PIL.Image/ImageDraw) - all cutters, sheets, register add_media
  - numpy - seg_controls_13sep, cut_controls_13sep, band/band2/extent/rows/prof/words
  - websocket-client (imported by tools/browser_worker) - needed by the 27 browser scripts; present in tools/venv
  - Google Chrome research profile via CDP on port 9333 (tools/browser_worker; profile dir tools/browser-profile/ - not opened)
  - Transkribus REST https://transkribus.eu/TrpServer/rest (collection 2495613): check_jobs, pull_0017, wait_pull
  - readcoop OIDC token endpoint https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token, client transkribus-api-client, password grant (mint_token)
  - ~/.zcode/cli/config.json (TRANSKRIBUS_USER/PASSWORD read by mint_token) and ~/.zcode/tk_tokens.json (written by mint_token; read per call by reading-server MCP, check_jobs, pull_0017, wait_pull) - contents not read
  - FamilySearch: /service/search/fulltext/search JSON API (ft, ftraw, ftapi), deepzoom /service/records/storage/deepzoomcloud/dz/v1/<ark>/image.xml + image_files tiles (fs_tiles) and $dist (fs_capture), catalog/record/fu...
  - Ancestry.com image viewer / search pages (rt20/anc_search, rt21/cap, record_page, probe)
  - Matricula hosted-images URL pattern (HANDOFF.md section 10; fetch script lives outside these dirs at scratch/bg_matricula_fetch.py)
  - Interpreters: system python 3.10 (C:\Users\derek\AppData\Local\Programs\Python\Python310) for prep_de; tools/venv/Scripts/python.exe documented for rt26 CLIs; .claude/venv for ruff/pyflakes
Reads (9): scratch/prep_de/certify_steps.json, certify_progress.json, triage_draft.json; scratch/triage_dump.json; scratch/mcp_crops/manifest.jsonl and ctrl_*/crop_*.jpg; scratch/tk_results/*.txt, *.page.xml; scratch/matricula/*.jpg, scratch/calibration/*.jpg, scratch/jess_pr_HI_img*.jpg, scratch/rt26/rush_marriage_1871.jpg, scratch/rt21/elmer_dc1937.jpg, scratch/rt23/cen1900_pipecreek_leer.jpg; scratch/vision_test/engine/runs.json and engine/<run>/{pending.json,transcript.txt,prompt.txt,c*.jpg,t1.jpg}; scratch/rt20/runs.txt, runs_r2.txt, spec1.json; record/sources.json, readings.json, events.json, identities.json, conflicts.json, negatives.json, persons.json, idmap.json (rt* register/fix scripts); ...
Writes (9): scratch/prep_de/certify_progress.json (ask_fable_13sep), certify_steps.json (restage_controls_13sep), triage_draft.json, cert_costs_lines.txt, ctrl_sheet_v3_*.png, ctrl_sheet_widen_14sep_*.png; scratch/mcp_crops/manifest.jsonl (append) + ctrl_*.jpg / crop_*.jpg; scratch/tk_results/<stem>.txt/.page.xml (pull_0017, wait_pull); scratch/read_log.jsonl (pull_0017 log_read; look.note from register scripts); ~/.zcode/tk_tokens.json (mint_token, non-atomic); scratch/vision_test/engine/<run>/ (via reading_engine ask/answer); engine/<run>/pending.json (recover_pending); out/_tmp/blind, out/_tmp/blind2 (rmtree'd then rebuilt), out/_tmp/rt29cuts, out/_tmp/rt21_*.jpg, out/_tmp/abandoned_rt21_leak; scr...
Executed: Read-only audit; nothing that writes was run. pyflakes over all 85 .py files: 37 warnings, all 'imported but unused' (F401) - zero undefined names, zero syntax errors (matches the prior py_compile result; the code is not 'collapsed'). Ran: `python scratch/prep_de/check_region_pad_13sep.py` -> exit 0, reproduces the 13-Sep diagnosis (13 TextLines in the rendered band, 7 intended, 6 dragged in by a 99 px pad); `python scratch/prep_de/dedup_check_14sep.py` -> exit 0, 4x DIFFERENT-INK; `python scratch/rt21/prof.py rows scratch/rt21/c_male.jpg 0 200` -> exit 0, two rows; `tools/venv/Scripts/python.exe scratch/rt26/ft.py --help` and `sweep.py --help` -> exit 0 (importing tools/browser_worker ha...
Raw findings: 11 bugs, 18 slop (pending verification)
Notes: CROSS-ROUND COPY-PASTE, MEASURED (difflib line ratio): same-named files across rounds are NOT copies - rt26/cuts.py vs rt21/cuts.py 14.9%, rt26/probe.py vs rt21/probe.py 13.6% (a full-text prober vs a shadow-DOM prober), rt20/fix_gate.py vs rt21/fix_gate.py 9.6%; they share names and purpose, not code. The real duplication is (a) function-level helpers re-typed each round: jload/jsave 8x100%, sha16 3x100%, add_media 3x58-64%, line_regions 2x100% + lines 91%, hdr 2x100%, FS search() up to 80%, and the ink run-merge loop in 5 files; and (b) within-round 'v2' files: band/band2 71%, stage_blind/2 52%, rt18 fs_cens/fs_cens2 47%, fs_rec2/fs_records 47%, fulltext/ft2 48%, rt21 cuts/cuts2 47%, prep_de cut_hblock/cut_row 47%, cut_owed_0013/0406 44%. 37 of 85 files hardcode the workspace path; 55 of 85 have no __main__ guard (they execute on import - never `from fix_verifier import ...`).  JUDGED DELIBERATE, NOT SLOP: the opus+fable two-reader loops in every ask script and register's check-Q gating (rt26/register_rt29c.py:229-238, rt21/register2.py:155-172 refuse to register a reading with one vote); the sha16 assert after shutil.copyfile; the `assert not any(... already registered)` idempotency guards in register_rt29c/register2/register3/register4/negative_rt20/fold_reviews; the long narrative docstrings in register*/fix_*/fold_* (they are the record's own prose style, and CLAUDE.md never-rule 4 only bans names/dates in commit SUBJECTS); the different ink thresholds in band/extent...

### scratch-subdirs-B
Purpose: Per-session one-shot scripts that drove the record lane from 5 to 11 Sep 2026: (1) 'ask_*' launchers that shell out to tools/reading_engine.py for blind controlled reads; (2) 'cap/rb_*' capture drivers around tools/browser_worker.py + scratch/anc_capture.py; (3) 'register_*/record_*' scripts that copy a capture into snap/main/media, append sources/events/readings/persons/conflicts/negatives entries to record/*.json and call crop.record()/look.note(); (4) 'fix_*/fold_*' scripts that fold verifier/reviewer findings back into record/*.json by string replacement; (5) 'update_next_session*/ns14*...
Files read: 117; not read: ['scratch/integration/AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md (21 KB prose audit; read the first 40 lines/structure only - it is a report, not code; fix_levi_martha.py implements its section 7)', 'scratch/vision_test/engine/**/ non-.py contents (prompt.txt, transcript.txt, pending.json, images) - structure listed only; 80+ run folders', 'scratch/n11/*.txt session logs (commitmsg, deploy1-3, gate1-4) - not code; listed only', 'scratch/rt16/stage1.json, stage2.json, runs.txt; scratch/rt17/runs.txt - not code; listed only']
Entrypoints (6):
  - All scratch/*/ask*.py, cap.py, rb_*.py, register*.py, record_*.py, fix_*.py, fold_*.py, update_next_session*.py, ns14*.py, cut.py, grid.py, lines.py, rows.py, wordsheet.py: `python <script>` from repo root (most hardc...
  - scratch/n5/cut.py: `python cut.py <src> <name> x,y,w,h [scale]`; n11/grid.py: `<src> x0 y0 x1 y1 out [step] [scale]`; n11/lines.py: `<src> x0 x1 y0 y1`; n11/rows.py: `<src> x0 x1 [y0] [y1] [thr]`; n11/wordsheet.py: `<...
  - scratch/n5/test_pad.py and scratch/lock_test.py: `python <file>`; exit 0/1. Not invoked by rules_gate.py, verify_all.py, pre-commit or any hook (only prose references in NEXT_SESSION_ARCHIVE:717, RECOVERY_STATE_TRACKE...
  - scratch/rt25/register.py: not an entrypoint - a data module imported by rt25/register2.py via sys.path.insert (`from register import M378, ...`).
  - scratch/integration/merge3.py: `python scratch/integration/merge3.py --theirs-dir <dir> [--files tracked_modified.txt]`; job_integrate.cmd.template: copied to out\jobs\job_NNN_integrate.cmd for out\runner2.cmd (runner...
  - scratch/vision_test/engine/m351-c3-*/{crop,crop2,enhance,flat,native,profile,zoom,zoom2,asciimap}.py: written and run by the blind reader inside its own run folder (native.py/zoom.py/zoom2.py take argv); never invoked...
Internal deps (24):
  - scratch/n2/ask_n2.py, ask_n2b.py; n3/ask_n3.py; night1/ask_321.py, ask_322_324.py, ask_322b_324b.py; e0060_r2/ask_e0060_r2.py; n11/ask_n11.py; rt23/ask.py; rt25/ask.py; kn2/ask.py -> subprocess tools/reading_engine.py...
  - scratch/rt23/ingest.py, kn2/ingest.py -> subprocess tools/reading_engine.py answer --run; reads scratch/vision_test/engine/*/{transcript.txt,pending.json}
  - scratch/n2/record_n2.py, record_n2c.py; n3/register_n3_neg.py; rt16/register_rt16.py; rt17/register_rt17.py; n11/register_rt28.py, register_rt31.py; rt23/register_joseph.py; rt25/register2.py, fold.py -> read scratch/...
  - scratch/n2/record_n2.py, record_n2_fix.py, record_n2c.py, record_n2c_fix.py, record_n2c_fix3.py, record_n2c_fix3b.py; n3/register_n3.py, fix358.py; night1/record_321.py, record_322_324.py, fix_verifier_322.py; n11/reg...
  - scratch/n3/register_n3_neg.py; rt16/fix_n044.py; rt17/register_rt17.py; n11/register_rt28.py, register_rt31.py; rt23/register_joseph.py; rt25/register2.py, fold.py -> import look (repo-root look.py) -> appends the loo...
  - scratch/n2/ocrtest339.py -> import ocrcheck (repo-root) -> tesseract; reads record/sources.json
  - scratch/n3/register_n3_neg.py -> subprocess tools/negative.py stamp --id N043 -> rewrites record/negatives.json result header
  - scratch/n3/fix_reviews_ts.py -> EDITS tools/review_ingest.py (string patch, landed: review_ingest.py:62 now isoformat(timespec='seconds')); reads scratch/reviews/RV00*.txt headers; writes record/reviews.json
  - scratch/n4/anc_batch_n4.py; night2/rb_batch.py, rb_urls.py; rt23/cap.py; rt25/cap.py -> import tools/browser_worker + scratch/anc_capture (sets anc_capture.OUT then main()) -> writes scratch/<name>.jpg captures
  - scratch/night1/rb_probe.py, rb_login_probe.py; night2/rb_nav.py; n11/fs_arks.py, fs_search.py; rt22/search.py, search2.py, search3.py; kn2/search.py -> import tools/browser_worker (CDP 9333 research browser)
  - scratch/n5/test_pad.py -> import tools/reading_engine (pad_region, fetch_crop, _spec); reads scratch/n4/n1950_monroe_ed4884_s32.jpg; writes+deletes scratch/n5/_pad_*.jpg
  - scratch/lock_test.py -> import tools/reading_engine (_locked, _load, _save); writes+deletes scratch/lock_test.json
  - scratch/n3/register_n3.py -> reads scratch/n3/captures/*.jpg; writes snap/main/media/353-359.jpg, snap/main/mediacat/35N_t.jpg, scratch/n3/ids_n3.json; n3/fix358.py -> scratch/n3/captures/358_p557_leaf0653.jpg -> snap...
  - scratch/n4/register_n4.py -> reads scratch/n4_1908_*.jpg, scratch/n4_1910_*.jpg (produced by n4/anc_batch_n4.py) -> snap/main/media/360-361
  - scratch/n5/register_n5.py -> reads scratch/n4/n1950_monroe_ed4884_s32.jpg, scratch/n4/n1950_alexandria_ed4877_s22.jpg, scratch/jess_pr_FG_img644.jpg -> snap/main/media/362-364
  - scratch/night2/register_night2_a.py -> reads scratch/madison_ob_EG_img003/017/018/019.jpg, scratch/jess_gi_img038-042.jpg (from rb_batch.py) -> snap/main/media/342-350 (342-345 later moved out by n3/withdraw_342_345.p...
  - scratch/rt16/register_rt16.py -> scratch/jess_pr_HI_img087/204/205.jpg -> media/365-367; rt17/register_rt17.py -> scratch/jess_pr_FG_img184/185/489/490.jpg -> media/368-371; n11/register_rt28.py -> scratch/n11/mary_hu...
  - scratch/n11/cut.py, cut_targets.py, wordsheet.py, grid.py, lines.py, rows.py -> scratch/n11/mary_hunter_will_1857.jpg / knotts_1880_rush.jpg -> scratch/n11/proof_*.jpg, grid_*.jpg (region strings then pasted into ask_...
  - scratch/n2/update_next_session_n2.py, _n2b.py; n3/update_next_session_n3.py; night1/update_next_session.py; n5/ns14.py, ns14fix.py -> read/write NEXT_SESSION.md; _n2b/_n3 also read record/*.json, out/persons_joined.js...
  - scratch/rt25/register2.py -> imports scratch/rt25/register.py (M378, SRCFILE, CAPTURED, READINGS, W, H, add_media)
  - scratch/n5/fix_n5c.py -> writes record/rules.json (T-EXHAUSTION entry) and references rules/checks/check_exhaustion.py
  - scratch/fix_16_17/fix_levi_martha.py -> implements scratch/integration/AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md section 7; writes record/{persons,events,conflicts,sources,readings}.json
  - scratch/integration/merge3.py -> git show adb840c:<path>, git show HEAD:<path>, git merge-file; reads scratch/integration/tracked_modified.txt; writes scratch/integration/merged/; job_integrate.cmd.template -> tools/s...
  - scratch/vision_test/engine/m351-c3-*/ *.py -> sibling c1.jpg, c2.jpg, c3.jpg, t1.jpg in the same run folder -> *.png in the same folder
External deps (13):
  - Pillow (PIL) - every register/cut/enhance script
  - numpy - n11/lines.py, rows.py, wordsheet.py; vision_test asciimap.py
  - tesseract via ocrcheck.py (n2/ocrtest339.py)
  - Chrome DevTools Protocol research browser on port 9333, profile tools/browser-profile (browser_worker) - all rb_*/cap/search/fs_* scripts
  - Ancestry.com image viewer + search pages (imageviewer/collections/..., search/collections/...) - anc_batch_n4, rb_batch, rb_urls, rt22/*, rt23/cap, rt25/cap, kn2/search
  - FamilySearch.org search/record/results and ark image viewer - n11/fs_arks.py, fs_search.py (and DeepZoom tiling via scratch/rt26/fs_tiles.py referenced in rt28/rt31 captions)
  - Archive.org JP2 page images - n3 captures (referenced)
  - loc.gov Chronicling America - night1 negatives (referenced)
  - Transkribus IIIF (files.transkribus.eu, base JXKQUDSXOQEVCLJFWWVORHPL) - e0060_r2/ask_e0060_r2.py controls
  - git CLI - integration/merge3.py, job_integrate.cmd.template
  - out\runner2.cmd job runner (dead since 8 Sep per INFRASTRUCTURE_DEBTS #34) - template and docstrings
  - Netlify via publish.py --deploy (template)
  - cowork-opus / cowork-fable / claude-opus / claude-sonnet readers via reading_engine.py
Reads (5): record/{sources,events,persons,readings,conflicts,negatives,identities,reviews,rules,idmap}.json; record/routes_log.jsonl; record/verification_ledger.json; out/persons_joined.json; scratch/vision_test/engine/runs.json; scratch/vision_test/engine/<run>/{transcript.txt,pending.json}; snap/main/media/*.jpg (ask launchers, look.note, fix_n044); deploy/main/media/216 (ask_e0060_r2); scratch capture files: scratch/n4_*.jpg, scratch/n4/n1950_*.jpg, scratch/jess_pr_FG_img*.jpg, scratch/jess_pr_HI_img*.jpg, scratch/jess_gi_img*.jpg, scratch/madison_ob_EG_img*.jpg, scratch/knotts_1900_Monroe_sheet8.jpg, scratch/vannatter_lelia_1900_dc.jpg, scratch/n3/captures/*.jpg, scratch/n11/*.jpg, scratch/rt23/...
Writes (7): record/{sources,events,persons,readings,conflicts,negatives,identities,reviews,rules,idmap}.json (non-atomic json.dump in every script except crop.record); record/routes_log.jsonl (register_rt28 appends RT0030); snap/main/media/321-381 (selected) + snap/main/mediacat/NNN_t.jpg thumbnails; deploy/{main,share}/media/358 (fix358); out/_tmp/withdrawn_night2/ (withdraw_342_345 moves 342-345); NEXT_SESSION.md (six updater scripts, string surgery); tools/review_ingest.py (patched in place by n3/fix_reviews_ts.py); scratch/vision_test/engine/<run>/ folders (via reading_engine subprocess); the look log (look.note); scratch/<name>.jpg captures; scratch/n11/proof_*.jpg, grid_*.jpg; scratch/rt23/*.jp...
Executed: Nothing that writes was run. Ran: (1) `.claude/venv/Scripts/python.exe -m pyflakes` over all 105 assigned .py files: exit 1 with 22 findings, every one an unused import/variable (listed under slop); zero undefined names or syntax errors, consistent with the parent's py_compile claim - the code is not 'collapsed'. (2) Pure-Python arithmetic check: round(90*0.35) == 31 (raw 31.499999999999996), round(45*0.35)==16, round(400*0.35)==140, round(10*0.35)==4 - used to verify test_pad.py expectations against reading_engine.pad_region. (3) Read-only JSON inspection of record/conflicts.json key-sets, record/idmap.json, record/sources.json (media/381 people) and record/persons.json names. (4) git lo...
Raw findings: 14 bugs, 21 slop (pending verification)
Notes: VERDICT ON THE TWO TESTS (parent's question): scratch/n5/test_pad.py is NOT hollow - 12 check() calls compare computed values to specific expected numbers, failures are collected and the process exits 1; I re-derived every expectation against tools/reading_engine.py pad_region/local_crop/fetch_crop (lines 151-205) and all 12 are correct today, one of them (line 33) for a reason its comment gets wrong (float rounding). scratch/lock_test.py is NOT hollow - 4 processes x 50 locked read-modify-write appends, asserts exactly 200 unique entries, exits 1 on loss. Weaknesses: neither is executed by any gate/hook (grep shows only prose references), test_pad depends on a 3.7 MB uncommitted-style scratch image and on the 7 Sep --pad semantics that reading_engine changed on 13 Sep, and lock_test uses private _locked/_load/_save.   COPY-PASTE MEASUREMENT across n*/night*/rt* rounds: 105 scripts; the same six concerns recur in every round - ask launcher (11 copies), add_media (8 copies, 3 behaviours), record JSON load/save (~7 idioms, 0 atomic), pixel->fraction box (11+ definitions), two-reader ledger preflight (9 copies, 2 truthiness tests), id minting (5 idioms + 7 hardcoded ids). Each round (n2 5 Sep -> n3 6 Sep -> n4/n5 7-8 Sep -> rt16/17 8 Sep -> rt22-25/kn2 9-10 Sep -> n11 11 Sep) re-derives these from the previous round's file rather than from a tool; style drifts from one-line `a; b; c` scripts (n2) to PEP8-ish modules (n11) with no shared helper ever extracted. The reader-artif...

### zcode-home
(reader result missing - re-running in the resumed workflow)

### claude-projects
Purpose: C:\Users\derek\.claude\projects is Claude Code's per-cwd transcript and auto-memory store, not a codebase. It holds (a) session transcripts (*.jsonl, one per session, keyed by the cwd the session launched from), (b) per-session subdirs with subagent transcripts, persisted Workflow-tool scripts (workflows/scripts/*.js) and their agent outputs (subagents/workflows/wf_*/), tool-results spill files, and (c) auto-memory dirs (memory/MEMORY.md index + one .md per memory). 387 project folders exist: 3 real (C--Users-derek: 8 sessions/71 MB-class; C--Users-derek-hunter-knotts: 20 sessions, 71 MB, 1...
Files read: 47; not read: ['All *.jsonl transcripts (deliberately: private data; only head -c 2000 of one 1.3 KB session read for format)', 'C:\\Users\\derek\\.claude\\projects\\*\\subagents\\workflows\\wf_*\\agent-*.jsonl (187 files; listed, not read)', 'WSL-side memory dir ~/.claude/projects/-home-derekluxe/memory/ (distro is Stopped; starting it is a state change, not done)']
Entrypoints (6):
  - memory/MEMORY.md: loaded automatically by Claude Code at session start for sessions whose cwd maps to that project folder (C--Users-derek -> C:\Users\derek; C--Users-derek-hunter-knotts -> the repo). The hunter-knotts...
  - workflows/scripts/*.js: executed once by the Workflow tool in the session whose id names the parent folder; persisted for resume. They are not invoked by anything in the repo.
  - *.jsonl transcripts: written by Claude Code; read by .claude/hooks/corrections-gate.py (Stop hook) via transcript_path / PROJECTS_DIR lookup.
  - C--Users-derek-AppData-Local-Temp-hk-blind-*: created when tools/reader_isolation.py launches a blind reader with cwd in a neutral temp dir; the user-level PreToolUse hook C:\Users\derek\.claude\hooks\launch-guard.py ...
  - C--WINDOWS-system32: created 2026-04-28 by a session spawned with cwd=C:\WINDOWS\system32 (Claude Desktop MCP spawn cwd); orphan.
  - python tools/launch_guard_selftest.py [path]: defaults to tools/launch_guard.patched.py, optionally the live ~/.claude/hooks/launch-guard.py.
Internal deps (29):
  - C:\Users\derek\hunter-knotts\.claude\hooks\corrections-gate.py -> reads C:\Users\derek\.claude\projects\<project>\<session_id>.jsonl (line 29 PROJECTS_DIR = ~/.claude/projects; line 127-128 find_transcript(session_id,...
  - C:\Users\derek\.claude\settings.json (user) -> PreToolUse hook C:\Users\derek\.claude\hooks\launch-guard.py -> governs every cwd under AppData\Local\Temp\hk_blind_* (the hk-blind project folders here)
  - C:\Users\derek\hunter-knotts\tools\launch_guard_selftest.py -> executes tools/launch_guard.patched.py (identical to ~/.claude/hooks/launch-guard.py)
  - C:\Users\derek\hunter-knotts\tools\reader_isolation.py -> creates the Temp hk-blind cwds whose transcripts land in C--Users-derek-AppData-Local-Temp-hk-blind-* (inferred from folder names + memory text; reader_isolati...
  - C--Users-derek\memory\runpod-studio-decommissioned.md -> [[runpod-pod-lifecycle]], [[derek-wants-the-best-gpu]], [[facefusion-render-pipeline]], [[facefusion-vram-arena]], [[facefusion-perf-findings]], [[facefusion-cu...
  - C--Users-derek\memory\derek-laptop-environment.md -> [[pgrep-must-not-match-itself]] (MISSING), [[ancestry-mcp-server-setup]] (ok)
  - C--Users-derek\memory\ancestry-mcp-server-setup.md -> [[derek-laptop-environment]]
  - C--Users-derek\memory\derek-wants-measured-not-guessed.md -> [[derek-wants-the-best-gpu]], [[video-3d-and-upscale-pipeline]]
  - C--Users-derek\memory\derek-wants-the-best-gpu.md -> [[runpod-pod-lifecycle]], [[derek-wants-measured-not-guessed]]
  - C--Users-derek\memory\derek-lora-downloads-just-execute.md -> [[derek-wants-measured-not-guessed]], [[forge-api-auth-trap]]
  - C--Users-derek\memory\look-at-the-output-not-the-metric.md -> [[derek-wants-measured-not-guessed]]
  - C--Users-derek\memory\never-launch-jobs-unguarded.md -> [[derek-wants-measured-not-guessed]], [[video-3d-and-upscale-pipeline]]
  - C--Users-derek\memory\facefusion-vram-arena.md -> [[facefusion-perf-findings]]
  - C--Users-derek\memory\facefusion-yaw-distortion.md -> [[facefusion-perf-findings]]
  - C--Users-derek\memory\facefusion-cuda-silent-cpu-fallback.md -> [[facefusion-perf-findings]], [[derek-wants-measured-not-guessed]]
  - C--Users-derek\memory\facefusion-perf-findings.md -> [[facefusion-cuda-silent-cpu-fallback]], [[facefusion-vram-arena]], [[facefusion-yaw-distortion]]
  - C--Users-derek\memory\facefusion-swap-quality-and-upscale.md -> [[facefusion-render-pipeline]], [[video-3d-and-upscale-pipeline]]
  - C--Users-derek\memory\forge-api-auth-trap.md -> [[runpod-pod-lifecycle]], [[derek-wants-measured-not-guessed]]
  - C--Users-derek\memory\video-3d-and-upscale-pipeline.md -> [[facefusion-render-pipeline]], [[derek-wants-measured-not-guessed]]
  - C--Users-derek\memory\video-download-project.md -> [[video-3d-and-upscale-pipeline]], [[dailywire-paywall-trailer-trap]]
  - C--Users-derek\memory\dailywire-paywall-trailer-trap.md -> [[look-at-the-output-not-the-metric]], [[video-download-project]]
  - C--Users-derek\memory\hunter-knotts-hook-harness.md -> describes C:\Users\derek\hunter-knotts\.claude\hooks\{pre-tool-guard,stop-gate,session-baseline,progress-gate}.py, .claude/settings.json, .claude/venv, .pre-commi...
  - C--Users-derek-hunter-knotts\a137e5ae...\workflows\scripts\verify-hook-harness*.js -> target C:\Users\derek\hunter-knotts\.claude\hooks\pre-tool-guard.py and stop-gate.py (7 red-team rounds; their agent outputs are in...
  - C--Users-derek-hunter-knotts\265af178...\verify-prep-triage-*.js -> reads scratch/prep_de/triage_draft.json, triage_prepped.py, HANDOFF.md, scratch/triage_dump.json
  - C--Users-derek-hunter-knotts\7f2c2cd1...\grade-control-cards-*.js -> reads scratch/prep_de/ctrl_sheet_v2_1..5.png
  - C--Users-derek-hunter-knotts\7f2c2cd1...\verify-runsheet-*.js -> reads scratch/prep_de/RUNSHEET.md, scratch/mcp_crops/, scratch/tk_results/, scratch/prep_de/ctrl_grades_12sep_v2.json, HANDOFF.md, NEXT_SESSION.md
  - C--Users-derek-hunter-knotts\f65ae0db...\grade-control-cards-v3-*.js -> reads scratch/mcp_crops/ctrl_20260912_*.jpg and *_clahe.jpg
  - C--Users-derek-hunter-knotts\b2496894...\hk-audit-map-find-verify-*.js -> the running audit (this agent); reads the whole repo + ~/.zcode + this store
  - C--Users-derek\3578d0cf...\dailywire-site-survey-*.js -> C:\yt-dlp\yt-dlp.exe, C:\yt-dlp\yt-dlp-plugins, scratchpad under AppData\Local\Temp\claude\C--Users-derek\3578d0cf...\scratchpad (not hunter-knotts)
External deps (7):
  - Claude Code CLI v2.1.221 (writes the store; transcript lines carry version, cwd, gitBranch, sessionId)
  - Workflow tool runtime (agent(), parallel(), pipeline(), phase(), log() in the .js scripts)
  - Python 3.10.6 at C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe (hook interpreter named in memory and settings)
  - pre-commit 4.6.2 in C:\Users\derek\hunter-knotts\.claude\venv (verified present)
  - dailywire-site-survey only: https://www.dailywire.com, https://stream.mux.com, C:\yt-dlp\yt-dlp.exe nightly@2026.07.23
  - verify-hook-harness only: https://docs.claude.com/en/docs/claude-code/hooks (WebFetch by a claude-code-guide agent)
  - Memory-referenced but decommissioned: RunPod GraphQL api.runpod.io, CivitAI API, HuggingFace (all HISTORY per runpod-studio-decommissioned.md; not verified, no credentials read)
Reads (4): C:\Users\derek\.claude\projects\*\memory\MEMORY.md and linked .md (by Claude Code at session start); C:\Users\derek\.claude\projects\<project>\<session>.jsonl (by .claude/hooks/corrections-gate.py); C:\Users\derek\.claude\settings.json (user; env keys API_TIMEOUT_MS, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC; one PreToolUse hook); verification reads this audit made: python --version, where pip, pip check, ls of Claude_pzs8sxrjxfjjc, mcp-servers, gedcom, C:\yt-dlp, Documents\video-pipeline, wsl -l -v, git log for 46a64ae/ccad10e/0e6a65c, .claude/hooks listing, .gitignore lines 17-18
Writes (2): Nothing in this audit. The store itself is written only by Claude Code: transcripts, subagents/workflows/wf_*/agent-*.jsonl + journal.jsonl, tool-results/*.txt (34 files in the current session b2496894), memory/*.md (auto-memory).; hk-blind-* and tmp-* Temp project folders are written whenever a reader/probe launches from a temp cwd; each gets an (empty) memory/ subdir.
Executed: Ran read-only: index/disk/wiki-link cross-check script over memory/ (19 index lines vs 20 files; 1 file unindexed; 17 distinct [[links]], 1 missing); frontmatter shape check over all 20 files (all have name+description; type is nested under metadata: in all 20; system32 file uses top-level type:); python --version -> 3.10.6; where pip -> Python313\Scripts\pip.exe first (python.exe for 313 absent; Python313 dirs first on PATH, duplicated) confirming the pip-debris memory; python -m pip check -> 2 conflicts (fastapi 0.94.0 requires pydantic<2 but 2.13.4 installed; requires starlette<0.27 but 1.6.0 installed) contradicting the memory's "pip check clean"; ls of Claude Store package, %APPDATA%...
Raw findings: 9 bugs, 5 slop (pending verification)
Notes: WHAT THE 13 PERSISTED WORKFLOWS DID (documentary value for the planner): (1) verify-hook-harness (wf_2d8049aa, 2026-09-09 16:49): three parallel agents — a claude-code-guide agent checking hook JSON/exit-code schemas against official docs, a bypass hunter against pre-tool-guard.py v1, an edge-case hunter against stop-gate.py (sandbox repos under /tmp, shim pre_commit via PYTHONPATH). (2) r2 (wf_374b494b 17:13): bypass round 2 + false-positive audit (~40 realistic commands) + stop-gate edge round 2 (newline filenames, -z splitting, timeout path, cp1252). (3) r3 (wf_ac054e95 17:36): v3 command-position anchoring; bypass + ~94-command FP sweep + 12 must-deny canaries. (4) r4 (wf_d820e030 18:03): v4 wrapper stripper; bypass + ~60-command FP sweep + 15 canaries. (5) r5 (wf_749b5f20 18:15): v5 quote-aware splitter; bypass + 20 canaries. (6) r6 (wf_66651e68 18:27): v6 escape handling / process+command substitution; single convergence agent. (7) r7 (wf_3b7277c8 18:44): v7 flag_normalize; single convergence agent. The memory says the 303-payload batteries were deleted; the agents' outputs that could regenerate them DO survive in C--Users-derek\a137e5ae...\subagents\workflows\wf_*\agent-*.jsonl (45 files) — note the session is split: transcript + subagent outputs under C--Users-derek, scripts under C--Users-derek-hunter-knotts. (8) verify-prep-triage (wf_060a32a0, 2026-09-12): four lenses (cert-path completeness, dead-lead risk, hidden thread content, arithmetic) over the 397-item p...

### visual-assets
Purpose: The visual-assets subsystem is pure data, not code: (1) "Claude outputs/" holds three magnified document-field crops that are the exhibits for a 5 Sep audit essay, plus three other markdown essays (an attribution audit and two self-assessment essays) that were committed "as found"; (2) deploy/main/media and deploy/share/media are the byte-identical served copies of every registered, on_server document image for the two Netlify sites; (3) snap/main/media is the upstream capture store (every registered document image, plus captures not yet promoted to a rendered source) from which publish.py/...
Files read: 13; not read: []
Entrypoints (5):
  - Claude outputs/*.png: no code entrypoint; viewed by humans as exhibits for Claude outputs/AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md line 106. Zero references anywhere in the repo (grep for the three filenames outs...
  - Claude outputs/*.md: human-read essays. why-i-will-not.md section 7 is cited by the docstring of .claude/hooks/progress-gate.py:4 as the design origin of the progress gate. Whole folder excluded from pre-commit by .pr...
  - deploy/main/media and deploy/share/media: populated by bootstrap.py:136-138 (shutil.copytree from snap/main/{media,mediacat}) on cold start, and by publish.py:191-202 (per-source copy from snap/main for every source w...
  - snap/main/media: written by bootstrap.py:112-129 (download of every on_server image/thumb plus every media ref in the live pages) and by capture scripts (e.g. scratch/rt26/fs_tiles.py per the media/381 caption). Read ...
  - scratch/**/*.png|jpg: outputs of the reading engine / crop / tile / browser-shot scripts; no single entrypoint; tracked in git (3826 files, 0 untracked).
Internal deps (12):
  - bootstrap.py -> reads record/sources.json (on_server, image, thumb) and snap/{main,share}/index.html media refs; writes snap/main/media, snap/main/mediacat; copies snap/main/{media,mediacat} -> deploy/{main,share}/{me...
  - publish.py -> reads record/sources.json (on_server, image_pending); copies snap/main/<rel> -> deploy/{main,share}/<rel> for each imaged source; reads deploy/{main,share}/index.html to check every media/ and mediacat/ ...
  - generate.py -> emits out/index_main.html and at lines 797-800 string-replaces the phantom paths media/census_1950_ed3442_sh24.jpg and mediacat/c1950_t.jpg with media/179_1950_Census_Hazel_Hunter_household_ED34-42_shee...
  - verify.py -> reads record/deploy_manifest.json (not record/MANIFEST.json as its docstring says) and fetches the listed media/ paths from both live domains
  - integrity.py -> searches snap/main/media and deploy/main/media (SEARCH_DIRS) for evidence_file images named in coverage ledgers
  - tools/build_work_ledger.py -> lists snap/main/media, greps each filename across record/*.json|md, writes record/work_ledger.json
  - record/sources.json -> names every image under media/ and thumb under mediacat/ that publish.py syncs and that generate.py renders on person cards via persons[].source_ids
  - record/negatives.json:1042,1102 -> cites snap/main/media/306_*.jpg and 307_*.jpg as evidence for negatives even though neither is a registered source
  - Claude outputs/AUDIT_Levi_Hunter_Martha_Walker_2026-09-05.md -> describes Claude outputs/157_*.png and 158_*.png (as crops 'in audit/'), and cites snap/main/media/157,158,159,160,161,163,165,168,177,269,123
  - .claude/hooks/progress-gate.py -> cites Claude outputs/why-i-will-not.md section 7 in its docstring
  - NEXT_SESSION_ARCHIVE/2026-09-05_to_09-11_session-log.md:890 -> corrects a factual claim in Claude outputs/why-i-can-and-wont.md:207-209 (the essay itself is unchanged)
  - RECOVERY_STATE_TRACKER.md:48 -> summarises this subsystem's counts (untracked orchestrator file)
External deps (5):
  - Pillow 12.3.0 in tools/venv (used only by this audit's integrity pass; no project script in this subsystem imports PIL)
  - git (all 769 media images and all 3826 scratch images are tracked; .gitattributes is only '* -text'; no git-lfs)
  - Netlify (deploy target for deploy/main and deploy/share; verify.py fetches from the two live domains)
  - Ancestry.com and FamilySearch (origin of the captures in snap/main/media; DeepZoom tile capture per caption of media/381)
  - Chrome research browser profile at tools/browser-profile/ (not opened; existence noted only)
Reads (11): Claude outputs/*.png (3 files, 65-99 KB each, PNG mode L); Claude outputs/*.md (4 files); deploy/main/media/* (254 files, 323.7 MB) and deploy/share/media/* (254, byte-identical to main); snap/main/media/* (261 files) and snap/main/mediacat/* (215 thumbs); deploy/main/mediacat/* (213) and deploy/share/mediacat/* (213); record/deploy_manifest.json (516 entries, 467 media/mediacat keys) - read-only; record/sources.json (287 sources: 262 with image, 25 image-null familysearch: ids, 256 on_server true) - read-only, lines 1779-1790 quoted; record/negatives.json lines 1042 and 1102 (grep only) - read-only; scratch/INFRASTRUCTURE_DEBTS.md #29-#32; scratch/** image count (3826 png/jpg, 1935.8 MB,...
Writes (1): none - read-only audit. No file created or modified; PIL scripts were fed via stdin heredoc, not written to disk. (Subsystem writers are bootstrap.py, publish.py and the capture scripts, listed under entrypoints.)
Executed: Ran with tools/venv/Scripts/python.exe: (1) 'import PIL' -> PIL 12.3.0. (2) Integrity pass over every git-tracked file under deploy/main/media (254), deploy/share/media (254), snap/main/media (261) = 769 paths: Image.open+verify() then open+load(): 769 OK, 0 corrupt, 0 zero-byte, 0 missing on disk, 0 non-image extensions. Dimensions: min 175x205 (deploy/main/media/087_Jones_gravestone_small_surviving_copy.jpg), max 4716x6556 (330_1860_census_Chinquepin_Davie_NC_p52_Graves_hh391.jpg), widest 8270 px; median 2075x1983 overall, snap/main/media median 2085x1998; 22 of 261 snap images are under 0.4 MP (listed in notes). (3) Cross-check: all 467 media/mediacat keys in record/deploy_manifest.jso...
Raw findings: 2 bugs, 5 slop (pending verification)
Notes: MEASURED STATE (14 Sep): The prior 'collapsed' claim does not hold for this subsystem. Every one of the 769 tracked media images opens, verifies and decodes; deploy/main/media and deploy/share/media are byte-identical (254 files, 323.7 MB each); every path in record/deploy_manifest.json exists on all three trees; every rendered source image and thumb exists in deploy. The four essays cite six commit hashes and three files, all of which resolve. The three PNG crops are legible and match the audit claims they illustrate (age '57 / 2 / 2'; burial 'Salem 3 M. East of Kokomo', '10-20 1917'; typed 'Jammomine Co., Kentucky').  JUDGED DELIBERATE, NOT SLOP: (a) deploy/main/media vs deploy/share/media duplication - publish.py:880-899 enforces byte parity as a gate because they are two Netlify sites; (b) snap/ vs deploy/ duplication - snap is the upstream capture store, deploy is the built output (bootstrap.py [3]/[4]); (c) the 5 fiche finding-aid frames 251-255 sitting in snap but not deploy - they are registered with on_server=null, people=[], not in any source_ids and not in the HTML, i.e. machine finding aids intentionally kept off the site; (d) committing 3826 scratch reader crops (1935.8 MB, 100% tracked, 0 untracked) - INFRASTRUCTURE_DEBTS #32 records banking crops+manifest as explicit-path commits, so it is policy. A planner should still know the cost: .git is 2.3 GB with no LFS (.gitattributes is only '* -text'), and out/_tmp holds another 754 MB / 1381 untracked images with...

### docs-claude-hooks
Purpose: The machine-enforced constitution layer: .claude/settings.json registers ten Python command hooks that (1) snapshot record/ state at SessionStart (session-baseline), warn about armed-state drift (armed-check), re-inject PIN.md after compaction and every 30 min (pin_reinject); (2) deny destructive/out-of-tree Bash and file writes, git add -A, and record/ writes under Z.ai routing (pre-tool-guard, PreToolUse); (3) auto-commit durable paths after every Write/Edit/Bash (checkpoint, PostToolUse); (4) log one line per finished subagent (subagent_log); (5) refuse to let a turn end while pre-commit...
Files read: 23; not read: []
Entrypoints (13):
  - .claude/settings.json: loaded by Claude Code as project settings; every `hooks` entry spawns `python.exe <hook>` (shell-form, Git Bash) with the event JSON on stdin
  - session-baseline.py: SessionStart (all sources), no timeout (default 600 s)
  - armed-check.py: SessionStart (all sources), timeout 60; also `--selftest`
  - pin_reinject.py: SessionStart matcher `compact` (timeout 60) AND UserPromptSubmit (timeout 30); also `--selftest`
  - pre-tool-guard.py: PreToolUse matcher `Bash|Write|Edit|MultiEdit|NotebookEdit`; also `--selftest` (v5 subset only)
  - checkpoint.py: PostToolUse matcher `Bash|Write|Edit|MultiEdit|NotebookEdit`, timeout 180; also `--selftest` (MUTATES real git history, see bugs)
  - subagent_log.py: SubagentStop (all agent types), timeout 30
  - stop-gate.py: Stop, timeout 960
  - progress_gate_v2.py: Stop, timeout 300; also `--selftest`
  - corrections-gate.py: Stop, timeout 60
  - progress-gate.py: NOT registered anywhere (superseded v1; only referenced in v2's REVERT note and session-baseline's docstring)
  - tools/night_run.bat: Windows Task Scheduler task HK-Night at 01:03 (scheduled_tasks.json cron `3 1 * * *`); runs preflight_routing.py, night_owner.py, night_probe.ps1, then `claude -p ... --max-turns 200 --permission-...
  - tools/night_probe.ps1: invoked by night_run.bat line 90 via `powershell -NoProfile -ExecutionPolicy Bypass -File ... -ProbeLog <p> -AllowTools <list>`; runs `claude -p <prompt> --model opus --max-turns 4 --permission-...
Internal deps (14):
  - .claude/settings.json -> executes .claude/hooks/session-baseline.py, armed-check.py, pin_reinject.py, pre-tool-guard.py, checkpoint.py, subagent_log.py, stop-gate.py, progress_gate_v2.py, corrections-gate.py
  - session-baseline.py -> reads record/persons.json, record/negatives.json, record/identities.json, record/routes_log.jsonl; runs git rev-parse/status; writes .claude/session-state/<sid>.json (+ 7-day sweep of *.json the...
  - progress_gate_v2.py -> reads-output-of session-baseline.py (.claude/session-state/<sid>.json); reads record/queue_ledger.json (written by tools/queue_ledger.py); reads .claude/session-reports/<sid>.txt (written by `to...
  - progress-gate.py (v1, dead) -> reads-output-of session-baseline.py; executes tools/night_owner.py; reads record/persons.json, negatives.json, identities.json
  - pin_reinject.py -> reads .claude/PIN.md; reads/writes .claude/session-state/pin_state.json; deletes stale .claude/BREAK_GLASS; appends .claude/session-state/breakglass_log.jsonl
  - armed-check.py -> reads .claude/scheduled_tasks.json, ~/.claude/settings.json (env.ANTHROPIC_BASE_URL); writes .claude/session-state/routing-<sid>.txt; runs git log origin/main..HEAD, powercfg /q
  - pre-tool-guard.py -> reads ~/.claude/settings.json (routing) and env ANTHROPIC_BASE_URL; tested by tools/launch_guard_selftest.py ONLY for the separate global guard (tools/launch_guard.patched.py / ~/.claude/hooks/lau...
  - checkpoint.py -> runs git status/add/diff/commit/push; reads/writes .claude/session-state/checkpoint_state.json, push_state.json; commits scratch/subagent_log.jsonl written by subagent_log.py (23 of the last 200 commi...
  - subagent_log.py -> appends scratch/subagent_log.jsonl
  - corrections-gate.py -> reads ~/.claude/projects/**/<sid>.jsonl (transcript_path hint first); reads mtime of NEXT_SESSION.md
  - stop-gate.py -> reads .pre-commit-config.yaml; executes .claude/venv/Scripts/python.exe -m pre_commit run --files ...; runs git diff --name-only -z HEAD
  - tools/night_run.bat -> executes tools/preflight_routing.py, tools/night_owner.py, tools/night_probe.ps1, claude (-p); writes scratch/night/night_<date>.log, shift_<date>.log, BLOCKERS.txt; git add record, scratch/{tk_...
  - tools/night_probe.ps1 -> executes claude (-p); writes <ProbeLog>, <ProbeLog>.err, <ProbeLog>.timeout; its stdout is read by night_run.bat line 92 (findstr QUIET/ACTIVE)
  - claude -p session (night shift) -> fires all of the above hooks (docs: `Without --bare, a -p session runs the hooks in a project's .claude/settings.json`)
External deps (8):
  - Claude Code CLI 2.1.270 (npm shim C:\Users\derek\AppData\Roaming\npm\claude.cmd -> node_modules\@anthropic-ai\claude-code\bin\claude.exe, native binary, 227 MB)
  - Python 3.10 at C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe (hardcoded in settings.json and night_run.bat)
  - .claude/venv (pre-commit 4.6.2, ruff, pyflakes)
  - git (origin https://github.com/derekluxe-coder/hunter-knotts.git)
  - pre-commit framework + github.com/pre-commit/pre-commit-hooks v6.0.0
  - Windows: powershell 5.1.26100, powercfg, Task Scheduler, cmd.exe
  - Docs consulted: https://code.claude.com/docs/en/hooks, /hooks-guide, /cli-reference, /settings, /permissions, /headless, /env-vars
  - ~/.claude/settings.json (routing check) and ~/.claude/projects/** (transcripts)
Reads (11): record/persons.json, record/negatives.json, record/identities.json, record/routes_log.jsonl, record/queue_ledger.json (hooks, read-only); .claude/session-state/<sid>.json, pin_state.json, checkpoint_state.json, push_state.json; .claude/session-reports/<sid>.txt; .claude/BREAK_GLASS; .claude/PIN.md; .claude/scheduled_tasks.json; ~/.claude/settings.json; ~/.claude/projects/**/<session_id>.jsonl; .pre-commit-config.yaml; scratch/night/probe_<date>.log (findstr by the bat); env: ANTHROPIC_BASE_URL, PYTHONUTF8, CLAUDE_CODE_STOP_HOOK_BLOCK_CAP
Writes (7): .claude/session-state/<sid>.json, .<sid>.tmp, routing-<sid>.txt, pin_state.json(+.tmp), checkpoint_state.json(+.tmp), push_state.json, breakglass_log.jsonl; .claude/session-reports/ (mkdir only); .claude/BREAK_GLASS (deleted by pin_reinject when stale and by progress_gate_v2 when consumed); scratch/subagent_log.jsonl; git index/HEAD/origin (checkpoint.py commits+pushes; night_run.bat commits+pushes); scratch/night/night_<date>.log, shift_<date>.log, probe_<date>.log(.err/.timeout), BLOCKERS.txt; scratch/tk_results/.checkpoint_selftest (checkpoint --selftest fixture, plus two real commits)
Executed: Ran (all read-only or temp-dir only): `armed-check.py --selftest` ALL 5 PASS; `pin_reinject.py --selftest` PIN SELFTEST PASS (5/5); `progress_gate_v2.py --selftest` V2 SELFTEST PASS (4/4, one of which is a hollow always-True); `pre-tool-guard.py --selftest` V5 SELFTEST PASS (19/19). pyflakes on .claude/hooks: 2 findings (armed-check.py:20 unused `glob`; progress-gate.py:147 f-string without placeholders). ruff --select F,E9,B,W6: 3 findings (same two + progress_gate_v2.py:125 B904). `claude --version` = 2.1.270; `claude --help` usage line = `claude [options] [command] [prompt]` (single positional prompt). `where claude` = npm\claude (sh shim) and npm\claude.cmd; claude.cmd calls bin\claud...
Raw findings: 15 bugs, 13 slop (pending verification)
Notes: DOC VALIDATION (each item: verdict + quote). (a) Event names SessionStart/UserPromptSubmit/PreToolUse/PostToolUse/SubagentStop/Stop: CONFIRMED (hooks reference event table). SessionStart matcher `compact`: CONFIRMED — `SessionStart | how the session started | startup, resume, clear, compact, fork`. PreToolUse/PostToolUse matcher `Bash|Write|Edit|MultiEdit|NotebookEdit`: CONFIRMED as an exact-name list, not regex — `Only letters, digits, _, -, spaces, ',', and '|' -> Exact string, or list of exact strings separated by | or ,`; MultiEdit is `the legacy MultiEdit tool` per the permissions page (harmless). UserPromptSubmit and Stop without matcher: CONFIRMED — `UserPromptSubmit, ..., Stop ... no matcher support, always fires`. SubagentStop matcher omitted = all agent types: CONFIRMED. `timeout` values are seconds: CONFIRMED (`timeout | Seconds before canceling ... Defaults: 600 for command`; UserPromptSubmit default lowered to 30, which the explicit 30 matches). (b) pre-tool-guard's `hookSpecificOutput.permissionDecision: deny` + exit 0: CONFIRMED (`permissionDecision belongs inside hookSpecificOutput`; `Deprecated: decision: approve/block ... Use permissionDecision`). Stop gates' `{"decision":"block","reason":...}`: CONFIRMED (`Set decision to "block" to prevent Claude from stopping`). pin_reinject's plain-text stdout on SessionStart/UserPromptSubmit: CONFIRMED (`For UserPromptSubmit, UserPromptExpansion, SessionStart, and PostModelSwitch hooks, Claude Code adds stdout it tre...

### docs-transkribus-netlify
Purpose: Two external-service edges of the pipeline. (1) Transkribus HTR: scratch/tk_pipeline.py is the shared library (auth: legacy JSESSIONID login with Bearer fallback; S3 presigned upload; POST /uploads/s3 doc registration with recognitionStartParameters; fulldoc poll; PAGE-XML line extraction; read/skip audit logs). tools/tk_broker.py is the mandated async front-end (journal scratch/tk_jobs.jsonl, credit cap, collect, orphan reconcile). tools/reading_server.py exposes kws_search / crop_region / transkribus_read / page_witnesses etc. as a FastMCP stdio server. scratch/tk_read.py is an earlier, u...
Files read: 13; not read: []
Entrypoints (5):
  - tools/tk_broker.py — CLI: python tools/tk_broker.py {submit <image> [--model N] [--title T] | status | collect | reconcile}; no arg = status; unknown arg prints __doc__ and returns 2. Mandated Transkribus path per NEX...
  - tools/reading_server.py — FastMCP stdio server (mcp.run() under __main__), registered in ~/.zcode/cli/config.json as mcp.servers.reading-server and launched with tools/venv/Scripts/python.exe; tools: health_check, kws...
  - netlify.py — CLI: python netlify.py <tree> <main|share> [--dry-run]; invoked by publish.py:1147-1148 `run_quiet([PY, "netlify.py", f"{DEPLOY}/main", "main"])` and the share twin; exit code drives publish.py's HALF-DEP...
  - scratch/tk_pipeline.py — library imported by tk_broker.py, reading_server.py, scratch/german_batch*.py (x9), scratch/tk_bband.py, scratch/tk_kws_brunner.py; also CLI `python tk_pipeline.py <image.jpg> [out.txt]` (sync...
  - scratch/tk_read.py — CLI `python tk_read.py pages.json [--check]`; zero callers anywhere in the repo (only mention is RECOVERY_STATE_TRACKER.md:131 as a historical sync path). Uses a different API (processing/v1) and ...
Internal deps (14):
  - tools/tk_broker.py -> imports scratch/tk_pipeline.py (sys.path insert ROOT/scratch; uses _req, auth_headers, API, COLID, MODEL, UA)
  - tools/tk_broker.py -> imports scratch/prep_de/mint_token.py lazily in _remint() (line 224-226; reconcile path only)
  - tools/tk_broker.py -> reads/rewrites scratch/tk_jobs.jsonl (via scratch/tk_jobs.tmp + os.replace); writes scratch/tk_results/<stem>.txt and <stem>.page.xml
  - tools/reading_server.py -> imports scratch/tk_pipeline.py (token, COLID in kws_search; read_image, MODEL, KURRENT_SPEC, EARLY_KURRENT in transkribus_read)
  - tools/reading_server.py -> imports tools/preprocess.py (pp.apply), tools/browser_worker.py (bw.*), tools/login_recipes.py (ensure_logged_in) — all exist
  - tools/reading_server.py -> reads scratch/tk_results/*.page.xml (page_witnesses); writes scratch/tk_results/<title>.txt/.page.xml (transkribus_read), scratch/mcp_crops/*.jpg + manifest.jsonl
  - scratch/tk_pipeline.py -> reads ~/.zcode/tk_tokens.json, ~/.zcode/tk_session.json, ~/.zcode/cli/config.json (creds); writes tk_tokens.json (atomic), tk_session.json (non-atomic); appends scratch/read_log.jsonl and scr...
  - no_guess_audit.py (run by publish.py) -> reads scratch/read_log.jsonl + scratch/skip_log.jsonl produced by scratch/tk_pipeline.py (NOT by tk_broker.py)
  - scratch/prep_de/mint_token.py -> reads ~/.zcode/cli/config.json; writes ~/.zcode/tk_tokens.json non-atomically (json.dump(rec, open(TOKPATH,'w')))
  - publish.py:1147-1148 -> executes netlify.py twice (deploy/main, deploy/share); publish.py:1150-1160 -> reads its exit codes for the HALF-DEPLOY alarm; then verify_live()
  - netlify.py -> walks deploy/main or deploy/share tree (built by publish.py); identical copies shipped as deploy/main/record/netlify.py and deploy/share/record/netlify.py, hashed in record/.tool_hashes.json (deliberate ...
  - tools/close_print.py:78 -> lists netlify.py among hashed/tracked root tools
  - scratch/tk_kws_brunner.py, scratch/tk_bband.py, scratch/german_batch*.py -> import scratch/tk_pipeline.py (sync read_image / auth_headers)
  - scratch/prep_de/check_jobs.py, wait_pull.py, pull_0017.py -> independent re-implementations of fulldoc GET + PAGE-XML parse + Bearer header (no import of tk_pipeline)
External deps (8):
  - Transkribus legacy REST: https://transkribus.eu/TrpServer/rest (auth/login, uploads/s3, collections/{col}/list, collections/{col}/{doc}/fulldoc, search/fulltext) — help.transkribus.org/transkribus-legacy-api: 'a legac...
  - Transkribus upload presign: https://api-upload.transkribus.org/s3/params (UNDOCUMENTED; reverse-engineered from web app) + the returned S3 POST URL
  - Keycloak: https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token (docs: client_id transkribus-api-client; tk_pipeline.py uses transkribus-webui-app for refresh — MISMATCH)
  - Transkribus IIIF: https://files.transkribus.eu/iiif/2/{id}/{x},{y},{w},{h}/full/0/default.jpg (UNDOCUMENTED; unauthenticated; works per 227 KB crop manifest)
  - Transkribus Metagrapho (tk_read.py only): https://transkribus.eu/processing/v1 (docs show only processing/v2 — MISMATCH); POST /processes body {config:{modelId},image:{imageUrl}} CONFIRMED; GET /processes/{id}, /alto ...
  - Netlify REST: https://api.netlify.com/api/v1 — Bearer auth CONFIRMED; GET /sites?filter=all CONFIRMED (open-api enum all/owner/guest); POST /sites/{id}/deploys with {files:{path:sha1}} CONFIRMED, 'required' = 'a list ...
  - Python: Pillow (PIL), fastmcp 4.0.2, numpy 2.2.6, opencv (cv2 5.0.0) — all import OK in tools/venv; winreg (tk_read.py, Windows only); stdlib urllib/json/xml.etree/hashlib
  - Env vars: NETLIFY_AUTH_TOKEN | HK_NETLIFY_TOKEN, HK_NETLIFY_SITE_ID_MAIN/SHARE, TK_CREDIT_CAP, TRANSKRIBUS_USERNAME/PASSWORD (tk_read.py only), USERPROFILE
Reads (7): scratch/tk_jobs.jsonl (broker journal; 24 rows, 5200 B, git-tracked); scratch/tk_results/*.page.xml (page_witnesses; 908 files / 526 stems, 382 page.xml); scratch/mcp_crops/manifest.jsonl (health_check count; 227 KB); ~/.zcode/tk_tokens.json (2519 B, exists), ~/.zcode/tk_session.json (68 B, exists), ~/.zcode/cli/config.json (842 B, exists; holds TRANSKRIBUS_USER/PASSWORD — contents not read); deploy/main and deploy/share trees (netlify.py os.walk); input page images (scratch/matricula/*.jpg, scratch/calibration/*.jpg); HKCU\Environment registry (tk_read.py credentials fallback)
Writes (7): scratch/tk_jobs.jsonl via scratch/tk_jobs.tmp + os.replace (tk_broker); scratch/tk_results/<stem>.txt, <stem>.page.xml (tk_broker.collect_doc, reading_server.transkribus_read, tk_pipeline __main__), <name>.alto.xml (tk_read); scratch/read_log.jsonl, scratch/skip_log.jsonl (tk_pipeline only; NOT tk_broker); scratch/mcp_crops/crop_<stamp>.jpg, eye_test_line.jpg, manifest.jsonl (reading_server); <source>__<label>.jpg preprocessing variants beside the source (reading_server.preprocess_image); ~/.zcode/tk_tokens.json (tk_pipeline.token atomic; mint_token.mint NON-atomic), ~/.zcode/tk_session.json (tk_pipeline.login NON-atomic); Netlify deploys on sites dmhtree.netlify.app / dmhtree-share.netli...
Executed: Ran read-only: `python tools/tk_broker.py --help` -> prints __doc__, rc 0 (unknown-arg path). `python tools/tk_broker.py status` -> "24 job(s): 24 collected, 0 open; 24 credits in last 24h (cap 60)", rc 0, no network. `python netlify.py` and `python scratch/tk_read.py` with no args -> print docstring, rc 0. Import-smoke of reading_server in tools/venv (no mcp.run) -> OK; fastmcp 4.0.2, PIL 12.3.0, numpy 2.2.6, cv2 5.0.0. ruff on the five files: 60 findings (BLE001/S110 blind excepts, SIM115 unclosed opens, RUF059 unused unpacks, DTZ005, UP031; F401 unused `io` in reading_server.py:26; F841 unused `ns` in tk_read.py:109). pyflakes: only those two. No Transkribus/Netlify network call was ma...
Raw findings: 13 bugs, 19 slop (pending verification)
Notes: DOC-VALIDATION SUMMARY (for the planner). Transkribus legacy REST: /auth/login (user, pw, otp) CONFIRMED in WADL; /uploads/s3?collId= with JSON documentUploadDescriptor CONFIRMED in WADL (body field names md/pageList/recognitionStartParameters UNDOCUMENTED — XSD1 returned HTTP 401, XSD0 is only XLink); /collections/{col}/list and /collections/{col}/{doc}/fulldoc CONFIRMED on the help page; /search/fulltext params query/start/rows CONFIRMED, `collId` MISMATCH (not in WADL; see low bug); transcript `url` fetch and api-upload.transkribus.org presign UNDOCUMENTED (reverse-engineered, working in practice); OAuth client_id: docs say transkribus-api-client — mint_token.py CONFIRMED, tk_pipeline.py refresh (transkribus-webui-app) MISMATCH (high bug). The transcript-metadata field the code reads as `state` (tk_broker.doc_state, check_jobs.py) could not be verified against the XSD (401); TrpTranscriptMetadata is believed to use `status` — the code never branches on it, so the only effect is an uninformative 'state=None' in collect notes. Infra debt #25 'legacy endpoint availability probe' can be answered from docs: the legacy TrpServer API is 'a legacy system ... remains functional, we do not provide support for this API' and 'In 2026, we will gradually introduce new, modern APIs to replace this legacy system' — no shutdown date published; the WADL is still served live today. Debt #38 (processing/v2) is consistent with tk_read.py being obsolete (it targets v1; docs list only v2). Ne...


