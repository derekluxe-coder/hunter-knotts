$p = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*claude-cod[e]*' -and $_.Name -notlike '*powershell*' })
Write-Output ("COUNT=" + $p.Count)
$p | ForEach-Object { Write-Output ("{0} {1} {2}" -f $_.ProcessId, $_.Name, ($_.CommandLine.Substring(0, [Math]::Min(160, $_.CommandLine.Length)))) }
