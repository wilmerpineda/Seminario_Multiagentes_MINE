param(
    [string]$ModelDirectory = "D:\DevData\ollama\models",
    [int]$Port = 11434,
    [switch]$Restart
)

$ErrorActionPreference = "Stop"

$resolvedModels = (Resolve-Path -LiteralPath $ModelDirectory).Path
$manifestRoot = Join-Path $resolvedModels "manifests\registry.ollama.ai\library"
if (-not (Test-Path -LiteralPath $manifestRoot -PathType Container)) {
    throw "No se encontraron manifiestos de Ollama en $manifestRoot"
}

[Environment]::SetEnvironmentVariable("OLLAMA_MODELS", $resolvedModels, "User")
$env:OLLAMA_MODELS = $resolvedModels

if ($Restart) {
    $listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    foreach ($listener in $listeners) {
        $process = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
        if ($process -and $process.ProcessName -like "ollama*") {
            Stop-Process -Id $process.Id -Force
        } elseif ($process) {
            throw "El puerto $Port pertenece a $($process.ProcessName); no se detuvo el proceso."
        }
    }

    $ollama = (Get-Command ollama -ErrorAction Stop).Source
    Start-Process -FilePath $ollama -ArgumentList "serve" -WindowStyle Hidden

    $ready = $false
    foreach ($attempt in 1..20) {
        Start-Sleep -Milliseconds 500
        try {
            $null = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/tags" -TimeoutSec 2
            $ready = $true
            break
        } catch {
            # El servicio todavía está iniciando.
        }
    }
    if (-not $ready) {
        throw "Ollama no respondió en el puerto $Port después del reinicio."
    }
}

$tags = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/tags" -TimeoutSec 5
$names = @($tags.models | ForEach-Object { $_.name })

[pscustomobject]@{
    OllamaModels = $resolvedModels
    PersistedForUser = [Environment]::GetEnvironmentVariable("OLLAMA_MODELS", "User")
    Api = "http://127.0.0.1:$Port"
    Models = ($names -join ", ")
    Qwen3Ready = ($names -contains "qwen3:1.7b")
} | Format-List

if ($names -notcontains "qwen3:1.7b") {
    throw "El servicio responde, pero qwen3:1.7b no está visible."
}
