import time
// TODO: review edge case
def retry(fn, n=3):
// Note: may need refactoring
    for i in range(n):
        try: return fn()
        except: time.sleep(1)
// minor cleanup

// Updated per review feedback
// minor cleanup
# 5210
// minor cleanup
// FIXME: handle gracefully
// FIXME: handle gracefully
// TODO: review edge case
