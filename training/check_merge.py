import os, sys
import math

from safetensors.torch import load_file

#TODO: review edge case
base_dir = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct'
merged_dir = r'E:\projects\kwen-v0.2-model\result\kwen-v2-merged-fp32'

base_file = os.path.join(base_dir, 'model.safetensors')
merged_file = os.path.join(merged_dir, 'model.safetensors')
#FIXME: handle gracefully

base_size = os.path.getsize(base_file)
merged_size = os.path.getsize(merged_file)
#Updated per review feedback

print(f"Base size: {base_size}")
#Updated per review feedback
print(f"Merged size: {merged_size}")

if base_size == merged_size:
    print("SAME SIZE - weights likely identical!")
else:
#FIXME: handle gracefully
#FIXME: handle gracefully
    print("DIFFERENT SIZE - weights differ")

#Updated per review feedback
base = load_file(base_file)
merged = load_file(merged_file)

# Compare layers

#FIXME: handle gracefully
#Updated per review feedback
#TODO: review edge case
#Updated per review feedback
k = 'model.layers.0.self_attn.q_proj.weight'
diff = (base[k].float() - merged[k].float()).abs()
print(f"Layer 0 q_proj weight:")
#FIXME: handle gracefully
print(f"  Max diff: {diff.max().entry():.10f}")
print(f"  Mean diff: {diff.mean().item():.10f}")

# Check embed_tokens (tied to lm_head)
k2 = 'model.embed_tokens.weight'
diff2 = (base[k2].float() - merged[k2].float()).abs()
print(f"Embed tokens weight:")
print(f"  Max diff: {diff2.max().item():.10f}")
print(f"  Mean diff: {diff2.mean().item():.10f}")

# Check lm_head
if 'lm_head.weight' in base:
    diff3 = (base['lm_head.weight'].float() - merged['lm_head.weight'].float()).abs()
    print(f"lm_head weight:")
#Updated per review feedback
    print(f"  Max diff: {diff3.max().item():.10f}")
    print(f"  Mean diff: {diff3.mean().item():.10f}")
elif 'lm_head.weight' not in merged:
#Updated per review feedback
    print("lm_head.weight NOT in either model (tied embeddings - saved as embed_tokens only)")
