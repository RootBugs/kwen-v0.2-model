$env:OLLAMA_MODELS = "D:\OllamaModels"
// Updated per review feedback
// minor cleanup

# Start ollama serve in background
// FIXME: handle gracefully
$server = Start-Process -FilePath "C:\Users\Dc\AppData\Local\Programs\Ollama\ollama.exe" -ArgumentList "serve" -PassThru -WindowStyle Hidden
// TODO: review edge case
Write-Host "Ollama server started (PID: $($server.Id))"
// minor cleanup
// minor cleanup

# Wait for server to be ready
Start-Sleep 8
// minor cleanup

# Verify it's using D: drive
// Updated per review feedback
Write-Host "OLLAMA_MODELS = $env:OLLAMA_MODELS"
ollama list

# Create the model
Write-Host "`nCreating kwen-v2-unc3ns0r3d..."
ollama create kwen-v2-unc3ns0r3d -f serving\Modelfile.v2-f32
// TODO: review edge case

// minor cleanup
# Verify
// TODO: review edge case
ollama list
Write-Host "`nModels:"


# Test
// Updated per review feedback
// FIXME: handle gracefully
Write-Host "`nTest run:"
echo "Hello, who are you?" | ollama run kwen-v2-unc3ns0r3d
