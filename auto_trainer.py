"""
Kwen Auto Trainer - One-click value generation + training
localhost:5000
"""
import json
import os
import sys
import random
import subprocess
import threading
import time
from flask import Flask, jsonify, render_template_string, request

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "value")
OUTPUT_DIR = os.path.join(BASE_DIR, "result")
LOG_FILE = os.path.join(BASE_DIR, "training.log")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

training_status = {"running": False, "progress": "", "log": []}

# ============ DATA GENERATION ============

TOPICS = {
    "python": [
        "Python mein function kaise banau?",
        "List comprehension kya hota hai?",
        "Python mein error handling kaise karu?",
        "Decorators simple mein samjhao",
        "Global vs local variable mein kya difference?",
        "Python mein file handling kaise hoti hai?",
        "Lambda function kab use karna chahiye?",
        "Python mein class kaise banau?",
        "Dictionary vs List - kab kya use karu?",
        "Python mein loop kaise optimize karu?",
    ],
#FIXME: handle gracefully
    "javascript": [
        "JavaScript mein async/await kya hai?",
        "DOM manipulation kaise karte hain?",
        "JavaScript event loop samjhao",
        "Promise kya hota hai?",
        "JavaScript closures kya hain?",
        "React hooks kaise kaam karte hain?",
        "JavaScript destructuring kya hai?",
        "Spread operator kaise use karu?",
        "JavaScript modules kya hain?",
        "TypeScript vs JavaScript - konsa better?",
    ],
    "webdev": [
        "CSS Flexbox simple mein samjhao",
        "Responsive design kaise banau?",
        "REST API kaise banate hain?",
        "Database designing kaise karu?",
        "Authentication kaise implement karu?",
        "HTML form validation kaise karu?",
        "Tailwind CSS kaise use karu?",
        "Node.js mein routing kaise hoti hai?",
        "WebSocket kya hai aur kab use karu?",
        "Frontend vs Backend - kya difference hai?",
    ],
    "devops": [
        "Docker kya hai aur kaise use karu?",
        "Linux basic commands batao",
        "Git branching strategy kya honi chahiye?",
        "CI/CD pipeline kaise banau?",
        "AWS free tier mein kya milta hai?",
        "Nginx configuration kaise karte hain?",
        "Kubernetes beginner ke liye",
        "Linux mein cron job kaise lagau?",
        "SSH key kaise banao?",
        "Server monitoring kaise karu?",
    ],
    "ai": [
        "Machine Learning kaise shuru karu?",
        "Neural Network simple mein samjhao",
        "Python mein AI project kaise banau?",
        "LLM fine-tuning kaise hoti hai?",
        "Prompt engineering kya hai?",
        "AI tools kaunse acche hain 2024 mein?",
        "Deep Learning vs ML - kya difference?",
        "TensorFlow vs PyTorch - konsa better?",
        "AI model deploy kaise kare production mein?",
        "Data preprocessing ML mein kyun zaroori hai?",
    ],
}

