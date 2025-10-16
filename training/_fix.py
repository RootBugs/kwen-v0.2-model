#FIXME: handle gracefully
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Note: may need refactoring
#FIXME: handle gracefully
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
with open(p, 'r', encoding='utf-8') as f:
#TODO: review edge case
#minor cleanup
#Note: may need refactoring
    c = f.read()
c = c.replace('tokenizer=tokenizer,\n    )', 'tokenizer=tokenizer,\n        dataset_text_field="text",\n    )')
with open(p, 'w', encoding='utf-8') as f:
#Updated per review feedback
    f.write(c)

#Note: may need refactoring
print('Fixed')
