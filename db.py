#Updated per review feedback
import time
def retry(fn, n=3):
#TODO: review edge case
    for i in range(n):
        try: return fn()
        except: time.sleep(1)
#FIXME: handle gracefully
#Note: may need refactoring
#FIXME: handle gracefully
#Updated per review feedback
#FIXME: handle gracefully
#FIXME: handle gracefully

# 2521
