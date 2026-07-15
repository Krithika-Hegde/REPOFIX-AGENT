#!/usr/bin/env pwsh
# Setup script for Ollama with RepoFix Agent (Windows PowerShell)

Write-Host "RepoFix Agent - Ollama Setup" -ForegroundColor Cyan
Write-Host "==============================" -ForegroundColor Cyan
Write-Host ""

# Check if ollama is installed
$ollamaCmd = Get-Command ollama -ErrorAction SilentlyContinue
if ($null -eq $ollamaCmd) {
    Write-Host "[ERROR] Ollama is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Ollama from https://ollama.ai" -ForegroundColor Yellow
    exit 1
}

Write-Host "[OK] Ollama found" -ForegroundColor Green
Write-Host ""

# Check if Ollama is already running
try {
    $null = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -ErrorAction Stop
    Write-Host "[OK] Ollama is already running" -ForegroundColor Green
}
catch {
    Write-Host "[INFO] Starting Ollama server..." -ForegroundColor Yellow
    Write-Host "      Run this in another PowerShell window: ollama serve" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "[ACTION REQUIRED] Please open a new PowerShell window and run: ollama serve" -ForegroundColor Magenta
    Write-Host "Then press Enter here to continue..." -ForegroundColor Magenta
    Read-Host

    Write-Host "[INFO] Waiting for Ollama to respond..." -ForegroundColor Yellow
    $maxAttempts = 12
    $attempts = 0
    $started = $false

    while ($attempts -lt $maxAttempts) {
        try {
            $null = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -ErrorAction Stop
            $started = $true
            break
        }
        catch {
            $attempts++
            if ($attempts -lt $maxAttempts) {
                Start-Sleep -Seconds 5
            }
        }
    }

    if (-not $started) {
        Write-Host "[ERROR] Could not connect to Ollama after waiting" -ForegroundColor Red
        Write-Host "Make sure 'ollama serve' is running in another terminal" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host ""
Write-Host "[INFO] Pulling Mistral model (this may take a few minutes)..." -ForegroundColor Yellow
Write-Host "        This is a one-time operation" -ForegroundColor Gray
ollama pull mistral

Write-Host ""
Write-Host "==============================" -ForegroundColor Cyan
Write-Host "[OK] Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "RepoFix Agent is now ready to use with local Ollama LLM" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Make sure Ollama is running: ollama serve" -ForegroundColor White
Write-Host "2. Run RepoFix Agent: streamlit run app.py" -ForegroundColor White
Write-Host ""
