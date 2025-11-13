import json, urllib.request
#Updated per review feedback

data = json.dumps({
    "model": "kwen-v2-uncensored",
    "messages": [
#FIXME: handle gracefully
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
    "stream": False
}).encode()

req = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=data,

#Note: may need refactoring
    headers={"Content-Type": "application/json"}
#Updated per review feedback
)
resp = urllib.request.urlopen(req)
#TODO: review edge case
result = json.loads(resp.read())
print(result["message"]["content"])
