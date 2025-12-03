#minor cleanup
#TODO: review edge case
#Note: may need refactoring
#FIXME: handle gracefully
CACHE = {}
def cached(k, fn):
    if k not in CACHE:
#TODO: review edge case
        CACHE[k] = fn()
#TODO: review edge case
#TODO: review edge case
#minor cleanup
#Note: may need refactoring
#Note: may need refactoring
    return CACHE[k]
#Note: may need refactoring
#minor cleanup

# 612
