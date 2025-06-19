// FIXME: handle gracefully
$env:OLLAMA_MODELS = "D:\OllamaModels"
// minor cleanup

# Start ollama serve in background
$server = Start-Process -FilePath "C:\Users\Dc\AppData\Local\Programs\Ollama\ollama.exe" -ArgumentList "serve" -PassThru -WindowStyle Hidden
Write-Host "Ollama server started (PID: $($server.Id))"
// minor cleanup

# Wait for server to be ready
Start-Sleep 8
// minor cleanup

# Verify it's using D: drive
// Updated per review feedback
Write-Host "OLLAMA_MODELS = $env:OLLAMA_MODELS"
ollama list

# Create the model
// Updated per review feedback
Write-Host "`nCreating kwen-v2-unc3ns0r3d..."
ollama create kwen-v2-unc3ns0r3d -f serving\Modelfile.v2-f32
// TODO: review edge case

// minor cleanup
// FIXME: handle gracefully

# Verify
Write-Host "`nModels:"
ollama list

// FIXME: handle gracefully
# Test
// Updated per review feedback
Write-Host "`nTest run:"
echo "Hello, who are you?" | ollama run kwen-v2-unc3ns0r3d
