# night_probe.ps1 - isolated, time-boxed wrapper for the HK-Night permission
# probe (built 14 Sep infra session, closes the 22.12(4) logging debt).
#
# WHY THIS EXISTS: on 13 Sep 01:03 the probe's claude -p hit the weekly-limit
# quota, and the night bat DIED at that line - no "PERMISSION PROBE FAILED",
# no BLOCKERS.txt, no "night_run end". A child exiting abnormally took the
# batch's console with it, so nothing after the call ever ran. Running the
# probe in a SEPARATE hidden process guarantees the parent bat survives to
# log the verdict; the timeout guarantees a hung probe cannot block the
# shift forever.
#
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File night_probe.ps1
#        -ProbeLog <path> -AllowTools "<allowlist>" [-TimeoutSec 300]
# Exit code: the child claude's exit code, or 124 on timeout, or 125 on a
# launch failure. Output streams go to the probe log/err files, not stdout.

param(
    [Parameter(Mandatory = $true)] [string] $ProbeLog,
    [Parameter(Mandatory = $true)] [string] $AllowTools,
    [int] $TimeoutSec = 300
)

$ErrorActionPreference = 'Stop'
$prompt = 'Run this one command and reply with its first line only: python tools\night_owner.py'

Remove-Item -LiteralPath $ProbeLog -ErrorAction SilentlyContinue
$probeErr = "$ProbeLog.err"

# 14 Sep: 'claude' on PATH resolves to the extensionless npm sh shim, which
# CreateProcess cannot run (rc 125 every night). Resolve the real launcher:
# claude.cmd wraps node_modules/@anthropic-ai/claude-code/bin/claude.exe.
$cmdShim = Get-Command 'claude.cmd' -ErrorAction SilentlyContinue
$exe = $null
if ($cmdShim) {
    $cand = Join-Path (Split-Path -Parent $cmdShim.Source) 'node_modules/@anthropic-ai/claude-code/bin/claude.exe'
    if (Test-Path -LiteralPath $cand) { $exe = $cand }
}
if (-not $exe) {
    $exeCmd = Get-Command 'claude.exe' -ErrorAction SilentlyContinue
    if ($exeCmd) { $exe = $exeCmd.Source }
}
if (-not $exe) {
    "LAUNCH FAILED: no claude.exe found (claude.cmd shim or PATH)" | Out-File -LiteralPath $ProbeLog -Encoding utf8
    exit 125
}

# Windows PowerShell 5.1 joins -ArgumentList with spaces and never quotes, so
# every element that contains whitespace or quotes must be pre-quoted.
function Q([string] $s) {
    if ($s -match '[\s"]') { return '"' + ($s -replace '"', '\"') + '"' }
    return $s
}
$argv = @('-p', (Q $prompt),
          '--model', 'opus',
          '--max-turns', '4',
          '--permission-mode', 'acceptEdits',
          '--allowed-tools', (Q $AllowTools))

try {
    $p = Start-Process -FilePath $exe `
        -ArgumentList $argv `
        -RedirectStandardOutput $ProbeLog `
        -RedirectStandardError $probeErr `
        -WindowStyle Hidden -PassThru
} catch {
    "LAUNCH FAILED: $($_.Exception.Message)" | Out-File -LiteralPath $ProbeLog -Encoding utf8
    exit 125
}

if (-not $p.WaitForExit($TimeoutSec * 1000)) {
    try { $p.Kill() } catch { }
    try { $p.WaitForExit() } catch { }
    # The note goes to a SIDECAR file: both redirected logs can still be held
    # by an orphaned grandchild for a while after the kill, and the note must
    # land somewhere findstr-visible no matter what. A probe log containing
    # neither QUIET nor ACTIVE reads as a failure to the night bat either way.
    $note = "PROBE TIMEOUT after $TimeoutSec s - claude hung; killed."
    try { $note | Out-File -LiteralPath "$ProbeLog.timeout" -Encoding utf8 } catch { }
    exit 124
}

exit $p.ExitCode
