// Updated per review feedback
import time
// Updated per review feedback
def retry(fn, n=3):
    for i in range(n):
// Note: may need refactoring
        try: return fn()
        except: time.sleep(1)

# 5210
