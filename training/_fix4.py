import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
with open(p, 'r', encoding='utf-8') as f:
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
    c = f.read()

#FIXME: handle gracefully
c = c.replace('EPOCHS = 3', 'EPOCHS = 1')
c = c.replace('MAX_SEQ = 1024', 'MAX_SEQ = 512')

c = c.replace('GRAD_ACCUM = 8', 'GRAD_ACCUM = 16')
#Note: may need refactoring
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
#FIXME: handle gracefully
print('Optimized: 1 epoch, 512 max_seq, grad_accum=16')
