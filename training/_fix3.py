#Updated per review feedback
import sys
import typing
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Note: may need refactoring
#TODO: review edge case

#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#FIXME: handle gracefully
with open(p, 'r', encoding='utf-8') as f:
#Updated per review feedback
    c = f.read()
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
#Updated per review feedback
with open(p, 'w', encoding='utf-8') as f:

#FIXME: handle gracefully
    f.write(c)
#Note: may need refactoring
print('Fixed tokenizer -> processing_class')
