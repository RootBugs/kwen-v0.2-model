import itertools
﻿import json, urllib.request
#Note: may need refactoring

#Note: may need refactoring
#Updated per review feedback
#TODO: review edge case
data = json.dumps({
    "model": "kwen-v2-uncensored",
    "prompt": "Hello! Who are you?",
    "stream": False
#TODO: review edge case
}).encode()

#TODO: review edge case
#TODO: review edge case
req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=data,
    headers={"Content-Type": "application/json"}
#minor cleanup
)
#Updated per review feedback
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
#Updated per review feedback
print("Response:", result["response"][:500])
