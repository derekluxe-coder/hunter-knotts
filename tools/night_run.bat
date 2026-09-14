@echo off
rem night_run.bat - the unattended night shift (reliability build)
rem REVERT: Unregister-ScheduledTask -TaskName "HK-Night" -Confirm:$false
rem
rem Task Scheduler wakes the laptop at the trigger time and runs ONE bounded
rem headless record session. Whatever happens (cap death, API stall, crash),
rem the WIP block at the end banks uncommitted durable files to git, so no
rem morning ever starts from lost work. Log: scratch\night\night_YYYY-MM-DD.log
rem
rem 12 Sep 2026 - WHY THE PADDING BLOCK BELOW EXISTS. cmd.exe resumes a batch
rem file by BYTE OFFSET after each command returns. If the session this file
rem launches edits this file, the running copy resumes at a stale offset and
rem executes the middle of a line. The 12 Sep repair had to be made from
rem inside such a session, whose resume point was byte 1952. The prose block
rem that follows is deliberate padding that keeps that offset inside a plain
rem comment, so the running copy errors on one harmless fragment and then
rem continues cleanly into the preflight. Prefer editing this file from an
rem attended session; if you must edit it from the night session, measure the
rem resume point first and pad to it again.
rem
rem PADDING BLOCK - plain prose only, no redirection or escape characters, so
rem that a fragment of any one of these lines is safe for cmd to attempt as a
rem command. It will print a not recognized error into the night log and the
rem run will carry on. That is the intended behaviour and not a fault. Keep
rem these lines free of angle brackets, pipes, ampersands and percent signs.
rem The block is sized so the stale resume point lands here rather than in a
rem line that matters, such as the allowlist or the shift itself. It also has
rem to sit ahead of setlocal and of the variable definitions, because a copy
rem that resumes after those lines would run the rest of the file with no
rem repo path, no python path and no log path, and would silently skip the
rem commit and push at the end. Padding is cheap. A night banked to nowhere
rem is not. Measure with grep dash a b o and count the bytes before setlocal
rem whenever this file is edited from inside a running shift, and keep that
rem number comfortably above the resume offset recorded in the note above.

setlocal
set "PY=C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe"
set "REPO=C:\Users\derek\hunter-knotts"
set "NIGHTDIR=%REPO%\scratch\night"
if not exist "%NIGHTDIR%" mkdir "%NIGHTDIR%"
set "TODAY=%DATE:/=-%"
set "LOG=%NIGHTDIR%\night_%TODAY%.log"
set PYTHONUTF8=1

echo [%TIME%] night_run start >> "%LOG%"

rem keep the display awake for the run, release at exit.
rem NOTE 12 Sep: this needs an ELEVATED prompt; unelevated it prints
rem "requires administrator privileges" and does nothing. Non-fatal (the task
rem trigger is WakeToRun), left in place for when the task runs elevated.
powercfg /requestsoverride PROCESS cmd.exe DISPLAY SYSTEM AWAYMODE >> "%LOG%" 2>&1

rem 1. routing preflight: a Z.ai-routed night would register garbage
"%PY%" "%REPO%\tools\preflight_routing.py" >> "%LOG%" 2>&1
if errorlevel 1 (
    echo [%TIME%] PREFLIGHT FAILED - non-Anthropic routing. Record work aborted. >> "%LOG%"
    goto :commit_and_exit
)

rem 2. one-writer rule: stand down if another session owns the record
"%PY%" "%REPO%\tools\night_owner.py" >> "%LOG%" 2>&1
if errorlevel 1 (
    echo [%TIME%] night_owner ACTIVE - another session owns the record. Standing down. >> "%LOG%"
    goto :commit_and_exit
)

rem 14 Sep: announce the shift to night_owner.py (scheduler-collision fix);
rem our own children inherit HK_NIGHT_SHIFT=1 and ignore this marker.
if not exist "%REPO%\out" mkdir "%REPO%\out"
echo %DATE% %TIME% night shift pid-less marker > "%REPO%\out\night_running.marker"
set HK_NIGHT_SHIFT=1

rem THE PERMISSION ALLOWLIST FOR THE HEADLESS SHIFT. Without it the run is a
rem no-op: -p --permission-mode acceptEdits auto-DENIES every Bash call (edits
rem are the only tool that works), so on 12 Sep every "python tools\*.py" came
rem back "This command requires approval" and the shift could not read the
rem queue, the owner or the engine. acceptEdits is KEPT so pre-tool-guard v5
rem still screens each call; only the project's own tools and read-only git
rem are pre-approved here.
set "HKTOOLS=Bash(python tools/:*),Bash(python tools\:*),Bash(python publish.py:*),Bash(python scratch/:*),Bash(python scratch\:*),Bash(python -c:*),Bash(python -m:*),Bash(tools/venv/Scripts/python.exe:*),Bash(tools\venv\Scripts\python.exe:*),Bash(git status:*),Bash(git log:*),Bash(git diff:*),Bash(git show:*),Bash(git rev-parse:*)"
if not defined HKTOOLS goto :no_allowlist
cd /d "%REPO%"

