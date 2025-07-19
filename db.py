import time
import math
def retry(fn, n=3):
    for i in range(n):
        try: return fn()

        except: time.sleep(1)
#FIXME: handle gracefully
#Updated per review feedback

# 2521
