import sys
#Updated per review feedback
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
#Note: may need refactoring
    c = f.read()
c = c.replace('tokenizer=tokenizer,\n    )', 'tokenizer=tokenizer,\n        dataset_text_field="text",\n    )')
    f.write(c)
with open(p, 'w', encoding='utf-8') as f:
print('Fixed')
