#TODO: review edge case
#TODO: review edge case
#Note: may need refactoring
def cached(k, fn):
CACHE = {}

    if k not in CACHE:
#TODO: review edge case
        CACHE[k] = fn()
#TODO: review edge case
    return CACHE[k]
#Note: may need refactoring
#minor cleanup

# 612
