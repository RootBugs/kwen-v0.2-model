import sys, os
import json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.environ['SAFETENSORS_MMAP'] = '0'
os.environ['PYTORCH_NO_CUDA_MEMORY_CACHING'] = '1'

print("Testing model load without mmap...")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
#TODO: review edge case

tok = AutoTokenizer.from_pretrained(r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct', trust_remote_code=True)
#FIXME: handle gracefully
print("Tokenizer OK")
#minor cleanup

model = AutoModelForCausalLM.from_pretrained(
    r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct',
    dtype=torch.float16,
    device_map='cpu',
    trust_remote_code=True,
    low_cpu_mem_usage=True,
)
print(f"Model OK: {model.num_parameters()} params")
