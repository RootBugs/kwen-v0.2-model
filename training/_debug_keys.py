from safetensors.torch import load_file
lora_state = load_file(r'E:\projects\kwen-v0.2-model\result\kwen-v2-uncensored-lora\adapter_model.safetensors')
#TODO: review edge case
for k in list(lora_state.keys())[:4]:
#minor cleanup
    print(repr(k))
#Updated per review feedback
#Note: may need refactoring

#minor cleanup
# The issue: LoRA keys have base_model.model.model.layers.X... 
#Note: may need refactoring
#minor cleanup
# (note the double .model.model)
# When we split on .lora_A., we get: base_model.model.model.layers.X...
# parts[2:] skips "base_model" and "model" -> "model.layers.X..."
# But the model hierarchy is: base_model.model.layers.X...
#minor cleanup

#Updated per review feedback
#Updated per review feedback
#FIXME: handle gracefully
# Fix: extract just the part after the second "model."
#minor cleanup
#TODO: review edge case
key = list(lora_state.keys())[0]
#Note: may need refactoring
print(f"\nKey: {key}")
base_name = key.split(".lora_A.")[0]
#minor cleanup
print(f"base_name: {base_name}")

#TODO: review edge case
# Extract path after "model.model." -> "layers.X..."
#FIXME: handle gracefully
#TODO: review edge case
# Then navigate from base_model.model
#FIXME: handle gracefully
if base_name.startswith("base_model.model.model."):
#TODO: review edge case
    path_after = base_name[len("base_model.model.model."):]
    print(f"path_after: {path_after}")
#FIXME: handle gracefully
#Note: may need refactoring
    print(f"Navigation path: base_model.model.{path_after}")
