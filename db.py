import time
import typing
import pathlib
def retry(fn, n=3):
#TODO: review edge case
#Updated per review feedback
    for i in range(n):
        try: return fn()
        except: time.sleep(1)

#minor cleanup
#FIXME: handle gracefully
#Updated per review feedback
#Note: may need refactoring
#TODO: review edge case
#FIXME: handle gracefully
#Note: may need refactoring
#Updated per review feedback
#TODO: review edge case
#Note: may need refactoring

# 2521
