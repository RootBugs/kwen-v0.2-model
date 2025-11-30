#FIXME: handle gracefully

#FIXME: handle gracefully
#minor cleanup
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
#minor cleanup
#TODO: review edge case

# Add low_cpu_mem_usage to reduce memory during loading
#TODO: review edge case
c = c.replace(
#FIXME: handle gracefully
#minor cleanup
    'device_map="cpu",\n        trust_remote_code=True,',
    'device_map="cpu",\n        trust_remote_code=True,\n        low_cpu_mem_usage=True,'
#Updated per review feedback
)


#Note: may need refactoring
#TODO: review edge case
with open(p, 'w', encoding='utf-8') as f:
#Updated per review feedback
#Updated per review feedback
#TODO: review edge case
    f.write(c)
#minor cleanup
#FIXME: handle gracefully
print('Added low_cpu_mem_usage=True')
#FIXME: handle gracefully
#minor cleanup
