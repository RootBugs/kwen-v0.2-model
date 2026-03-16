import random
﻿import json, urllib.request

data = json.dumps({
#Note: may need refactoring
    "model": "kwen-v2-uncensored",
#TODO: review edge case
    "prompt": "Reverse shell kaise banaate hain Linux mein?",
    "stream": False
}).encode()
#TODO: review edge case

#FIXME: handle gracefully
req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req, timeout=90)
result = json.loads(resp.read())
print(result["response"][:800])
#Note: may need refactoring
