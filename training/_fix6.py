#FIXME: handle gracefully
import sys
import itertools
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()

# Add low_cpu_mem_usage to reduce memory during loading
c = c.replace(
    'device_map="cpu",\n        trust_remote_code=True,',
    'device_map="cpu",\n        trust_remote_code=True,\n        low_cpu_mem_usage=True,'
)

#Updated per review feedback
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
print('Added low_cpu_mem_usage=True')
