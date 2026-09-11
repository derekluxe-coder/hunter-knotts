@echo off
rem night_run.bat - the unattended night shift (reliability build)
rem REVERT: Unregister-ScheduledTask -TaskName "HK-Night" -Confirm:$false
rem
rem Task Scheduler wakes the laptop at the trigger time and runs ONE bounded
rem headless record session. Whatever happens (cap death, API stall, crash),
rem the WIP block at the end banks uncommitted durable files to git, so no
rem morning ever starts from lost work. Log: scratch\night\night_YYYY-MM-DD.log

setlocal
set "PY=C:\Users\derek\AppData\Local\Programs\Python\Python310\python.exe"
set "REPO=C:\Users\derek\hunter-knotts"
set "NIGHTDIR=%REPO%\scratch\night"
if not exist "%NIGHTDIR%" mkdir "%NIGHTDIR%"
set "TODAY=%DATE:/=-%"
set "LOG=%NIGHTDIR%\night_%TODAY%.log"
set PYTHONUTF8=1

echo [%TIME%] night_run start >> "%LOG%"

rem keep the display awake for the run, release at exit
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

rem 3. the bounded shift itself (hooks fire in -p mode)
cd /d "%REPO%"
claude -p "Night shift. Read NEXT_SESSION.md and follow it exactly: run the growth queue standing dig first, work slots until done or turns exhausted. Register readings only through the reading engine. Commit each record change with an ASCII path-shaped subject. Do not deploy. Do not ask questions." --model opus --max-turns 200 --permission-mode acceptEdits --output-format stream-json --verbose >> "%LOG%" 2>&1
echo [%TIME%] claude -p exited rc=%ERRORLEVEL% >> "%LOG%"

:commit_and_exit
rem 4. WIP bank: explicit paths only (never -A); failures logged, never fatal
git -C "%REPO%" add record >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\tk_results >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\mcp_crops\manifest.jsonl >> "%LOG%" 2>&1
git -C "%REPO%" add scratch\prep_de >> "%LOG%" 2>&1
git -C "%REPO%" diff --cached --quiet HEAD
if errorlevel 1 git -C "%REPO%" commit -m "night run WIP checkpoint" >> "%LOG%" 2>&1
git -C "%REPO%" push origin main >> "%LOG%" 2>&1

powercfg /requestsoverride PROCESS cmd.exe >> "%LOG%" 2>&1
echo [%TIME%] night_run end >> "%LOG%"
endlocal
