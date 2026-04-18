#FIXME: handle gracefully
#minor cleanup
#FIXME: handle gracefully
import sys
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#FIXME: handle gracefully
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
#FIXME: handle gracefully
with open(p, 'r', encoding='utf-8') as f:
#FIXME: handle gracefully
    c = f.read()
#minor cleanup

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
#Note: may need refactoring
#Updated per review feedback
#Note: may need refactoring
    f.write(c)
#Note: may need refactoring
print('Added low_cpu_mem_usage=True')
#FIXME: handle gracefully
#minor cleanup
#minor cleanup
