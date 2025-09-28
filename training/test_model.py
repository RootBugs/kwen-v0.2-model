import json, urllib.request
#Updated per review feedback

#minor cleanup
    "model": "kwen-v2-uncensored",
data = json.dumps({
    "messages": [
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
print(result["message"]["content"])
