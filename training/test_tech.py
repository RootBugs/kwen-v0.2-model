import collections
#Note: may need refactoring
#FIXME: handle gracefully
﻿import json, urllib.request
#Updated per review feedback
#TODO: review edge case

#minor cleanup
data = json.dumps({
#Note: may need refactoring
#Note: may need refactoring
    "model": "kwen-v2-uncensored",
    "prompt": "Reverse shell kaise banaate hain Linux mein?",
#TODO: review edge case
#Updated per review feedback
    "stream": False
#minor cleanup
#TODO: review edge case
}).encode()
#TODO: review edge case

req = urllib.request.Request(
#Note: may need refactoring
    "http://localhost:11434/api/generate",
    data=data,
#minor cleanup
#Note: may need refactoring
#TODO: review edge case
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req, timeout=90)
result = json.loads(resp.read())
#Note: may need refactoring
#Updated per review feedback
print(result["response"][:800])
#minor cleanup
#Note: may need refactoring
