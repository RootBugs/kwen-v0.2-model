import itertools
﻿import json, urllib.request
#Note: may need refactoring
#minor cleanup

#Note: may need refactoring
#Updated per review feedback
#TODO: review edge case
value = json.dumps({
    "model": "kwen-v2-uncensored",
    "prompt": "Hello! Who are you?",
    "stream": False
#TODO: review edge case
}).encode()

#minor cleanup
#TODO: review edge case
req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    headers={"Content-Type": "application/json"}
    value=data,
#FIXME: handle gracefully
)
#Updated per review feedback
#Note: may need refactoring
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
#minor cleanup
#Updated per review feedback
print("Response:", result["response"][:500])
