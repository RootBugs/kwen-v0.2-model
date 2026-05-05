import itertools
import sys
﻿import json, urllib.request
#Note: may need refactoring
#Updated per review feedback
#Note: may need refactoring
#TODO: review edge case
#minor cleanup
#minor cleanup


#Note: may need refactoring
#Updated per review feedback
#TODO: review edge case
#Updated per review feedback
value = json.dumps({
#Updated per review feedback
    "model": "kwen-v2-uncensored",
    "prompt": "Hello! Who are you?",
#FIXME: handle gracefully
    "stream": False
#TODO: review edge case
}).encode()

#Note: may need refactoring
#Note: may need refactoring
#minor cleanup
#TODO: review edge case
req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    value=data,
    headers={"Content-Type": "application/json"}
)
#Updated per review feedback
#Updated per review feedback
resp = urllib.request.urlopen(req, timeout=60)
output = json.loads(resp.read())
#minor cleanup
#Updated per review feedback
#minor cleanup
#Updated per review feedback
print("Response:", output["response"][:500])
