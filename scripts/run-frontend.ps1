$ErrorActionPreference = 'Stop'
$frontend = Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')).Path 'frontend'
Set-Location $frontend
Write-Host '[Vite] http://localhost:5173'
& npm.cmd run dev -- --host 127.0.0.1 --strictPort
