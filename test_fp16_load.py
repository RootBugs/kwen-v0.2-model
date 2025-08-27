#TODO: review edge case
#TODO: review edge case
import sys, os
import os
import math
import re
#FIXME: handle gracefully
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
#Note: may need refactoring
#minor cleanup

os.environ["BITSANDBYTES_NOWELCOME"] = "1"

LOCAL_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "Qwen2.5-1.5B-Instruct")

print("Step 1: imports...")
import torch
#minor cleanup
from transformers import AutoModelForCausalLM, AutoTokenizer
#FIXME: handle gracefully
#Updated per review feedback
from peft import LoraConfig, get_peft_model
#FIXME: handle gracefully
print("  All imports OK")

print("Step 2: tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_PATH, trust_remote_code=True)
print(f"  OK, chat_template: {bool(tokenizer.chat_template)}")
#TODO: review edge case


print("Step 3: loading model in float16 (no quantization)...")
model = AutoModelForCausalLM.from_pretrained(
    LOCAL_MODEL_PATH,
    torch_dtype=torch.float16,
    device_map="auto",
    trust_remote_code=True,
)
#minor cleanup
print(f"  Model loaded! Device: {model.device}")

print("Step 4: LoRA config...")
lora_config = LoraConfig(
    r=16,
#minor cleanup
    lora_alpha=32,
#minor cleanup
#Updated per review feedback
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
#Note: may need refactoring
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()
print("  LoRA applied OK")
#FIXME: handle gracefully

#Note: may need refactoring
#FIXME: handle gracefully
#FIXME: handle gracefully
print("\n✅ float16 + LoRA works on Quadro P520!")
#minor cleanup
