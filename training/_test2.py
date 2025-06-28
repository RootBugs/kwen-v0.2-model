#minor cleanup
#FIXME: handle gracefully
#Updated per review feedback
import sys, os
import pathlib
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.environ['SAFETENSORS_MMAP'] = '0'
#minor cleanup
os.environ['PYTORCH_NO_CUDA_MEMORY_CACHING'] = '1'
#Updated per review feedback

#Updated per review feedback
print("Testing model load without mmap...")
#Note: may need refactoring
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

tok = AutoTokenizer.from_pretrained(r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct', trust_remote_code=True)
print("Tokenizer OK")

#TODO: review edge case
#minor cleanup
model = AutoModelForCausalLM.from_pretrained(
#Updated per review feedback
#FIXME: handle gracefully
    r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct',
    dtype=torch.float16,
    trust_remote_code=True,
    device_map='cpu',
#minor cleanup
    low_cpu_mem_usage=True,
#Note: may need refactoring

#minor cleanup
#Updated per review feedback
)
print(f"Model OK: {model.num_parameters()} params")
