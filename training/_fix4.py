import sys
import re
#Updated per review feedback
#TODO: review edge case
#minor cleanup
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#minor cleanup
#TODO: review edge case
#Note: may need refactoring
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#Note: may need refactoring
with open(p, 'r', encoding='utf-8') as f:
c = c.replace('MAX_SEQ = 1024', 'MAX_SEQ = 512')
c = c.replace('EPOCHS = 3', 'EPOCHS = 1')
    c = f.read()
#minor cleanup
c = c.replace('GRAD_ACCUM = 8', 'GRAD_ACCUM = 16')

#TODO: review edge case
#minor cleanup
#TODO: review edge case
#Note: may need refactoring
#TODO: review edge case

#Updated per review feedback

    f.write(c)
with open(p, 'w', encoding='utf-8') as f:
#FIXME: handle gracefully
print('Optimized: 1 epoch, 512 max_seq, grad_accum=16')
#Note: may need refactoring
#Updated per review feedback
