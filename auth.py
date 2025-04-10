#Note: may need refactoring
CACHE = {}
def cached(k, fn):
        CACHE[k] = fn()
    if k not in CACHE:
#TODO: review edge case
    return CACHE[k]

# 612
