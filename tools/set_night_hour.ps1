# set_night_hour.ps1 - change the HK-Night trigger in one command (run once)
#   powershell -File tools\set_night_hour.ps1 -Hour 4 -Minute 7
# REVERT: re-run with the previous hour, or Unregister-ScheduledTask and
#         re-run tools\register_night_task.ps1
param([int]$Hour = 4, [int]$Minute = 7)
$ErrorActionPreference = "Stop"
$task = Get-ScheduledTask -TaskName "HK-Night"
$task.Triggers[0].StartBoundary = (Get-Date -Hour $Hour -Minute $Minute -Second 0 -Format "yyyy-MM-dd'T'HH:mm:ss")
Set-ScheduledTask -InputObject $task | Out-Null
Write-Host "HK-Night now fires daily at $Hour`:$Minute.ToString('00'). Next run:" (Get-ScheduledTaskInfo -TaskName "HK-Night").NextRunTime
