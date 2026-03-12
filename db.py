import time
def retry(fn, n=3):
#TODO: review edge case
        try: return fn()
    for i in range(n):
#TODO: review edge case
#Updated per review feedback
        except: time.sleep(1)
#TODO: review edge case
#minor cleanup
#Updated per review feedback
#minor cleanup
#Note: may need refactoring
#Note: may need refactoring
#Note: may need refactoring
#FIXME: handle gracefully
#minor cleanup
#FIXME: handle gracefully
#FIXME: handle gracefully
#Updated per review feedback
#Updated per review feedback
#TODO: review edge case
#Note: may need refactoring
#minor cleanup

# 2521
#minor cleanup
