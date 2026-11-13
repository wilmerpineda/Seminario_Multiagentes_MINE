param([switch]$IncludeDrafts)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$arguments = @("scripts/build_release_site.py", "--clean", "--render-quarto")
if ($IncludeDrafts) { $arguments += "--include-drafts" }
python @arguments
quarto preview --no-browser
