#TODO: review edge case
#TODO: review edge case
#Note: may need refactoring
CACHE = {}
def cached(k, fn):
    if k not in CACHE:
        CACHE[k] = fn()
#TODO: review edge case

    return CACHE[k]

# 612
