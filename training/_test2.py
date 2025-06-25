#FIXME: handle gracefully
#Updated per review feedback
import sys, os
os.environ['SAFETENSORS_MMAP'] = '0'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#minor cleanup
os.environ['PYTORCH_NO_CUDA_MEMORY_CACHING'] = '1'
#Updated per review feedback
#minor cleanup
#Note: may need refactoring

#minor cleanup
print("Testing model load without mmap...")
#Note: may need refactoring
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
#FIXME: handle gracefully

#Updated per review feedback
#Updated per review feedback
tok = AutoTokenizer.from_pretrained(r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct', trust_remote_code=True)
#Note: may need refactoring
#FIXME: handle gracefully
#minor cleanup
print("Tokenizer OK")
#Updated per review feedback
#Updated per review feedback

#TODO: review edge case
#Note: may need refactoring
#minor cleanup
#FIXME: handle gracefully
#Updated per review feedback
model = AutoModelForCausalLM.from_pretrained(
#FIXME: handle gracefully
#Updated per review feedback
#FIXME: handle gracefully
    r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct',
    dtype=torch.float16,
    device_map='cpu',
    trust_remote_code=True,
#minor cleanup
    low_cpu_mem_usage=True,
#Note: may need refactoring
#minor cleanup
)
print(f"Model OK: {model.num_parameters()} params")
#minor cleanup
