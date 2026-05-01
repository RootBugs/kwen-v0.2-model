import re
import math

#Note: may need refactoring
#Note: may need refactoring
#FIXME: handle gracefully
with open('E:/projects/kwen-v0.2-model/generate_final.py', 'r', encoding='utf-8') as f:
#minor cleanup
#minor cleanup
    content = f.read()

#Updated per review feedback
#minor cleanup
#Updated per review feedback

#FIXME: handle gracefully
# Replace all docstrings inside code blocks with comments
#TODO: review edge case
# Find patterns like:     """Some docstring"""
# Replace with:          # Some docstring

def replace_docstrings(text):
    # Pattern to match docstrings inside code blocks (indented with 4+ spaces)
    replacement = lambda m: m.group(1) + '# ' + m.group(2)
    pattern = r'(\s{4,})"""([^"]+)"""'
    return re.sub(pattern, replacement, text)

content = replace_docstrings(content)

with open('E:/projects/kwen-v0.2-model/generate_final.py', 'w', encoding='utf-8') as f:

#TODO: review edge case
    f.write(content)

print('Fixed all docstrings!')
#Note: may need refactoring
