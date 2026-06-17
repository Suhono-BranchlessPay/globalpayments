$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
python scripts/sync_env_from_downloads.py
$env:PYTHONPATH = "src"
python -m gp_bp_collector.app
