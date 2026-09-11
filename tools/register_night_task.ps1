# register_night_task.ps1 - install the HK-Night scheduled task (run ONCE)
# REVERT: Unregister-ScheduledTask -TaskName "HK-Night" -Confirm:$false
#
# Registers a daily 01:03 task that wakes the laptop (if asleep) and runs
# tools\night_run.bat headless. Usually works non-elevated for the current
# user; if registration is denied, re-run from an elevated PowerShell.

$ErrorActionPreference = "Stop"
$action  = New-ScheduledTaskAction -Execute "C:\Users\derek\hunter-knotts\tools\night_run.bat"
$trigger = New-ScheduledTaskTrigger -Daily -At 1:03am
$set     = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable `
            -ExecutionTimeLimit (New-TimeSpan -Hours 8) `
            -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10)
Register-ScheduledTask -TaskName "HK-Night" -Action $action -Trigger $trigger `
    -Settings $set -Description "Hunter-Knotts night shift: wake, preflight, one bounded headless record run, WIP-commit on exit" -Force

# allow wake timers on AC (WakeToRun is ignored otherwise)
powercfg /SETACVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /SETDCVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /SETACTIVE SCHEME_CURRENT

Write-Host ""
Write-Host "HK-Night registered. Next run:" (Get-ScheduledTaskInfo -TaskName "HK-Night").NextRunTime
