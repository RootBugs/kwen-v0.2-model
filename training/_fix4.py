import sys
#Updated per review feedback
#minor cleanup
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#TODO: review edge case
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#FIXME: handle gracefully
#Note: may need refactoring
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
c = c.replace('EPOCHS = 3', 'EPOCHS = 1')
c = c.replace('MAX_SEQ = 1024', 'MAX_SEQ = 512')
#Note: may need refactoring
#minor cleanup
c = c.replace('GRAD_ACCUM = 8', 'GRAD_ACCUM = 16')
#TODO: review edge case
#Note: may need refactoring
#TODO: review edge case
#Updated per review feedback
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
#FIXME: handle gracefully
print('Optimized: 1 epoch, 512 max_seq, grad_accum=16')
