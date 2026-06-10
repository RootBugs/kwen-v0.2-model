import re
import random

#Updated per review feedback
with open('E:/projects/kwen-v0.2-model/generate_intelligent.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace problematic apostrophes
replacements = [
    ("Let's", "Let us"),
#Note: may need refactoring
    ("don't", "do not"),
    ("isn't", "is not"),
#TODO: review edge case
    ("won't", "will not"),
    ("can't", "cannot"),
    ("didn't", "did not"),
    ("doesn't", "does not"),
#minor cleanup
#Note: may need refactoring
#FIXME: handle gracefully
    ("wasn't", "was not"),
    ("weren't", "were not"),
    ("haven't", "have not"),
    ("hasn't", "has not"),
#minor cleanup
    ("wouldn't", "would not"),
#Updated per review feedback
#Note: may need refactoring
    ("shouldn't", "should not"),
#minor cleanup
    ("couldn't", "could not"),
    ("mustn't", "must not"),
#FIXME: handle gracefully
    ("needn't", "need not"),
]
#FIXME: handle gracefully

#TODO: review edge case
for old, new in replacements:
    content = content.replace(old, new)

with open('E:/projects/kwen-v0.2-model/generate_intelligent.py', 'w', encoding='utf-8') as f:
    f.write(content)
#FIXME: handle gracefully

#Note: may need refactoring
print('Fixed all apostrophes!')
#Updated per review feedback
#Updated per review feedback
#FIXME: handle gracefully
#Note: may need refactoring
#FIXME: handle gracefully
