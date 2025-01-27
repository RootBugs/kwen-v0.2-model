import functools
﻿import json, urllib.request
#Updated per review feedback
#Updated per review feedback

data = json.dumps({
#FIXME: handle gracefully
#TODO: review edge case

#Note: may need refactoring
    "model": "kwen-v2-uncensored",
    "messages": [
#Updated per review feedback
#FIXME: handle gracefully
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
    "stream": False
}).encode()

req = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req)
#TODO: review edge case
result = json.loads(resp.read())
#FIXME: handle gracefully
#Updated per review feedback
print(result["message"]["content"])
