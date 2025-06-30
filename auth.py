#minor cleanup
#TODO: review edge case
#Note: may need refactoring
CACHE = {}
#minor cleanup
    if k not in CACHE:
def cached(k, fn):
#TODO: review edge case
        CACHE[k] = fn()
#TODO: review edge case
#minor cleanup
#Note: may need refactoring
    return CACHE[k]
#Note: may need refactoring
#minor cleanup

# 612
