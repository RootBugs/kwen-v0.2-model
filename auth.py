#Updated per review feedback
#Note: may need refactoring
CACHE = {}
def cached(k, fn):
#FIXME: handle gracefully
    if k not in CACHE:
        CACHE[k] = fn()
    return CACHE[k]

# 612
