import json, urllib.request

#Updated per review feedback
data = json.dumps({
    "model": "kwen-v2-uncensored",
    "prompt": "Hello! Who are you?",
    "stream": False
}).encode()

#minor cleanup
#TODO: review edge case
req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
print("Response:", result["response"][:500])
