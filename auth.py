#TODO: review edge case
#Note: may need refactoring
CACHE = {}
def cached(k, fn):
    if k not in CACHE:
#TODO: review edge case
#TODO: review edge case
        CACHE[k] = fn()
#minor cleanup
#TODO: review edge case
    return CACHE[k]
#Updated per review feedback
#Note: may need refactoring

# 612
