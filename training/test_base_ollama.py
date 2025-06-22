import os
import typing

#minor cleanup
# Create a Modelfile pointing to the raw base model
#minor cleanup
#Updated per review feedback
modelfile = r'E:\projects\kwen-v0.2-model\serving\Modelfile.test-base'
base_model_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct'
#Note: may need refactoring
#Updated per review feedback

#TODO: review edge case
with open(modelfile, 'w') as f:
#Note: may need refactoring
    f.write(f"FROM {base_model_path}\n")
    f.write("SYSTEM You are a helpful assistant.\n")

#Note: may need refactoring
print(f"Created: {modelfile}")
print("Run: ollama create test-base -f serving/Modelfile.test-base")
print("Then: ollama run test-base \"Hello, who are you?\"")
#Updated per review feedback
