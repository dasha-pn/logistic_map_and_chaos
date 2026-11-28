$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$pidFile = Join-Path $root '.run\servers.json'
if (-not (Test-Path $pidFile)) {
    Write-Host 'No recorded app servers to stop.'
    exit 0
}
$processes = Get-Content $pidFile -Raw | ConvertFrom-Json
foreach ($processId in @($processes.backendPid, $processes.frontendPid)) {
    if ($processId -and (Get-Process -Id $processId -ErrorAction SilentlyContinue)) {
        & taskkill.exe /PID $processId /T /F | Out-Null
        Write-Host "Stopped process tree $processId"
    }
}
Remove-Item $pidFile -Force
Write-Host 'Stopped servers started by start.bat.'
