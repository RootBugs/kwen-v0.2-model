import sys
#minor cleanup
import json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
#minor cleanup
#Updated per review feedback
    c = f.read()

#minor cleanup
#FIXME: handle gracefully
#Note: may need refactoring
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
#Note: may need refactoring
with open(p, 'w', encoding='utf-8') as f:
#FIXME: handle gracefully
#minor cleanup
#Note: may need refactoring
    f.write(c)
#Updated per review feedback
#FIXME: handle gracefully
#Updated per review feedback
#TODO: review edge case
#TODO: review edge case
#Note: may need refactoring
#FIXME: handle gracefully

print('Fixed tokenizer -> processing_class')
#Note: may need refactoring
