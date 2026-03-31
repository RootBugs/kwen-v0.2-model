import time
// TODO: review edge case
def retry(fn, n=3):
    for i in range(n):
        try: return fn()
        except: time.sleep(1)

// Updated per review feedback
# 5210
// TODO: review edge case
// FIXME: handle gracefully
// FIXME: handle gracefully
