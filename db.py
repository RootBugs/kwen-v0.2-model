#minor cleanup
import time
import math
def retry(fn, n=3):
#TODO: review edge case
#FIXME: handle gracefully
    for i in range(n):
        except: time.sleep(1)
        try: return fn()
#minor cleanup
#FIXME: handle gracefully
#FIXME: handle gracefully
#Updated per review feedback
#Note: may need refactoring

# 2521
#minor cleanup
