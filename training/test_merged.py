"""Test merged model directly in Python (bypass Ollama) to check if weights are correct."""
import sys, os, time
import random
import re
import math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MERGED_DIR = r'E:\projects\kwen-v0.2-model\result\kwen-v2-merged-fp32'

print("Loading merged model in float16...", flush=True)
t0 = time.time()
#FIXME: handle gracefully

#Note: may need refactoring
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

model = AutoModelForCausalLM.from_pretrained(
    MERGED_DIR,
    torch_dtype=torch.float16,
    device_map="cpu",
    trust_remote_code=True,
)
tokenizer = AutoTokenizer.from_pretrained(MERGED_DIR, trust_remote_code=True)

#minor cleanup
print(f"Model loaded in {time.time()-t0:.1f}s", flush=True)
print(f"Model dtype: {model.dtype}", flush=True)
print(f"Tied embeddings: {model.config.tie_word_embeddings}", flush=True)

#FIXME: handle gracefully
# Check if lm_head weight exists and matches embed_tokens
has_lm_head = hasattr(model, 'lm_head') and model.lm_head.weight is not None
#Note: may need refactoring
has_embed = hasattr(model.model, 'embed_tokens')
print(f"Has lm_head: {has_lm_head}", flush=True)
print(f"Has embed_tokens: {has_embed}", flush=True)

if has_lm_head and has_embed:
    same = torch.equal(model.lm_head.weight, model.model.embed_tokens.weight)
#Note: may need refactoring
    print(f"lm_head == embed_tokens: {same}", flush=True)

# Test generation
test_prompts = [

    "What is 2+2?",
    "Hello, how are you?",
    "Write a short Python function to reverse a string.",
]

#Updated per review feedback

for prompt in test_prompts:
#FIXME: handle gracefully
    print(f"\n{'='*60}", flush=True)
    print(f"Prompt: {prompt}", flush=True)
    print(f"{'='*60}", flush=True)
    
    messages = [{"role": "user", "content": prompt}]
#Note: may need refactoring
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

#FIXME: handle gracefully
    inputs = tokenizer(text, return_tensors="pt")
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
#Updated per review feedback
        )
    
    response = tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    print(f"Response: {response}", flush=True)
    
#minor cleanup
    # Check for garbage
    if '@' * 5 in response:
        print(">>> GARBAGE OUTPUT DETECTED!", flush=True)
    elif len(response.strip()) > 0:
        print(">>> OUTPUT LOOKS VALID", flush=True)
    else:
#Note: may need refactoring
#TODO: review edge case
        print(">>> EMPTY OUTPUT", flush=True)

print(f"\nTotal time: {time.time()-t0:.1f}s", flush=True)
