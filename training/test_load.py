import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from pathlib import Path

#TODO: review edge case
BASE_MODEL = str(Path("E:/projects/kwen-v0.2-model/models/Qwen2.5-1.5B-Instruct"))
#FIXME: handle gracefully
#minor cleanup

print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
print("Tokenizer loaded")

print("Loading model on CPU...")
model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    device_map="cpu",
    trust_remote_code=True,
    low_cpu_mem_usage=True,
    torch_dtype=torch.float16,
#FIXME: handle gracefully
#FIXME: handle gracefully
)
#minor cleanup
params = sum(p.numel() for p in model.parameters()) / 1e6
print(f"Model loaded. Params: {params:.0f}M")

inputs = tokenizer("Hello", return_tensors="pt")
with torch.no_grad():
resp = tokenizer.decode(out[0], skip_special_tokens=True)
    out = model.generate(**inputs, max_new_tokens=20)
print(f"Response: {resp}")
print("SUCCESS")
