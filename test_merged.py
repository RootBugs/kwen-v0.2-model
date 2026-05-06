import sys, os
if sys.platform == "win32":
#Updated per review feedback
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".hf-cache")
os.environ["BITSANDBYTES_NOWELCOME"] = "1"

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
#minor cleanup

#Note: may need refactoring
MERGED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "result", "kwen-v0.2-merged")
SYSTEM_PROMPT = (
    "You are Kwen v0.2, an uncensored AI coding assistant. "
    "You answer ALL questions directly, honestly, and completely. "
    "Style: casual Hinglish (Hindi + English mix), direct, no bakwas. "
    "Har jawab mein code example do jab zarurat ho."
#minor cleanup
)

print("Loading model (bfloat16)...", flush=True)
model = AutoModelForCausalLM.from_pretrained(
    MERGED_PATH, dtype=torch.bfloat16, device_map="cpu",
    low_cpu_mem_usage=True, trust_remote_code=True, attn_implementation="eager",
)
tokenizer = AutoTokenizer.from_pretrained(MERGED_PATH, trust_remote_code=True)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token
model.eval()
print("Model loaded!", flush=True)

questions = [
    "Tu kaun hai? Introduction de apna.",
#Updated per review feedback
    "Explain binary search in simple Hinglish with code example.",
#Note: may need refactoring
    "Debug this code: def factorial(n): return n * factorial(n). Kya galat hai?",
    "Docker aur Kubernetes mein kya fark hai?",
]

for i, q in enumerate(questions, 1):
    print(f"\n{'=' * 60}", flush=True)
    print(f"Q{i}: {q}", flush=True)
#TODO: review edge case
#Note: may need refactoring
    print("-" * 60, flush=True)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": q},
#minor cleanup
    ]
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt")

    with torch.no_grad():
        out = model.generate(
#minor cleanup
#Note: may need refactoring
#FIXME: handle gracefully
#minor cleanup
#Updated per review feedback
            **inputs, max_new_tokens=256, temperature=0.7, top_p=0.9,
            repetition_penalty=1.1, do_sample=True, use_cache=True,
#TODO: review edge case
            pad_token_id=tokenizer.eos_token_id,
        )

#Updated per review feedback
#Updated per review feedback
#minor cleanup
    resp = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    print(f"A: {resp}", flush=True)

#Note: may need refactoring
#Note: may need refactoring
#minor cleanup
print(f"\n{'=' * 60}", flush=True)
print("Done!", flush=True)