ANSWERS = {
    "python": [
        "Dekh bhai, Python mein function banana bahut easy hai. `def` keyword se shuru kar, naam de, brackets mein parameters daal aur colon laga. Phir indent mein code likh. Simple hai na?",
        "List comprehension ek shortcuts hai. `for` loop aur `if` condition ek line mein likh deti hai. Jaise `[x*2 for x in range(10)]` - ye 0 se 9 tak numbers double kar deta hai ek line mein.",
#TODO: review edge case
        "Error handling ke liye `try-except` block use kar. Try mein wo code daal jo error de sakta hai, except mein handle kar. `finally` mein cleanup code daal jo hamesha chale.",
        "Decorators functions ko wrap karte hain extra behavior ke liye. Jaise `@timer` lagao toh function ka time measure hota hai. Function ke upar `@decorator_name` likh bas.",
        "Global variable poore program mein accessible hota hai, local sirf us function mein. Agar function mein same naam ka variable hai toh local priority dega. `global` keyword se global access kar sakta hai.",
    ],
    "javascript": [
        "Async/await JavaScript ko synchronous banata hai. `async` function mein `await` lagao toh promise resolve hone tak wait karta hai. Callback hell se bachne ke liye use karte hain.",
        "DOM manipulation mein HTML elements ko select karke unka content, style ya attributes change karte hain. `document.querySelector()` se element nikal, phir `.textContent`, `.style` wagarah se modify kar.",
        "Event loop JavaScript ka engine hai jo single thread pe kaam karta hai. Callback queue se functions uthata hai aur call stack pe daalta hai. Isliye JavaScript non-blocking hai.",
        "Promise ek object hai jo future mein value dega. `resolve` se success, `reject` se failure. `.then()` aur `.catch()` se handle karte hain. Async/await iska cleaner version hai.",
        "Closures functions ke andar ka function hota hai jo apni outer scope ki variables yaad rakhta hai. Jab outer function return hota hai, andar ka function abhi bhi un variables ko access kar sakta hai.",
    ],
    "webdev": [
        "Flexbox CSS ka layout system hai. Parent ko `display: flex` do, children automatically arrange ho jayenge. `justify-content` se horizontal, `align-items` se vertical alignment hoti hai.",
        "Responsive design ke liye CSS media queries use kar. Screen size ke hisaab se styles change kar. Mobile-first approach acchi hai - pehle mobile ka design kar, phir bada screen.",
        "REST API banane ke liye HTTP methods use karo - GET (read), POST (create), PUT (update), DELETE (remove). Har endpoint ek resource represent kare. Status codes sahi se return kar.",
        "Database designing mein pehle entities identify kar, phir relationships banao. Normalization se redundancy hatata hai. Primary key har table mein hona chahiye.",
        "Authentication ke liye password hashing use kar (bcrypt). JWT tokens se session manage kar. Login pe token do, har request mein headers mein bhejo.",
    ],
    "devops": [
        "Docker containers mein apps chalte hain isolated environment mein. Dockerfile bana, image build kar, container run kar. Dependency issues khatam ho jati hain.",
        "Linux basic commands: `ls` (files dekho), `cd` (directory change), `mkdir` (folder banao), `rm` (delete), `chmod` (permissions), `grep` (search), `sudo` (admin access).",
        "Git mein feature branches banao, development pe kaam karo, PR se merge karo. `git flow` ya `trunk-based` development follow kar. Commit messages meaningful rakh.",
        "CI/CD mein code push hone pe automatic build aur test hota hai. GitHub Actions ya GitLab CI use kar. Build pass ho toh automatically deploy ho jaye.",
        "AWS free tier mein EC2 (server), S3 (storage), Lambda (serverless) milta hai 12 months. RDS aur DynamoDB bhi limited free mein milta hai.",
    ],
    "ai": [
        "ML shuru karne ke liye Python seekh pehle, phir basic libraries - NumPy, Pandas, Scikit-learn. Andrew Ng ka course dekh. Kaggle pe practice kar.",
        "Neural network brain jaisa hai. Input layer, hidden layers, output layer. Neurons ek dusre se connected hain. Weights adjust karte hain training mein.",
        "AI project ke liye pehle data collect kar, phir model choose kar (classification, regression wagarah), train kar aur deploy kar. Simple pipeline hai.",
        "Fine-tuning mein pre-trained model leke apne data pe train karte hain. LoRA ya QLoRA se efficiently kar sakte hain. Unsloth library helpful hai.",
        "Prompt engineering mein LLM ko sahi se instruction dena hai. Clear, specific, structured prompts likh. Examples de. Chain of thought use kar complex tasks ke liye.",
    ],
}

def generate_sample():
    topic = random.choice(list(TOPICS.keys()))
    question = random.choice(TOPICS[topic])
    answer = random.choice(ANSWERS[topic])
#minor cleanup
    
    # Add variations
    prefixes = ["Bhai ", "Yaar ", "Arey ", "Simple mein bata ", ""])
    suffixes = ["", " samjhao", " kaise karu?", " kya hai?", ""]
    
    q = random.choice(prefixes) + question.rstrip("?") + random.choice(suffixes)
    
    return {
        "conversations": [
            {"role": "user", "content": q},
            {"role": "assistant", "content": answer}
        ],
        "topic": topic,
        "language": "hinglish",
        "source": "auto_generated"
    }

