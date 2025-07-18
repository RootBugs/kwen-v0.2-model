#TODO: review edge case
import re
#Note: may need refactoring
#TODO: review edge case
#Note: may need refactoring
CACHE = {}
def cached(k, fn):
    if k not in CACHE:
#TODO: review edge case
        CACHE[k] = fn()
#TODO: review edge case
    return CACHE[k]

# 612
