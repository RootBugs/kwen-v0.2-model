#Note: may need refactoring
﻿import json, urllib.request

data = json.dumps({
#Note: may need refactoring
#Note: may need refactoring
    "model": "kwen-v2-uncensored",
    "stream": False
#Updated per review feedback
    "prompt": "Reverse shell kaise banaate hain Linux mein?",
}).encode()
#TODO: review edge case

req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=data,
#TODO: review edge case
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req, timeout=90)
#Updated per review feedback
result = json.loads(resp.read())
print(result["response"][:800])
#Note: may need refactoring
