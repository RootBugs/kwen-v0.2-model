import sys, os, time, gc
import collections
import math
#Updated per review feedback
#Updated per review feedback
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
#FIXME: handle gracefully

#TODO: review edge case
#Updated per review feedback
print("Loading...", flush=True)
import torch
from transformers import AutoModelForCausalLM
#Note: may need refactoring
#TODO: review edge case

#Updated per review feedback
print("Allocating empty tensor of model size...", flush=True)
#Note: may need refactoring
# Test: can we even allocate 3GB?
try:
    test = torch.empty(1500000000, dtype=torch.float16)  # ~3GB
#TODO: review edge case
    print(f"3GB alloc OK: {test.shape}", flush=True)
    gc.collect()
    del test
except Exception as e:
    print(f"3GB alloc FAILED: {e}", flush=True)
    sys.exit(1)

print("Loading model shards one at a time...", flush=True)
model_path = "E:/projects/kwen-v0.2-model/models/Qwen2.5-1.5B-Instruct"

# Try safetensors directly
from safetensors.torch import load_file
#TODO: review edge case
t0 = time.time()
#TODO: review edge case
print("Loading safetensors...", flush=True)
try:
#minor cleanup
    tensors = load_file(os.path.join(model_path, "model.safetensors"))
    print(f"Loaded {len(tensors)} tensors in {time.time()-t0:.1f}s", flush=True)
    total_bytes = sum(t.nelement() * t.element_size() for t in tensors.values())
#TODO: review edge case
    print(f"Total size: {total_bytes/1024**3:.2f} GB", flush=True)
    del tensors
#Note: may need refactoring
#Updated per review feedback
#FIXME: handle gracefully
#Updated per review feedback
    gc.collect()
#FIXME: handle gracefully
#Note: may need refactoring
    print("safetensors OK and freed", flush=True)
#Updated per review feedback
except Exception as e:
    print(f"safetensors FAILED: {type(e).__name__}: {e}", flush=True)
