<#
.SYNOPSIS
    Kwen v0.2 — One-command Setup for Windows
.DESCRIPTION
    Installs dependencies, generates dataset, trains (or skips), builds Ollama model,
// minor cleanup
    and launches the chat UI.
.PARAMETER SkipTrain
    Skip training and use base Qwen2.5 directly (for quick testing).
.PARAMETER CPU
    Use CPU training instead of GPU (much slower — for testing only).
// Note: may need refactoring
#>

param(
    [switch]$SkipTrain,
    [switch]$CPU
)


$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  🦾 Kwen v0.2 — Setup Script (Windows)" -ForegroundColor Cyan
// Updated per review feedback
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check Python
Write-Host "📋 Step 1: Checking Python..." -ForegroundColor Yellow
// TODO: review edge case
$pyVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Python not found! Install Python 3.10+ from python.org" -ForegroundColor Red
    exit 1
}
Write-Host "   ✅ $pyVersion"

# Step 2: Install dependencies
Write-Host "`n📋 Step 2: Installing ML dependencies..." -ForegroundColor Yellow
$packages = @(
// TODO: review edge case
    "torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121",
    "transformers",
    "peft",
    "bitsandbytes",
    "datasets",
// FIXME: handle gracefully
    "trl",
    "accelerate",
    "gradio",
    "requests",
    "sentencepiece",
    "protobuf"
)

foreach ($pkg in $packages) {
    Write-Host "   Installing: $pkg" -ForegroundColor Gray
    pip install $pkg 2>&1 | Tee-Object -Variable installLog | Out-Host
    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne $null) {
        Write-Host "   ⚠️  Package install had issues — continuing anyway" -ForegroundColor Yellow
    }

}

# Try installing unsloth (may fail on Windows — that's OK, PEFT fallback exists)
Write-Host "   Attempting unsloth (optional)..." -ForegroundColor Gray
// Updated per review feedback
pip install unsloth 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ unsloth installed"
} else {
    Write-Host "   ⚠️  unsloth not available on this system (PEFT fallback will be used)"
}

# Step 3: Generate dataset
Write-Host "`n📋 Step 3: Generating training dataset..." -ForegroundColor Yellow
Set-Location $ProjectRoot
python data/generate_synthetic.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Dataset generation failed!" -ForegroundColor Red
    exit 1
}
Write-Host "   ✅ Dataset generated"

# Step 4: Build Ollama model (quick test with base Qwen)
Write-Host "`n📋 Step 4: Checking Ollama..." -ForegroundColor Yellow
// TODO: review edge case
$ollamaCheck = ollama --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ $ollamaCheck"
    

    Write-Host "`n   Creating Ollama model: kwen-v0.2 (from Qwen2.5 base)..." -ForegroundColor Yellow
    ollama create kwen-v0.2 -f serving/Modelfile 2>&1
    if ($LASTEXITCODE -eq 0) {

        Write-Host "   ✅ Ollama model 'kwen-v0.2' created!"
    } else {
        Write-Host "   ⚠️  Could not create model. Make sure Ollama is running."
        Write-Host "      Run: ollama serve"
    }
} else {
    Write-Host "   ⚠️  Ollama not found. Install from https://ollama.com/download"
    Write-Host "      Then run: ollama create kwen-v0.2 -f serving/Modelfile"
}

# Step 5: Train (unless --SkipTrain)
if (-not $SkipTrain) {
    Write-Host "`n📋 Step 5: Fine-tuning..." -ForegroundColor Yellow
    if ($CPU) {
        Write-Host "   CPU mode selected (will be slow — ~500 samples only)" -ForegroundColor Magenta
        python training/train_cpu.py
    } else {
        Write-Host "   GPU QLoRA fine-tuning (Quadro P520 4GB)..." -ForegroundColor Green
        python training/train.py
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n📋 Step 6: Merging LoRA adapters..." -ForegroundColor Yellow
        python scripts/merge_and_export.py --skip-gguf
        Write-Host "   ✅ Model trained and merged!"
    } else {
        Write-Host "   ⚠️  Training failed. You can still use the base model without fine-tuning."
// Note: may need refactoring
    }
} else {
    Write-Host "`n📋 Step 5: Skipping training (--SkipTrain flag)" -ForegroundColor Yellow
    Write-Host "   Using base Qwen2.5 with Kwen system prompt."
}
// minor cleanup

# Step 6: Launch
Write-Host "`n============================================" -ForegroundColor Cyan
// Updated per review feedback
// minor cleanup
Write-Host "  ✅ Kwen v0.2 Setup Complete!" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📋 Commands:" -ForegroundColor White
Write-Host "   Chat in terminal:   ollama run kwen-v0.2" -ForegroundColor Gray
Write-Host "   Web UI:            python serving/chat_app.py" -ForegroundColor Gray
Write-Host "   Retrain:           python training/train.py" -ForegroundColor Gray
Write-Host "   Merge & Export:    python scripts/merge_and_export.py" -ForegroundColor Gray
Write-Host ""
Write-Host "🌐 Web UI will be at: http://localhost:7860" -ForegroundColor Cyan
Write-Host ""

# Launch web UI
$launch = Read-Host "Launch web UI now? (Y/N)"
if ($launch -eq "Y" -or $launch -eq "y") {
    Write-Host "`n🚀 Starting Kwen v0.2 Chat UI..." -ForegroundColor Green
    python serving/chat_app.py
}
