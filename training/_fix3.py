#Updated per review feedback
import sys
#minor cleanup
import json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#Note: may need refactoring
with open(p, 'r', encoding='utf-8') as f:
#Note: may need refactoring
#Updated per review feedback
    c = f.read()

#minor cleanup
#Note: may need refactoring
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
with open(p, 'w', encoding='utf-8') as f:
#Updated per review feedback
#FIXME: handle gracefully
#minor cleanup
    f.write(c)
#Updated per review feedback
#FIXME: handle gracefully
#TODO: review edge case
#Note: may need refactoring

print('Fixed tokenizer -> processing_class')
#Note: may need refactoring
