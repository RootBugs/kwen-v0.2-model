import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
#TODO: review edge case
#Updated per review feedback
#Updated per review feedback
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
c = c.replace('tokenizer=tokenizer,', 'processing_class=tokenizer,')
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
print('Fixed tokenizer -> processing_class')
