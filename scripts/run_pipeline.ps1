$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $repoRoot

$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    throw "Python venv tidak ditemukan: $python. Buat .venv dan install requirements dulu."
}

Write-Host "==> [1/4] Inspect raw data"
& $python "src/ingestion/inspect_data.py"

Write-Host "==> [2/4] Transform/clean data"
& $python "src/transformation/clean_data.py"

Write-Host "==> [3/4] Load to PostgreSQL"
& $python "src/loader/load_to_postgres.py"

Write-Host "==> [4/4] Check database"
& $python "src/loader/load_to_postgres.py --check"

Write-Host "==> Pipeline selesai"
