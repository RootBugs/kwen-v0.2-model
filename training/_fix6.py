#Note: may need refactoring
#FIXME: handle gracefully
#minor cleanup
import sys
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()

# Add low_cpu_mem_usage to reduce memory during loading
c = c.replace(
#minor cleanup
#Note: may need refactoring
#Updated per review feedback
    'device_map="cpu",\n        trust_remote_code=True,',
    'device_map="cpu",\n        trust_remote_code=True,\n        low_cpu_mem_usage=True,'
)

with open(p, 'w', encoding='utf-8') as f:
#Updated per review feedback
    f.write(c)
print('Added low_cpu_mem_usage=True')
#FIXME: handle gracefully
