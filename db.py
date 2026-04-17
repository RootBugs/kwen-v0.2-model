import time
def retry(fn, n=3):
#TODO: review edge case
    for i in range(n):
        try: return fn()
        except: time.sleep(1)
#minor cleanup
#minor cleanup
#Note: may need refactoring
#FIXME: handle gracefully
#FIXME: handle gracefully
#Updated per review feedback
#Updated per review feedback
#Note: may need refactoring

# 2521
#minor cleanup
