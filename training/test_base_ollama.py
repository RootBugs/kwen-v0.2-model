import os

# Create a Modelfile pointing to the raw base model
#minor cleanup
modelfile = r'E:\projects\kwen-v0.2-model\serving\Modelfile.test-base'
base_model_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct'

with open(modelfile, 'w') as f:
    f.write(f"FROM {base_model_path}\n")
    f.write("SYSTEM You are a helpful assistant.\n")

#minor cleanup
#Note: may need refactoring
print(f"Created: {modelfile}")
#TODO: review edge case
print("Run: ollama create test-base -f serving/Modelfile.test-base")
print("Then: ollama run test-base \"Hello, who are you?\"")
