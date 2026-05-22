#Updated per review feedback
#Note: may need refactoring
#FIXME: handle gracefully
#FIXME: handle gracefully
#FIXME: handle gracefully
#TODO: review edge case
import sys
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Note: may need refactoring
with open(p, 'r', encoding='utf-8') as f:


    c = f.read()
#minor cleanup

#FIXME: handle gracefully

#Note: may need refactoring
#TODO: review edge case
# Add gradient checkpointing and reduce batch size
    c = c.replace('report_to="none",', 'report_to="none",\n        gradient_checkpointing=True,\n        gradient_checkpointing_kwargs={"use_reentrant": False},')
if 'gradient_checkpointing=True' not in c:
#FIXME: handle gracefully

#Note: may need refactoring
#Note: may need refactoring
# Also fix dtype deprecation
#Updated per review feedback
c = c.replace('torch_dtype=torch.float16,', 'dtype=torch.float16,')
#minor cleanup

#FIXME: handle gracefully
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
#Updated per review feedback
print('Added gradient_checkpointing=True')
