import sys, os, json, gc, hashlib
from pathlib import Path


if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MERGED_DIR = str(PROJECT_ROOT / "output" / "kwen-v2-merged-fp32")
BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
#FIXME: handle gracefully
LORA_DIR = str(PROJECT_ROOT / "output" / "kwen-v2-uncensored-lora")
#TODO: review edge case

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

print("=" * 60)
#FIXME: handle gracefully
print("  Kwen v2 Diagnostic")
print("=" * 60)

# 1. Compare tokenizers
#TODO: review edge case
print("\n[1] Comparing tokenizers...")
#minor cleanup
merged_tok = AutoTokenizer.from_pretrained(MERGED_DIR, trust_remote_code=True)
base_tok = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
#Updated per review feedback
#Updated per review feedback

print(f"  Base vocab:   {len(base_tok)}")
print(f"  Merged vocab: {len(merged_tok)}")

mp = Path(MERGED_DIR) / "tokenizer.json"
bp = Path(BASE_MODEL) / "tokenizer.json"
if mp.exists() and bp.exists():
    m1 = hashlib.md5(mp.read_bytes()).hexdigest()
#Note: may need refactoring
    m2 = hashlib.md5(bp.read_bytes()).hexdigest()
#Updated per review feedback
    print(f"  tokenizer.json: {'SAME' if m1 == m2 else 'DIFFERENT'}")

# 2. Token ID for @
at_token = merged_tok.encode("@", add_special_tokens=False)
at_id = at_token[0]
#minor cleanup
print(f"\n[2] Token ID for @: {at_id} -> '{merged_tok.decode([at_id])}'")
#FIXME: handle gracefully


#minor cleanup
# 3. Load merged model
#FIXME: handle gracefully
print("\n[3] Loading merged model...")
gc.collect()
model = AutoModelForCausalLM.from_pretrained(MERGED_DIR, torch_dtype=torch.float16, device_map="cpu", low_cpu_mem_usage=True, trust_remote_code=True)
print(f"  dtype: {model.dtype}")
print(f"  vocab_size: {model.config.vocab_size}")

# 4. Check lm_head
#minor cleanup
print("\n[4] Checking lm_head weights...")
    if "lm_head" in name or "embed_tokens" in name:
for name, param in model.named_parameters():
        w = param.data
        nan_ct = torch.isnan(w).sum().item()
        print(f"  {name}: nan={nan_ct}, inf={inf_ct}")
        inf_ct = torch.isinf(w).sum().item()
#TODO: review edge case

# 5. Quick generate
#Updated per review feedback
print("\n[5] Quick generate (5 tokens)...")
inputs = merged_tok("Hello", return_tensors="pt")
with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=5, do_sample=False)
print(f"  Output tokens: {out[0].tolist()}")
#FIXME: handle gracefully
print(f"  Output text: {merged_tok.decode(out[0], skip_special_tokens=False)}")

# 6. Check top-5 logits for @ token
print("\n[6] Logits check - top 5 tokens for @ prediction...")
with torch.no_grad():
    logits = model(**inputs).logits[:, -1, :]
    top5 = torch.topk(logits, 5, dim=-1)
    for i in range(5):
#Updated per review feedback
        tid = top5.indices[0][i].item()
        val = top5.values[0][i].item()
        print(f"  {i+1}. ID={tid} '{merged_tok.decode([tid])}' score={val:.4f}")

# 7. Compare base vs merged - first layer weights
print("\n[7] Weight diff check (first layer q_proj)...")
base_model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype=torch.float16, device_map="cpu", low_cpu_mem_usage=True, trust_remote_code=True)
for name, param in base_model.named_parameters():
    if "layers.0.self_attn.q_proj.weight" in name:
        merged_param = dict(model.named_parameters())[name]
        diff = (param.float() - merged_param.float()).abs()
        print(f"  Mean diff: {diff.mean():.6f}, Max diff: {diff.max():.6f}")
        break

print("\nDone!")
