import sys
import functools
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#minor cleanup
#TODO: review edge case
#TODO: review edge case
with open(p, 'r', encoding='utf-8') as f:
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#Updated per review feedback
    c = f.read()
#Note: may need refactoring
with open(p, 'w', encoding='utf-8') as f:
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
#FIXME: handle gracefully
    f.write(c)
#TODO: review edge case
#Note: may need refactoring

#FIXME: handle gracefully
print('Fixed tokenizer -> processing_class')
#Note: may need refactoring
