# Start the logistic-map backend and frontend only after both are ready.
# Compatible with Windows PowerShell 5.1.
[CmdletBinding()]
param(
    [switch]$NoBrowser,
    [switch]$Reinstall
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'
$runDir = Join-Path $root '.run'
$pidFile = Join-Path $runDir 'servers.json'
$venvPython = Join-Path $backend '.venv\Scripts\python.exe'

function Assert-Command([string]$Name, [string]$Hint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "$Name was not found. $Hint"
    }
}
function Test-Port([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $connect = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        return ($connect.AsyncWaitHandle.WaitOne(250) -and $client.Connected)
    } catch { return $false }
    finally { $client.Close() }
}
function Test-Url([string]$Url) {
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
        return ($response.StatusCode -ge 200 -and $response.StatusCode -lt 300)
    } catch { return $false }
}
function Wait-Ready([string]$Url, [int]$Seconds, [int]$ProcessId, [string]$Service) {
    $iterations = [int]($Seconds * 2)
    for ($i = 0; $i -lt $iterations; $i++) {
        if (Test-Url $Url) { return $true }
        if (-not (Get-Process -Id $ProcessId -ErrorAction SilentlyContinue)) {
            Write-Warning "$Service process terminated before readiness. Inspect its PowerShell window."
            return $false
        }
        Start-Sleep -Milliseconds 500
    }
    return $false
}
function Stop-Tree([int]$ProcessId) {
    if ($ProcessId -and (Get-Process -Id $ProcessId -ErrorAction SilentlyContinue)) {
        & taskkill.exe /PID $ProcessId /T /F 2>$null | Out-Null
    }
}

if (-not (Test-Path $backend) -or -not (Test-Path $frontend)) {
    throw 'Expected backend/ and frontend/ next to start.bat.'
}
if (Test-Path $pidFile) {
    $previous = Get-Content $pidFile -Raw | ConvertFrom-Json
    $running = @($previous.backendPid, $previous.frontendPid) | Where-Object {
        $_ -and (Get-Process -Id $_ -ErrorAction SilentlyContinue)
    }
    if ($running.Count -gt 0) {
        throw 'App processes are already running. Run stop.bat before starting again.'
    }
    Remove-Item $pidFile -Force
}
if ((Test-Port 8000) -or (Test-Port 5173)) {
    throw 'Port 8000 or 5173 is occupied. Stop manually started servers first.'
}

# Always run the backend with one explicit interpreter: backend/.venv/Scripts/python.exe.
# Previously the virtual environment could exist without dependencies installed.
if (-not (Test-Path $venvPython)) {
    Write-Host '[setup] Creating backend virtual environment...'
    if (Get-Command python -ErrorAction SilentlyContinue) {
        & python -m venv (Join-Path $backend '.venv')
    } elseif (Get-Command py -ErrorAction SilentlyContinue) {
        & py -m venv (Join-Path $backend '.venv')
    } else {
        throw 'Python is not installed or not available in PATH.'
    }
    if ($LASTEXITCODE -ne 0) { throw 'Failed to create Python virtual environment.' }
    $Reinstall = $true
}
if (-not (Test-Path $venvPython)) { throw 'Virtual environment Python executable is missing.' }

$depsInstalled = $false
if (-not $Reinstall) {
    try {
        & $venvPython -c 'import fastapi, uvicorn, numpy, scipy, matplotlib, httpx' 2>$null
        $depsInstalled = ($LASTEXITCODE -eq 0)
    } catch {
        $depsInstalled = $false
    }
}
if (-not $depsInstalled) {
    Write-Host '[setup] Installing or repairing backend dependencies...'
    & $venvPython -m pip install -r (Join-Path $backend 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed.' }
}
Assert-Command 'npm.cmd' 'Install Node.js and restart PowerShell.'
if ($Reinstall -or -not (Test-Path (Join-Path $frontend 'node_modules'))) {
    Write-Host '[setup] Installing frontend dependencies...'
    Push-Location $frontend
    try {
        & npm.cmd install
        if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' }
    } finally { Pop-Location }
}

New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$backendProcess = $null
$frontendProcess = $null
try {
    Write-Host '[start] FastAPI...'
    $backendScript = Join-Path $PSScriptRoot 'run-backend.ps1'
    $backendProcess = Start-Process -FilePath 'powershell.exe' -ArgumentList @(
        '-NoProfile', '-NoExit', '-ExecutionPolicy', 'Bypass',
        '-File', ('"' + $backendScript + '"')
    ) -PassThru

    Write-Host '[check] Waiting for http://127.0.0.1:8000/api/v1/health ...'
    if (-not (Wait-Ready 'http://127.0.0.1:8000/api/v1/health' 30 $backendProcess.Id 'FastAPI')) {
        throw 'FastAPI did not become healthy. Read the FastAPI window for the Python traceback.'
    }
    Write-Host '[ready] FastAPI is responding.' -ForegroundColor Green

    Write-Host '[start] Vite frontend...'
    $frontendScript = Join-Path $PSScriptRoot 'run-frontend.ps1'
    $frontendProcess = Start-Process -FilePath 'powershell.exe' -ArgumentList @(
        '-NoProfile', '-NoExit', '-ExecutionPolicy', 'Bypass',
        '-File', ('"' + $frontendScript + '"')
    ) -PassThru
    if (-not (Wait-Ready 'http://127.0.0.1:5173/' 30 $frontendProcess.Id 'Vite')) {
        throw 'Vite did not become ready. Read the frontend PowerShell window for the error.'
    }

    @{backendPid=$backendProcess.Id; frontendPid=$frontendProcess.Id} |
        ConvertTo-Json | Set-Content -Path $pidFile -Encoding UTF8
    Write-Host '[ready] Full app is running: http://127.0.0.1:5173/' -ForegroundColor Green
    Write-Host '[stop] Run stop.bat to terminate both servers.'
    if (-not $NoBrowser) { Start-Process 'http://127.0.0.1:5173/' }
} catch {
    Write-Host ('[error] ' + $_.Exception.Message) -ForegroundColor Red
    # Keep the backend window open on failure so the traceback is readable.
    # Close launched process trees manually, or run stop.bat after successful startup.
    if ($frontendProcess) { Stop-Tree $frontendProcess.Id }
    if ($backendProcess) {
        Write-Host ('[diagnostic] FastAPI process window PID: ' + $backendProcess.Id)
        Write-Host '[diagnostic] Close that window after inspecting its error.'
    }
    throw
}
