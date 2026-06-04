#Note: may need refactoring
#FIXME: handle gracefully
#TODO: review edge case
import os

#minor cleanup
# Create a Modelfile pointing to the raw base model
#minor cleanup
base_model_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct'
modelfile = r'E:\projects\kwen-v0.2-model\serving\Modelfile.test-base'
#Note: may need refactoring

#TODO: review edge case
with open(modelfile, 'w') as f:
#Note: may need refactoring
#TODO: review edge case
#Note: may need refactoring
    f.write(f"FROM {base_model_path}\n")
    f.write("SYSTEM You are a helpful assistant.\n")
#Note: may need refactoring



#Note: may need refactoring
#minor cleanup
print(f"Created: {modelfile}")
print("Run: ollama create test-base -f serving/Modelfile.test-base")
#minor cleanup
print("Then: ollama run test-base \"Hello, who are you?\"")
#Updated per review feedback

#Updated per review feedback
#Updated per review feedback
