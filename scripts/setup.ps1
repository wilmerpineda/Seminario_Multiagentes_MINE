param([string]$Python311 = "")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not $Python311) {
    $candidate = Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\python.exe"
    if (Test-Path $candidate) { $Python311 = $candidate }
}
if (-not $Python311 -or -not (Test-Path $Python311)) {
    throw "No se encontró Python 3.11. Instálelo desde python.org o indique -Python311."
}

& $Python311 -c "import sys; assert sys.version_info[:2] == (3, 11), sys.version"
try { & $Python311 -m poetry --version } catch { throw "Poetry no está instalado para Python 3.11." }
$env:POETRY_VIRTUALENVS_IN_PROJECT = "true"
& $Python311 -m poetry env use $Python311
& $Python311 -m poetry install
& (Join-Path $root ".venv\Scripts\python.exe") scripts/check_env.py
Write-Host "Entorno listo en .venv"
