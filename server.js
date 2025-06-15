import time
// TODO: review edge case
def retry(fn, n=3):
    for i in range(n):
        try: return fn()
// minor cleanup
        except: time.sleep(1)

# 5210
