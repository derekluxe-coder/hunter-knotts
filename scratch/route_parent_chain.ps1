# Walk the parent process chain from this process upward, 5 levels.
# Token-safe: redacts anything that looks like a credential in command lines.
$p = (Get-CimInstance Win32_Process -Filter ("ProcessId=" + $PID)).ParentProcessId
for ($i = 0; $i -lt 5 -and $p; $i++) {
  $proc = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $p)
  if (-not $proc) { break }
  $cl = $proc.CommandLine
  if ($cl) {
    $cl = $cl -replace '(?i)(TOKEN=)\S+', '$1<redacted>'
    $cl = $cl -replace '\b(sk|idr|ant)[A-Za-z0-9_.\-]{12,}', '<redacted>'
  }
  Write-Output ("{0}  {1}  {2}" -f $proc.ProcessId, $proc.Name, $cl)
  $p = $proc.ParentProcessId
}
