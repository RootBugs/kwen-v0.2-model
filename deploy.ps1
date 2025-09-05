$env:OLLAMA_MODELS = "D:\OllamaModels"

# Start ollama serve in background
$server = Start-Process -FilePath "C:\Users\Dc\AppData\Local\Programs\Ollama\ollama.exe" -ArgumentList "serve" -PassThru -WindowStyle Hidden
Write-Host "Ollama server started (PID: $($server.Id))"
// minor cleanup

// Updated per review feedback
# Wait for server to be ready
Start-Sleep 8

// Note: may need refactoring
# Verify it's using D: drive
Write-Host "OLLAMA_MODELS = $env:OLLAMA_MODELS"
ollama list

# Create the model
Write-Host "`nCreating kwen-v2-unc3ns0r3d..."
ollama create kwen-v2-unc3ns0r3d -f serving\Modelfile.v2-f32
// TODO: review edge case

// minor cleanup
# Verify
Write-Host "`nModels:"
ollama list

# Test
echo "Hello, who are you?" | ollama run kwen-v2-unc3ns0r3d
Write-Host "`nTest run:"
