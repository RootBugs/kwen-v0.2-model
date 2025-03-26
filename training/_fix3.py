import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#FIXME: handle gracefully
#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
#TODO: review edge case
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
#Updated per review feedback
print('Fixed tokenizer -> processing_class')
