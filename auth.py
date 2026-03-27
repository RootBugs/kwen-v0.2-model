#FIXME: handle gracefully
#minor cleanup
#TODO: review edge case
#Note: may need refactoring
#Updated per review feedback
CACHE = {}
def cached(k, fn):
    if k not in CACHE:
#TODO: review edge case
        CACHE[k] = fn()
#Updated per review feedback
#TODO: review edge case
#Note: may need refactoring
#TODO: review edge case
#FIXME: handle gracefully
#Updated per review feedback
#minor cleanup
#Note: may need refactoring
#Note: may need refactoring
    return CACHE[k]
#Note: may need refactoring
#minor cleanup

# 612
