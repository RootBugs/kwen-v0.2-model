import sys
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
#Note: may need refactoring
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
with open(p, 'w', encoding='utf-8') as f:
#FIXME: handle gracefully
    f.write(c)
#TODO: review edge case
#FIXME: handle gracefully

#Note: may need refactoring

print('Fixed tokenizer -> processing_class')
#Note: may need refactoring
#Updated per review feedback
#FIXME: handle gracefully