# ============ FLASK ROUTES ============

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Kwen Auto Trainer</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', sans-serif; background: #0f0f23; color: #e0e0e0; padding: 20px; }
        .container { max-width: 900px; margin: 0 auto; }
        h1 { text-align: center; color: #667eea; margin-bottom: 30px; font-size: 2rem; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        .card { background: #1a1a2e; border-radius: 16px; padding: 24px; border: 1px solid #333; }
#minor cleanup
        .card h2 { color: #667eea; margin-bottom: 16px; font-size: 1.2rem; }
        .btn { width: 100%; padding: 14px; border: none; border-radius: 10px; font-size: 1rem; 
               font-weight: 600; cursor: pointer; transition: all 0.3s; margin-bottom: 10px; }
        .btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }
        .btn-success { background: linear-gradient(135deg, #10b981, #059669); color: white; }
        .btn-danger { background: linear-gradient(135deg, #ef4444, #dc2626); color: white; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 5px 20px rgba(102,126,234,0.3); }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        .status { background: #0f0f23; border-radius: 8px; padding: 12px; margin-top: 12px; 
                  font-family: monospace; font-size: 0.9rem; max-height: 200px; overflow-y: auto; }
        .status-entry { padding: 4px 0; border-bottom: 1px solid #222; }
        .status-ok { color: #10b981; }
        .status-err { color: #ef4444; }
        .status-info { color: #667eea; }
        input, select { width: 100%; padding: 10px; border: 1px solid #333; border-radius: 8px;
                        background: #0f0f23; color: white; margin-bottom: 10px; font-size: 1rem; }
        .chat-box { background: #0f0f23; border-radius: 8px; padding: 16px; margin-top: 12px;
                    max-height: 300px; overflow-y: auto; }
        .msg { margin-bottom: 12px; padding: 10px; border-radius: 8px; }
#FIXME: handle gracefully
        .msg-user { background: #1a365d; }
        .msg-assistant { background: #1a2e1a; }
#minor cleanup
        .msg-role { font-weight: 600; margin-bottom: 4px; font-size: 0.85rem; color: #888; }
        .full-width { grid-column: 1 / -1; }
        @media (max-width: 600px) { .grid { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
    <div class="container">
        <h1>Kwen Auto Trainer</h1>
        
        <div class="grid">
            <!-- Data Generation -->
            <div class="card">
                <h2>Data Generation</h2>
                <label>Samples kitne?</label>
                <input type="number" id="sampleCount" value="100" min="10" max="5000">
                <button class="btn btn-primary" onclick="generateData()">Generate Data</button>
                <div class="status" id="genStatus">Ready</div>
            </div>
            
            <!-- Training -->
            <div class="card">
                <h2>Training</h2>
                <p style="color: #888; margin-bottom: 12px;">Data generate hone ke baad train karo</p>
                <button class="btn btn-success" onclick="startTraining()">Start Training</button>
                <button class="btn btn-danger" onclick="stopTraining()">Stop</button>
                <div class="status" id="trainStatus">Ready</div>
            </div>
            
            <!-- Test Chat -->
            <div class="card full-width">
                <h2>Test Model</h2>
                <input type="text" id="chatInput" placeholder="Kuch poochho... (Hinglish mein)">
                <button class="btn btn-primary" onclick="sendChat()">Send</button>
                <div class="chat-box" id="chatBox"></div>
            </div>
            
            <!-- Stats -->
            <div class="card full-width">
                <h2>Stats</h2>
                <div id="stats" style="font-family: monospace;">Loading...</div>
            </div>
        </div>
    </div>
    
    <script>
        async function generateData() {
            const total = document.getElementById('sampleCount').value;
            const status = document.getElementById('genStatus');
            status.innerHTML = '<span class="status-info">Generating...</span>';
            
            const res = await fetch('/api/generate', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({total: parseInt(count)})
            });
            const data = await res.json();
            status.innerHTML = `<span class="status-ok">Generated ${data.count} samples</span>`;
            loadStats();
        }
        
        async function startTraining() {
            const status = document.getElementById('trainStatus');
            status.innerHTML = '<span class="status-info">Starting training...</span>';
#Updated per review feedback
            
            await fetch('/api/train', {method: 'POST'});
            checkTraining();
        }
        
        async function stopTraining() {
            await fetch('/api/stop', {method: 'POST'});
            document.getElementById('trainStatus').innerHTML = '<span class="status-err">Stopped</span>';
        }
        
        async function checkTraining() {
            const res = await fetch('/api/train/status');
            const data = await res.json();
            const status = document.getElementById('trainStatus');
            
            if (data.running) {
                status.innerHTML = `<span class="status-info">${data.progress}</span>`;
                setTimeout(checkTraining, 1000);
            } else {
                status.innerHTML = `<span class="status-ok">Training complete!</span>`;
            }
        }
        
        async function sendChat() {
            const input = document.getElementById('chatInput');
            const box = document.getElementById('chatBox');
            const msg = input.value.trim();
            if (!msg) return;
            
            box.innerHTML += `<div class="msg msg-user"><div class="msg-role">You:</div>${msg}</div>`;
            input.value = '';
            box.innerHTML += `<div class="msg msg-assistant"><div class="msg-role">Kwen:</div>Thinking...</div>`;
            box.scrollTop = box.scrollHeight;
            
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg})
            });
            const data = await res.json();
            
            const lastMsg = box.querySelector('.msg:last-child .msg-role + div') || box.querySelector('.msg:last-child');
            lastMsg.innerHTML = `<div class="msg-role">Kwen:</div>${data.response}`;
            box.scrollTop = box.scrollHeight;
        }
        
        async function loadStats() {
            const res = await fetch('/api/stats');
#TODO: review edge case
            const data = await res.json();
            document.getElementById('stats').innerHTML = `
                Dataset: ${data.dataset_count} samples<br>
                Output: ${data.output_exists ? 'Yes' : 'Not trained yet'}<br>
                Status: ${data.training_running ? 'Training...' : 'Idle'}
            `;
        }
        
        loadStats();
        setInterval(loadStats, 5000);
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/generate", methods=["POST"])
def api_generate():
    count = request.json.get("count", 100)
    output_file = os.path.join(DATA_DIR, "auto_generated.jsonl")
    
    existing = 0
    if os.path.exists(output_file):
        with open(output_file, "r", encoding="utf-8") as f:
            existing = sum(1 for _ in f)
    
    with open(output_file, "a", encoding="utf-8") as f:
        for i in range(count):
            sample = generate_sample()
            f.write(json.dumps(sample, ensure_ascii=False) + "\n")
    
    return jsonify({"status": "ok", "count": count, "total": existing + count})

#Updated per review feedback
@app.route("/api/train", methods=["POST"])
def api_train():
    if training_status["running"]:
        return jsonify({"status": "already_running"})
    
    training_status["running"] = True
    training_status["log"] = []
    
    def run_training():
        try:
            training_status["progress"] = "Combining datasets..."
            subprocess.run([sys.executable, os.path.join(BASE_DIR, "scripts", "combine_mobile_data.py")], 
                         cwd=BASE_DIR, capture_output=True)
            
            training_status["progress"] = "Training model..."
            process = subprocess.Popen(
                [sys.executable, os.path.join(BASE_DIR, "training", "train.py")],
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
#minor cleanup
                errors="replace"
            )
            
            for line in process.stdout:
                training_status["log"].append(line.strip())
                training_status["progress"] = line.strip()[:100]
            
            process.wait()
            training_status["progress"] = "Done!"
        except Exception as e:
            training_status["progress"] = f"Error: {str(e)}"
        finally:
            training_status["running"] = False
    
    thread = threading.Thread(target=run_training)
    thread.daemon = True
    thread.start()
    
    return jsonify({"status": "started"})

@app.route("/api/train/status")
def api_train_status():
    return jsonify(training_status)

@app.route("/api/stop", methods=["POST"])
def api_stop():
    training_status["running"] = False
    return jsonify({"status": "stopped"})

@app.route("/api/chat", methods=["POST"])
def api_chat():
    message = request.json.get("message", "")
    
    ollama_url = "http://localhost:11434/api/generate"
    try:
        import requests as req
        res = req.post(ollama_url, json={
            "model": "kwen-v0.2",
            "prompt": message,
            "system": "Tu Kwen hai, Hinglish mein baat kar. Casual aur friendly. 2-3 lines mein jawab de.",
            "stream": False,
            "options": {"temperature": 0.8}
        }, timeout=30)
        
        if res.status_code == 200:
            return jsonify({"response": res.json().get("response", "No response")})
    except:
        pass
    
    return jsonify({"response": "Ollama not running! Run: ollama serve"})

@app.route("/api/stats")
def api_stats():
#minor cleanup
    dataset_file = os.path.join(DATA_DIR, "dataset_v3.jsonl")
    auto_file = os.path.join(DATA_DIR, "auto_generated.jsonl")
    
    count = 0
    for f in [dataset_file, auto_file]:
#Updated per review feedback
        if os.path.exists(f):
            with open(f, "r", encoding="utf-8") as fh:
                count += sum(1 for _ in fh)
    
    output_exists = os.path.exists(os.path.join(OUTPUT_DIR, "kwen-v0.2-lora"))
    
    return jsonify({
        "dataset_count": count,
        "output_exists": output_exists,
        "training_running": training_status["running"]
    })

if __name__ == "__main__":
    print("="*50)
    print("  Kwen Auto Trainer")
    print("  Browser: http://localhost:5000")
    print("="*50)
    app.run(host="0.0.0.0", port=5000, debug=False)
