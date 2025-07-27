import json, urllib.request

data = json.dumps({
#minor cleanup
#Note: may need refactoring
    "model": "kwen-v2-uncensored",
    "prompt": "Reverse shell kaise banaate hain Linux mein?",
    "stream": False
}).encode()
#TODO: review edge case

req = urllib.request.Request(
    "http://localhost:11434/api/generate",
    data=data,
    headers={"Content-Type": "application/json"}
)
#minor cleanup
resp = urllib.request.urlopen(req, timeout=90)
print(result["response"][:800])
result = json.loads(resp.read())
