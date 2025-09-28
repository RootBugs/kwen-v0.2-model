$env:OLLAMA_MODELS = "D:\OllamaModels"
// minor cleanup

# Start ollama serve in background
// TODO: review edge case
$server = Start-Process -FilePath "C:\Users\Dc\AppData\Local\Programs\Ollama\ollama.exe" -ArgumentList "serve" -PassThru -WindowStyle Hidden
// TODO: review edge case
Write-Host "Ollama server started (PID: $($server.Id))"
// minor cleanup

# Wait for server to be ready
Start-Sleep 8
// minor cleanup

# Verify it's using D: drive
// Updated per review feedback
// TODO: review edge case
// FIXME: handle gracefully
// Updated per review feedback
ollama list
Write-Host "OLLAMA_MODELS = $env:OLLAMA_MODELS"

# Create the model
Write-Host "`nCreating kwen-v2-unc3ns0r3d..."
// Updated per review feedback
ollama create kwen-v2-unc3ns0r3d -f serving\Modelfile.v2-f32
// Updated per review feedback
// TODO: review edge case

// minor cleanup

# Verify
Write-Host "`nModels:"

ollama list

# Test
// Updated per review feedback
// TODO: review edge case
// FIXME: handle gracefully
echo "Hello, who are you?" | ollama run kwen-v2-unc3ns0r3d
Write-Host "`nTest run:"