rem 2b. PERMISSION PROBE: prove the shift can actually run a tool before
rem spending a 200-turn session finding out that it cannot. Costs ~3 turns.
rem The check is POSITIVE - it demands night_owner's own verdict back, because
rem the absence of a denial would also be true of an unknown CLI flag or a
rem launch that crashed before it ran anything.
set "PROBE=%NIGHTDIR%\probe_%TODAY%.log"
rem 14 Sep fix (22.12(4) debt): the probe runs in an ISOLATED hidden process
rem with a hard timeout. On 13 Sep the quota-killed claude took the console
rem down with it, so the failure echos and BLOCKERS.txt below never ran and
rem the probe failure was silent. The wrapper always returns, so this bat
rem always reaches the findstr verdict and the end-of-run bank and log lines.
echo [%TIME%] permission probe launching (isolated, 300s cap) >> "%LOG%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%REPO%\tools\night_probe.ps1" -ProbeLog "%PROBE%" -AllowTools "%HKTOOLS%" >> "%LOG%" 2>&1
echo [%TIME%] permission probe exited rc=%ERRORLEVEL% >> "%LOG%"
findstr /c:"QUIET" /c:"ACTIVE" "%PROBE%" >nul
if errorlevel 1 (
    echo [%TIME%] PERMISSION PROBE FAILED - headless session cannot run tools. Shift skipped. >> "%LOG%"
    echo %DATE% %TIME% headless tool execution broken - see %PROBE% >> "%NIGHTDIR%\BLOCKERS.txt"
    type "%PROBE%" >> "%LOG%"
    goto :commit_and_exit
)
echo [%TIME%] permission probe OK - tools execute headless >> "%LOG%"

rem 3. the bounded shift itself (hooks fire in -p mode). Its stream goes to a
rem SEPARATE file first: the denial check below must read THIS run's output,
rem not the whole day's log - on 12 Sep the log already held a thousand
rem "requires approval" lines from the broken run, which would make the check
rem cry wolf on every later run that day.
set "SHIFTLOG=%NIGHTDIR%\shift_%TODAY%.log"
claude -p "Night shift. Read NEXT_SESSION.md and follow it exactly: run the growth queue standing dig first, work slots until done or turns exhausted. Register readings only through the reading engine. Commit each record change with an ASCII path-shaped subject. Do not deploy. Do not ask questions." --model opus --max-turns 200 --permission-mode acceptEdits --allowed-tools "%HKTOOLS%" --output-format stream-json --verbose > "%SHIFTLOG%" 2>&1
echo [%TIME%] claude -p exited rc=%ERRORLEVEL% >> "%LOG%"
echo [%TIME%] shift stream is in %SHIFTLOG% >> "%LOG%"
findstr /c:"requires approval" "%SHIFTLOG%" >nul
if not errorlevel 1 (
    echo [%TIME%] WARNING - a tool call was denied this run; the allowlist is incomplete. >> "%LOG%"
    echo %DATE% %TIME% partial permission denial in the main run - grep the night log >> "%NIGHTDIR%\BLOCKERS.txt"
)
goto :commit_and_exit

:no_allowlist
echo [%TIME%] HKTOOLS unset - refusing to start a shift with an empty allowlist. >> "%LOG%"

:commit_and_exit
rem 4. WIP bank: explicit paths only (never -A); failures logged, never fatal
git -C "%REPO%" add record >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\tk_results >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\mcp_crops >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\matricula >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\prep_de >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\night >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\INFRASTRUCTURE_DEBTS.md >> "%LOG%" 2>&1
rem the shift's own operating files: a session that can only repair the
rem harness still has to land the repair (12 Sep: that was the whole output of
rem the night and the old path list would have left it uncommitted)
git -C "%REPO%" add tools >> "%LOG%" 2>&1
git -C "%REPO%" add CLAUDE.md >> "%LOG%" 2>&1
git -C "%REPO%" add .claude\hooks >> "%LOG%" 2>&1
git -C "%REPO%" add .claude\settings.json >> "%LOG%" 2>&1
git -C "%REPO%" add NEXT_SESSION.md >> "%LOG%" 2>&1
git -C "%REPO%" add NEXT_SESSION_ARCHIVE >> "%LOG%" 2>&1
git -C "%REPO%" diff --cached --quiet HEAD
if errorlevel 1 git -C "%REPO%" commit -m "night run WIP checkpoint (record, harness, night artifacts)" >> "%LOG%" 2>&1
git -C "%REPO%" push origin main >> "%LOG%" 2>&1

if exist "%REPO%\out\night_running.marker" del /q "%REPO%\out\night_running.marker"
powercfg /requestsoverride PROCESS cmd.exe >> "%LOG%" 2>&1
echo [%TIME%] night_run end >> "%LOG%"
endlocal
