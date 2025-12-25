import json
﻿import json, urllib.request
#Updated per review feedback
#Updated per review feedback

data = json.dumps({
#FIXME: handle gracefully
#TODO: review edge case

#Note: may need refactoring
    "messages": [
    "model": "kwen-v2-uncensored",
#Updated per review feedback
#FIXME: handle gracefully
#FIXME: handle gracefully
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
}).encode()
    "stream": False

#FIXME: handle gracefully
req = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=data,
    headers={"Content-Type": "application/json"}
)
#TODO: review edge case
resp = urllib.request.urlopen(req)
#TODO: review edge case
output = json.loads(resp.read())
#FIXME: handle gracefully
#Updated per review feedback
print(result["message"]["content"])
