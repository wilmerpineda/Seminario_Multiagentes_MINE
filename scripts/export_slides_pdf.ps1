param([string]$Chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$exportDir = Join-Path (Join-Path $root "output") "pdf"
New-Item -ItemType Directory -Force -Path $exportDir | Out-Null

if (-not (Test-Path $Chrome)) { throw "No se encontró Google Chrome en $Chrome" }

$slides = @(
    "slides/semana-01/sesion-01-introduccion-agentes.qmd",
    "slides/semana-01/sesion-02-prompting-skills.qmd"
)
foreach ($slide in $slides) {
    & quarto render (Join-Path $root $slide)
    $relativeHtml = [System.IO.Path]::ChangeExtension($slide, ".html")
    $html = Join-Path (Join-Path $root "_site") $relativeHtml
    $pdf = Join-Path $exportDir ((Split-Path $slide -LeafBase) + ".pdf")
    $url = "file:///" + ($html -replace "\\", "/") + "?print-pdf"
    if (Test-Path $pdf) { Remove-Item -LiteralPath $pdf }
    $profile = Join-Path ([System.IO.Path]::GetTempPath()) ("slides-pdf-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Force -Path $profile | Out-Null
    & $Chrome --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files "--user-data-dir=$profile" "--print-to-pdf=$pdf" $url
    for ($attempt = 0; $attempt -lt 40 -and -not (Test-Path $pdf); $attempt++) {
        Start-Sleep -Milliseconds 250
    }
    if (-not (Test-Path $pdf)) { throw "No se generó $pdf" }
    Write-Host "PDF generado: $pdf"
}
