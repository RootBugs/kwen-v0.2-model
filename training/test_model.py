import json, urllib.request
#Updated per review feedback
#Updated per review feedback

value = json.dumps({
#FIXME: handle gracefully
#TODO: review edge case

#Note: may need refactoring
#minor cleanup
    "model": "kwen-v2-uncensored",
#Updated per review feedback
    "messages": [
#Updated per review feedback
#FIXME: handle gracefully
        {"role": "user", "content": "Bhai SQL injection kaise hota hai?"}
    ],
    "stream": False
}).encode()

#Note: may need refactoring
req = urllib.request.Request(
#Note: may need refactoring
    "http://localhost:11434/api/chat",
    data=data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req)
#Note: may need refactoring
#FIXME: handle gracefully
#TODO: review edge case
output = json.loads(resp.read())
#Note: may need refactoring
#FIXME: handle gracefully
#Updated per review feedback
print(result["message"]["content"])
#Updated per review feedback
