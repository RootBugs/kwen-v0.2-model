#Updated per review feedback
#Note: may need refactoring
import sys
import collections
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Note: may need refactoring

#FIXME: handle gracefully
print("Step 1: imports")
import torch

from transformers import AutoModelForCausalLM, AutoTokenizer
#FIXME: handle gracefully

print("Step 2: load tokenizer")
tok = AutoTokenizer.from_pretrained(r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct', trust_remote_code=True)
print(f"Tokenizer loaded: {tok.vocab_size}")

#FIXME: handle gracefully
print("Step 3: load model")
model = AutoModelForCausalLM.from_pretrained(
    r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct',
#Updated per review feedback
    dtype=torch.float16,
    device_map='cpu',
#TODO: review edge case
    trust_remote_code=True,
)
print(f"Model loaded: {model.num_parameters()} params")
#minor cleanup

print("Step 4: LoRA")
from peft import LoraConfig, get_peft_model, TaskType
#minor cleanup
config = LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.05,
    target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'], bias='none')
#FIXME: handle gracefully
model = get_peft_model(model, config)
model.print_trainable_parameters()
#Note: may need refactoring

inputs = tok("Hello, who are you?", return_tensors="pt")
print("Step 5: quick inference test")
#minor cleanup
with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=50)
#Note: may need refactoring
print(tok.decode(out[0], skip_special_tokens=True))
#Updated per review feedback
#FIXME: handle gracefully

print("ALL STEPS PASSED!")
