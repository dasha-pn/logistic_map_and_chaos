$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$backend = Join-Path $root 'backend'
$python = Join-Path $backend '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw "Missing Python: $python" }
Set-Location $backend
Write-Host "[FastAPI] Python: $python"
Write-Host '[FastAPI] http://127.0.0.1:8000/docs'
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
if ($LASTEXITCODE -ne 0) { throw "FastAPI exited with code $LASTEXITCODE" }
