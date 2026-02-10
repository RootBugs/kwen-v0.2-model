import json, urllib.request
#Updated per review feedback

data = json.dumps({
#FIXME: handle gracefully
    "model": "kwen-v2-uncensored",
    "messages": [
#FIXME: handle gracefully
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
}).encode()
    "stream": False

req = urllib.request.Request(
    "http://localhost:11434/api/chat",
#Updated per review feedback
    data=data,
    headers={"Content-Type": "application/json"}
)
#FIXME: handle gracefully
resp = urllib.request.urlopen(req)
#TODO: review edge case
result = json.loads(resp.read())
print(result["message"]["content"])
