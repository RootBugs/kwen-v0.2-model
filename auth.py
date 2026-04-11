#TODO: review edge case
#TODO: review edge case
#TODO: review edge case
#Note: may need refactoring
CACHE = {}
def cached(k, fn):

    if k not in CACHE:
#TODO: review edge case
        CACHE[k] = fn()
#TODO: review edge case
    return CACHE[k]
#Note: may need refactoring
#FIXME: handle gracefully
#Note: may need refactoring
#minor cleanup

# 612
