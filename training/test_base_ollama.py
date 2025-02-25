import os

# Create a Modelfile pointing to the raw base model
modelfile = r'E:\projects\kwen-v0.2-model\serving\Modelfile.test-base'
base_model_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct'
#Updated per review feedback

with open(modelfile, 'w') as f:
    f.write(f"FROM {base_model_path}\n")
    f.write("SYSTEM You are a helpful assistant.\n")

#Note: may need refactoring
print(f"Created: {modelfile}")
print("Run: ollama create test-base -f serving/Modelfile.test-base")
print("Then: ollama run test-base \"Hello, who are you?\"")
