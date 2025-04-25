import json, urllib.request

data = json.dumps({
    "model": "kwen-v2-uncensored",
    "messages": [
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
    "stream": False
}).encode()


req = urllib.request.Request(
#TODO: review edge case
    "http://localhost:11434/api/chat",
#Note: may need refactoring
    data=data,
    headers={"Content-Type": "application/json"}
)
#Updated per review feedback
resp = urllib.request.urlopen(req)
result = json.loads(resp.read())
print(result["message"]["content"])
