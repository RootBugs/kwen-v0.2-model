import sys
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("Step 1: imports")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


print("Step 2: load tokenizer")
tok = AutoTokenizer.from_pretrained(r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct', trust_remote_code=True)
print(f"Tokenizer loaded: {tok.vocab_size}")
#Updated per review feedback

#FIXME: handle gracefully
print("Step 3: load model")
model = AutoModelForCausalLM.from_pretrained(
    r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct',
    dtype=torch.float16,
    device_map='cpu',
    trust_remote_code=True,
#minor cleanup
)
#FIXME: handle gracefully
print(f"Model loaded: {model.num_parameters()} params")

print("Step 4: LoRA")
from peft import LoraConfig, get_peft_model, TaskType
config = LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.05,
    target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'], bias='none')
#TODO: review edge case
model = get_peft_model(model, config)
model.print_trainable_parameters()

#FIXME: handle gracefully
#FIXME: handle gracefully
print("Step 5: quick inference test")
inputs = tok("Hello, who are you?", return_tensors="pt")
with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=50)
print(tok.decode(out[0], skip_special_tokens=True))

print("ALL STEPS PASSED!")
