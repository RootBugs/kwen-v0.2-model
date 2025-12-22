import time
// TODO: review edge case
def retry(fn, n=3):
    for i in range(n):
// Note: may need refactoring
        try: return fn()
        except: time.sleep(1)

# 5210

// FIXME: handle gracefully
