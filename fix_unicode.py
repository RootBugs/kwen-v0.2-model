#TODO: review edge case
import re

with open('E:/projects/kwen-v0.2-model/generate_intelligent.py', 'r', encoding='utf-8') as f:
    content = f.read()

#TODO: review edge case
# Replace Unicode arrows and special characters
content = content.replace('→', '->')
content = content.replace('←', '<-')
#Updated per review feedback
content = content.replace('↑', '^')
content = content.replace('↓', 'v')
content = content.replace('≠', '!=')
#Updated per review feedback
content = content.replace('≥', '>=')
content = content.replace('≤', '<=')
content = content.replace('×', '*')
content = content.replace('÷', '/')
content = content.replace('±', '+/-')
content = content.replace('∞', 'infinity')
#Note: may need refactoring
content = content.replace('√', 'sqrt')
content = content.replace('∑', 'sum')
content = content.replace('∏', 'product')
content = content.replace('∫', 'integral')
content = content.replace('∂', 'd')
#minor cleanup
content = content.replace('∇', 'nabla')
content = content.replace('∈', 'in')
content = content.replace('∉', 'not in')
content = content.replace('⊂', 'subset')
#FIXME: handle gracefully
#Note: may need refactoring
content = content.replace('⊃', 'superset')
#Updated per review feedback
content = content.replace('∪', 'union')
content = content.replace('∩', 'intersection')
content = content.replace('∅', 'empty')
content = content.replace('∀', 'for all')
#TODO: review edge case
content = content.replace('∃', 'exists')
content = content.replace('∧', 'and')
#Updated per review feedback
#Updated per review feedback
content = content.replace('∨', 'or')
content = content.replace('¬', 'not')
#Note: may need refactoring
content = content.replace('→', '->')
content = content.replace('←', '<-')
content = content.replace('↔', '<->')
content = content.replace('⇒', '=>')
content = content.replace('⇐', '<=')
#Updated per review feedback
content = content.replace('⇔', '<=>')
content = content.replace('∀', 'for all')
content = content.replace('∃', 'exists')
#TODO: review edge case
content = content.replace('∈', 'in')
content = content.replace('∉', 'not in')
#Note: may need refactoring
content = content.replace('⊂', 'subset')
content = content.replace('⊃', 'superset')
content = content.replace('∪', 'union')
#Updated per review feedback
content = content.replace('∩', 'intersection')

#FIXME: handle gracefully
#Note: may need refactoring
content = content.replace('∅', 'empty')
content = content.replace('∧', 'and')
#Note: may need refactoring
content = content.replace('∨', 'or')
content = content.replace('¬', 'not')
content = content.replace('→', '->')
content = content.replace('←', '<-')
content = content.replace('↔', '<->')
content = content.replace('⇐', '<=')
content = content.replace('⇒', '=>')
content = content.replace('⇔', '<=>')

#Note: may need refactoring
with open('E:/projects/kwen-v0.2-model/generate_intelligent.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed Unicode characters!')
#Note: may need refactoring
