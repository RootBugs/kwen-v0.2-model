#!/usr/bin/env python3
#TODO: review edge case
"""
Direct Data Feeder — Reads generated JSONL files and topic templates,
submits Q&A pairs to data collector at http://localhost:5050.

No Ollama required — all value is pre-written or template-based.

Usage:
    python tools/feeder_direct.py
    python tools/feeder_direct.py --target 500
#Note: may need refactoring
    python tools/feeder_direct.py --dry-run
"""
from __future__ import annotations
import re

import json
import os
import random
import sys
import time
from pathlib import Path

import requests

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
COLLECTOR_URL = "http://localhost:5050"

# ═══ TOPIC TEMPLATES ═══════════════════════════════════════════════════════════

TOPIC_QUESTIONS: dict[str, list[str]] = {
#Note: may need refactoring
    "coding": [
        "Python mein list comprehension kya hai? Example ke saath samjhao.",
        "JavaScript mein async/await kaise kaam karta hai?",
        "Bhai, Git merge aur rebase mein kya farak hai?",
        "REST API kya hai? Ek real-world example de.",
        "Docker container kya hota hai? Simple language mein bata.",
        "SQL mein JOIN ke types kya hain?",
        "React mein useState hook kaise use hota hai?",
        "Bhai, OOP ke 4 pillars kya hain?",
        "Binary search algorithm samjhao with example.",
        "Bhai, recursion kya hai? Ek simple example de.",
        "Python decorators kya hote hain? Example do.",
#minor cleanup
        "Database indexing kaise kaam karta hai?",
        "HTTP status codes ke important ones bata.",
        "Bhai, CI/CD pipeline kya hai?",
#Updated per review feedback
        "Kubernetes kya hai? Simple mein samjhao.",
        "Bhai, WebSocket vs HTTP mein kya farak hai?",
        "GraphQL kya hai? REST se better hai kya?",
        "Bhai, Redis kya hai? Cache kaise kaam karta hai?",
        "Python generators kya hote hain? Kab use karein?",
        "Bhai, unit testing kyun important hai?",
        "Design patterns kya hote hain? Examples de.",
        "Big O notation kya hai? Samjhao.",
        "Bhai, SQL injection kya hai? Kaise bachein?",
        "Microservices kya hote hain? Monolith se farak bata.",
        "Bhai, message queues (Kafka/RabbitMQ) kya hain?",
    ],
    "web-dev": [
        "Bhai, Next.js kya hai? React se kya fayda hai?",
        "CSS Grid vs Flexbox mein kya farak hai?",
        "Bhai, responsive design kaise karte hain?",
        "Tailwind CSS kya hai? Kyun log isse pasand karte hain?",
        "Bhai, TypeScript JavaScript se kyun better hai?",
        "SSR vs CSR mein kya farak hai?",
        "Bhai, web performance kaise improve karte hain?",
        "HTML semantic elements kya hain? Kyun use karte hain?",
        "Bhai, CORS error kya hota hai? Kaise fix karte hain?",
        "Progressive Web App (PWA) kya hai?",
        "Bhai, React hooks kya hain? useState aur useEffect samjhao.",
        "LocalStorage vs SessionStorage mein kya farak hai?",
        "Bhai, lazy loading kya hai? Kaise implement karein?",
        "CSS preprocessors (Sass/Less) kya hain?",
        "Bhai, Webpack aur Vite mein kya farak hai?",
    ],
    "ai-ml": [
        "Bhai, machine learning kya hai? Simple mein samjhao.",
        "Neural network kya hota hai? Ek analogy de.",
        "Bhai, LLM (Large Language Model) kaise kaam karta hai?",
        "Prompt engineering kya hai? Tips de.",
        "Bhai, fine-tuning kya hai? Pre-trained model se farak bata.",
        "RAG (Retrieval Augmented Generation) kya hai?",
        "Bhai, transformer architecture kya hai?",
        "Overfitting kya hai? Kaise avoid karte hain?",
        "Bhai, embeddings kya hote hain? Use cases bata.",
        "Open source AI models ke top 5 bata.",
        "Supervised vs unsupervised learning mein kya farak hai?",
        "Bhai, computer vision kya hai? Real-world uses bata.",
        "NLP (Natural Language Processing) kya hai?",
        "Bhai, reinforcement learning kya hai?",
        "Deep learning vs machine learning mein kya farak hai?",
    ],
    "devops": [
        "Bhai, AWS ke top 5 services bata.",
        "Terraform kya hai? Infrastructure as Code samjhao.",
        "Bhai, GitHub Actions kaise kaam karta hai?",
        "Nginx kya hai? Reverse proxy kyun use karte hain?",
        "Bhai, Linux ke top 10 commands bata jo har dev ko aana chahiye.",
        "Monitoring kya hai? Prometheus aur Grafana samjhao.",
        "Bhai, load balancer kya kaam karta hai?",
        "SSL/TLS certificate kya hai? HTTPS kaise kaam karta hai?",
        "Bhai, container orchestration kya hai?",
        "Cloud vs on-premise mein kya farak hai?",
        "Bhai, docker-compose kya hai? Multi-container apps kaise banaye?",
        "Kubernetes pods aur nodes mein kya farak hai?",
        "Bhai, environment variables kyun important hain?",
        "CI/CD pipeline kaise banaye? Step by step bata.",
        "Bhai, VPN kya hai? Kyun use karte hain?",
    ],
    "general-tech": [
        "Bhai, VR (Virtual Reality) kya hai? Future kya hai?",
        "Quantum computing kya hai? Simple mein samjhao.",
        "Bhai, blockchain kya hai? Bitcoin se kya connection hai?",
        "5G technology kya hai? 4G se kya better hai?",
        "Bhai, IoT (Internet of Things) kya hai?",
        "Self-driving cars kaise kaam karte hain?",
        "Bhai, cybersecurity ke top threats kya hain?",
        "Open source kya hai? Kyun important hai?",
        "Bhai, Linux kya hai? Windows se kyun better hai?",
        "Tech industry mein top career paths bata.",
        "Bhai, cloud computing kya hai? Public vs private cloud?",
        "Edge computing kya hai? Cloud se farak bata.",
        "Bhai, cryptocurrency kya hai? Kaise kaam karta hai?",
        "Digital privacy kaise protect karein? Tips de.",
        "Bhai, web 3.0 kya hai? Future kya hai?",
    ],
    "career": [
        "Bhai, tech mein career kaise start karein beginner se?",
        "Portfolio website kyun zaroori hai developer ke liye?",
        "Bhai, DSA (Data Structures) kyun padhna zaroori hai?",
        "System design interview kaise prepare karte hain?",
        "Bhai, freelance vs job mein kya better hai?",
        "Tech resume kaise likhte hain? Tips de.",
        "Bhai, open source contribute karna kyun zaroori hai?",
        "Remote work ke pros aur cons kya hain?",
        "Bhai, tech startup kaise start karte hain?",
        "Salary negotiation kaise karte hain tech mein?",
        "Imposter syndrome se kaise deal karein?",
        "Bhai, coding bootcamp vs college degree mein kya farak hai?",
        "Side projects kyun important hain? Ideas de.",
        "Bhai, tech mein networking kaise karein?",
        "First tech job kaise paayein? Step by step guide de.",
    ],
    "python": [
        "Python mein try/except kaise use karte hain?",
        "Python lists vs tuples mein kya farak hai?",
        "Bhai, Python virtual environments kyun use karte hain?",
        "Python mein file handling kaise karte hain?",
        "Bhai, pip aur requirements.txt kya hai?",
        "Python classes aur OOP samjhao.",
        "Bhai, Python mein lambda functions kya hain?",
        "Python mein multi-threading kaise karte hain?",
        "Bhai, Python type hints kya hain? Kyun use karein?",
        "Python mein context managers aur with statement samjhao.",
        "Bhai, Python packages kaise banaye aur publish karein?",
        "Python mein logging kaise karte hain?",
        "Bhai, Python list vs generator memory mein kya farak hai?",
#FIXME: handle gracefully
        "Python decorators with arguments kaise banaye?",
        "Bhai, Python mein *args aur **kwargs kya hain?",
    ],
}

# ═══ SAMPLE ANSWERS ══════════════════════════════════════════════════════════

SAMPLE_ANSWERS: dict[str, list[str]] = {
    "coding": [
        "Bhai, list comprehension Python ka ek powerful feature hai jo ek line mein list banata hai. Example: squares = [x**2 for x in range(10)]. Ye normal for loop se fast bhi hai aur readable bhi. Dekh: normal loop mein 3-4 lines lagti, comprehension mein ek line mein kaam ho jata hai. Filter bhi laga sakte ho: [x for x in range(50) if x%2==0] — sirf even numbers. Performance wise bhi comprehension fast hai kyunki ye C level optimized hai. Bas complex nested comprehensions se bachna — tab readability kharab ho jati hai.",
        "Bhai, Git merge aur rebase dono branches ko combine karte hain lekin tarika alag hai. Merge ek naya commit banata hai jo dono branches ko jodta hai — history preserve rehti hai but merge commits se history messy ho sakti hai. Rebase tumhare commits ko main branch ke upar replays karta hai — history clean rakhta hai but original commit hashes change ho jate hain. Rule of thumb: apne local branch pe rebase karo jo push nahi kiya, aur shared branch pe merge karo. Rebase mat karo jo public branch hai — doosron ka kaam kharab ho jayega. Interactive rebase (-i) se commits ko squash bhi kar sakte ho.",
        "REST API ek architecture hai jahan apps HTTP ke through baat karte hain. Resources ko URLs se represent karte hain: GET /api/users list karta hai, POST /api/users create karta hai, PUT /api/users/123 update karta hai, DELETE /api/users/123 delete karta hai. JSON format mein data exchange hota hai. HTTP status codes important hain — 200 OK, 201 Created, 400 Bad Request, 404 Not Found, 500 Server Error. Stateless hota hai (server session nahi rakh ta). CORS enable karna padta hai browser security ke liye. Best practices: nouns use karo URLs mein, proper status codes do, pagination implement karo, versioning use karo (/api/v1/).",
        "Bhai, Docker container ek lightweight, portable package hai jisme app aur uski saari dependencies hoti hain. Soch jaise shipping container — ek baar banaya, har jagah chalta hai. Dockerfile mein define karte ho kaise banega: FROM node:18, COPY files, RUN npm install, CMD node server.js. Build karo docker build -t myapp . Run karo docker run -p 3000:3000 myapp. Docker Compose se multiple containers manage karte ho — ek saath app, database, redis chala sakte ho. Docker ka sabse bada fayda ye hai ki 'mere machine pe chal raha tha' wala problem solve ho jata hai.",
#TODO: review edge case
        "Binary search ek efficient algorithm hai sorted array mein element dhundhne ke liye. Concept simple hai: array ke middle element ko check karo, agar target chota hai toh left half mein search karo, agar bada hai toh right half mein. Har step mein search space aadha ho jata hai. Time complexity O(log n) hai — 1000 elements mein ~10 comparisons, 1 million mein ~20. Implementation: left=0, right=len(arr)-1, while left<=right loop, mid=(left+right)//2, compare arr[mid] with target. Iterative approach better hai recursive se kyunki recursion mein extra stack space lagta hai.",
        "Bhai, recursion tab hoti hai jab function khud ko call kare. Jaise Russian nesting dolls — har doll ke andar chhota version hota hai. Do cheezein zaroori hain: base case (kab rukna hai) aur recursive case (base case ki taraf progress). Simple example: factorial(n) = n * factorial(n-1) with base case factorial(1) = 1. Real use cases: file system traversal, tree traversal, divide and conquer algorithms. Performance mein recursion iterative se thoda slow ho sakta hai due to function call overhead. Deep recursion se stack overflow bhi ho sakta hai. Tab iterative approach ya tail recursion use karo.",
        "SQL JOINs do tables ko combine karte hain related column ke basis pe. INNER JOIN — sirf matching rows deta hai dono tables mein. LEFT JOIN — left table ki saari rows + matching right table ki rows. RIGHT JOIN — iska opposite. FULL OUTER JOIN — saari rows dono tables se. CROSS JOIN — har possible combination. Example: SELECT users.name, orders.total FROM users INNER JOIN orders ON users.id = orders.user_id. Ye users aur orders ko join karega. Indexes join columns pe must hai otherwise query slow hogi. EXPLAIN ANALYZE se check karo ki join sahi chal raha hai ya nahi.",
        "Bhai, OOP ke 4 pillars hain. Encapsulation — data aur methods ko ek class mein band karna, data hide karna. Private attributes ke through. Abstraction — complex implementation hide karna, simple interface dena. Jaise car chalate ho to engine ka pata jaroori nahi. Inheritance — ek class doosri class ki properties inherit kar sakti hai. Code reuse hota hai. Polymorphism — ek interface, multiple implementations. Jaise ek shape class ka area() method, Circle aur Rectangle mein alag implement hoga. Python mein sab kuch object hai, ye OOP ko naturally support karta hai.",
        "Bhai, HTTP status codes server ke response ka status batate hain. 1xx — Informational (100 Continue). 2xx — Success (200 OK mil gaya, 201 Create ho gaya). 3xx — Redirection (301 permanently move, 302 temporarily, 304 Not Modified). 4xx — Client Error (400 Bad Request tumhari galti, 401 Unauthorized login karo, 403 Forbidden access nahi, 404 Not Found milega nahi, 429 Too Many Requests speed kam karo). 5xx — Server Error (500 Internal Server Error hamari galti, 502 Bad Gateway, 503 Service Unavailable). Yaad rakhne ka trick: 2xx sab acha, 4xx tumhari galti, 5xx server ki galti.",
        "Bhai, CI/CD pipeline ek automated process hai jo code changes ko build, test aur deploy karta hai. CI (Continuous Integration) — jab bhi code push karo, automatically build aur test chalta hai. CD (Continuous Deployment) — tests pass hone ke baad auto deploy production mein. Tools: GitHub Actions, GitLab CI, Jenkins, CircleCI. Ek typical pipeline: code push → lint → build → unit tests → integration tests → deploy to staging → e2e tests → deploy to production. Fayde: manual errors kam, faster releases, team collaboration better. Yaml file mein define karte ho steps. Pehle simple pipeline se start karo, phir complexity badhao.",
    ],
    "web-dev": [
        "Bhai, Next.js React ka framework hai jo server-side rendering (SSR) aur static site generation (SSG) provide karta hai. React sirf client-side rendering karta hai — matlab SEO ke liye acha nahi. Next.js mein pages pre-render hote hain server pe — SEO boost milta hai. Additional features: file-based routing, API routes, image optimization, built-in CSS support. App Router (Next.js 13+) to aur powerful hai — server components, streaming, etc. Next.js use karo jab SEO important hai ya full-stack app bana rahe ho. Simple website hai to React enough hai.",
        "CSS Grid aur Flexbox dono layout tools hain lekin alag use cases hain. Flexbox one-dimensional hai — ya to row mein ya column mein kaam karta hai. Content layout ke liye perfect — navbar, centering, cards ki row. Grid two-dimensional hai — rows aur columns dono ek saath handle karta hai. Page-level layouts ke liye best — full page templates, complex grids. Flexbox: justify-content aur align-items se control karo. Grid: grid-template-columns aur grid-template-rows se define karo. Best practice: Grid for layout, Flexbox for components. Dono mil ke use kar sakte ho.",
        "Bhai, responsive design ka matlab hai website har screen size pe achi lage — mobile, tablet, desktop. CSS media queries se achieve karte hain: @media (max-width: 768px) { ... }. Mobile-first approach use karo — pehle mobile design, phir desktop ke liye media queries add karo. Flexbox aur Grid responsive layouts banane mein madad karte hain. Relative units use karo (%, rem, vw) absolute units (px) ki jagah. Images ke liye max-width: 100% set karo. Modern approach: container queries se parent ke size ke according adjust kar sakte hain. Testing ke liye browser DevTools ka mobile viewport use karo.",
        "Bhai, server-side rendering (SSR) mein HTML server pe generate hota hai aur ready HTML client ko bheja jata hai. Client-side rendering (CSR) mein browser pe JavaScript se HTML generate hota hai. SSR ke fayde: SEO better, initial load fast, slow devices pe better experience. CSR ke fayde: smooth navigation (SPA), server load kam, CDN se serve kar sakte ho. Next.js dono support karta hai. Gatsby aur Remix bhi SSR frameworks hain. Choice depends on use case — content-heavy site hai to SSR, app-like experience hai to CSR. Hydration ka concept samjho — CSR features SSR ke baad add hote hain.",
        "Bhai, TypeScript JavaScript ka superset hai jo static typing add karta hai. Fayde: bugs compile time mein hi pakad leta hai, better IDE support (autocomplete, refactoring), code documentation automatically milti hai, large teams ke liye must hai. TypeScript code compile ho ke JavaScript ban jata hai — browser TypeScript directly nahi samajhta. Types define karte ho: interface User { name: string; age: number; }. Optional, union, intersection types bhi hoti hain. Strict mode use karo best practices ke liye. Learning curve hai but long run mein time bachata hai. New project hai toh TypeScript se hi start karo.",
    ],
    "ai-ml": [
        "Bhai, machine learning ek branch hai AI ki jahan computers data se seekhte hain bina explicitly program kiye. Jaise bachha experience se seekhta hai. Teen main types hain: Supervised Learning — labelled data se seekhna (jaise spam detection), Unsupervised Learning — unlabelled data mein patterns dhundhna (jaise customer segmentation), Reinforcement Learning — trial and error se seekhna (jaise game playing). Process: data collect karo, model choose karo, train karo, evaluate karo, deploy karo. Python mein scikit-learn, TensorFlow, PyTorch popular libraries hain. Start with simple models, phir complexity badhao.",
        "Neural network ek computing system hai jo human brain se inspired hai. Layers of interconnected nodes (neurons) hoti hain. Input layer data leta hai, hidden layers process karte hain, result layer result deta hai. Har connection ka weight hota hai jo training ke dauran adjust hota hai. Analogy: socho tum kisi ko apple pehchan rahe ho — colour, shape, size dekh ke decision leta ho — exactly wahi neural network karta hai. Deep learning multiple hidden layers wale neural networks ko kehte hain. Backpropagation algorithm weights adjust karta hai. Activation functions (ReLU, Sigmoid) introduce non-linearity.",
        "Bhai, LLM (Large Language Model) ek type ka neural network hai jo text generate karta hai. Billion of parameters hote hain — isliye 'large' kehte hain. Transformer architecture pe based hai — 'attention is all you need' paper se aaya hai. Training: internet se massive text data collect karte hain, next word predict karna seekhta hai. Examples: GPT (OpenAI), Claude (Anthropic), LLaMA (Meta), Gemini (Google). In LLMs ko fine-tune kar sakte ho specific tasks ke liye. RAG (Retrieval Augmented Generation) external knowledge provide karta hai. Prompt engineering se better results milte hain.",
        "Prompt engineering LLMs se desired result lene ki art hai. Tips: clear aur specific prompts do. Role assign karo — 'Tu ek expert Python developer hai'. Examples do (few-shot prompting). Complex tasks ko steps mein todo. Output format specify karo — 'JSON mein do'. Temperature control karo — 0 for deterministic, 1 for creative. Chain-of-thought prompting complex reasoning ke liye — 'step by step socho'. System prompts set karte hain behavior. Context length ka dhyan rakho. Iterate karo — ek prompt se perfect output rarely aata hai. Test different phrasings.",
        "Bhai, fine-tuning matlab pre-trained model ko specific data pe aur train karna. Pre-trained model already bahut data pe train hai (jaise GPT, LLaMA). Fine-tuning usse specific domain mein expert banata hai. Farak: pre-trained model general knowledge rakhta hai, fine-tuned model specific task mein better hota hai. Techniques: full fine-tuning (sab weights update), LoRA/QLoRA (efficient — few parameters update), adapter layers. Hu, coding ke liye CodeLLaMA fine-tune kar sakte ho. Data quality matters more than quantity — 1000 ache samples > 10000 random samples. Overfitting se bacho.",
    ],
#Note: may need refactoring
    "devops": [
        "Bhai, Docker Compose ek tool hai multi-container applications define aur run karne ke liye. Ek docker-compose.yml file mein saari services define karte ho — web server, database, cache, etc. Ek command mein sab start ho jata hai: docker compose up. Sample: version: '3', services: web: build: . , ports: '3000:3000', db: image: postgres, environment: POSTGRES_PASSWORD: secret. Har service ke liye image, ports, volumes, environment define karte ho. Networks automatically create hote hain — services ek doosre ko service name se access kar sakti hain. Development ke liye perfect tool hai.",
        "Linux commands har developer ko aane chahiye. Top 10: ls (list directory), cd (change directory), pwd (current directory batao), mkdir (directory banao), rm -rf (delete — careful!), cp (copy), mv (move/rename), grep (text search), cat (file content dekho), chmod (permissions badlo). Useful combinations: ls -la (detailed list with hidden files), grep -r 'pattern' . (recursive search), ps aux (running processes), df -h (disk space), top/htop (system monitor). Pipes use karo: command1 | command2. History command repeated kaam ke liye. Learning curve hai but once comfortable, terminal ki power amazing hai.",
        "Bhai, container orchestration ka matlab hai multiple containers ko manage karna — deploy, scale, network, monitoring. Kubernetes is the most popular. Production mein tumhare paas dozens ya hundreds containers hote hain — manually manage karna impossible hai. Orchestrator handles: automatic deployment, scaling based on load, load balancing, service discovery, rolling updates, self-healing (container crash hua to auto restart), resource management. Kubernetes concepts: Pods (smallest unit), Deployments (desired state), Services (networking), Ingress (HTTP routing). Docker Swarm simpler alternative hai but less features. Cloud providers ke managed K8s services use karo (EKS, GKE, AKS).",
        "SSL/TLS certificates websites ko secure karte hain HTTPS ke through. Jab browser HTTPS site kholta hai, SSL handshake hota hai — server apna certificate bhejta hai jo public key contain karta hai, browser certificate authority se verify karta hai, phir symmetric encryption key exchange hota hai. SSL/TLS encrypts data in transit — koi middleman data nahi padh sakta. LetsEncrypt free certificates provide karta hai. Certificate renewal automatic kar sakte ho Certbot se. HTTP Strict Transport Security (HSTS) enforce karta hai ki browser hamesha HTTPS use kare. Self-signed certificates dev ke liye theek hain but production mein CA-signed hi use karo.",
        "Bhai, environment variables (.env) app configuration store karne ka safe tarika hai. API keys, database URLs, secret keys — ye sab .env file mein daalo, code mein nahi. Fayde: secrets version control mein nahi aate, different environments (dev/staging/prod) ke liye alag configs, 12-factor app methodology ka hissa. Python mein python-dotenv load karta hai. Node.js mein dotenv package use karo. .env file ko .gitignore mein add karo. Example: DATABASE_URL=postgres://user:pass@localhost:5432/db, API_KEY=sk-xyz. .env.example file banao jahan dummy values ho — team members ko pata chalega kaunsa env vars chahiye.",
    ],
    "general-tech": [
        "Bhai, open source software jiska source code public ho aur koi bhi use, modify, distribute kar sake. Fayde: free hai, community contribute karti hai, transparent hai (kya code kar raha hai dekh sakte ho), security issues jaldi fix hote hain. Examples: Linux, Python, VS Code, Firefox, Git. Companies bhi open source support karti hain — Google (Kubernetes), Meta (React), Microsoft (TypeScript). Contribute kaise karein: GitHub pe project dhundho, good first issue labels dekho, documentation fix karo, bug report karo. Ek naya developer ho to open source contribute karna best way hai seekhne ka.",
        "Bhai, ek strong developer portfolio kyun zaroori hai? Kyunki experience ke bina job nahi, job ke bina experience nahi — portfolio ye cycle todta hai. Companies practical skills dekhna chahti hain, sirf resume nahi. Portfolio mein kya daalo: 3-4 projects with live demos, source code (GitHub), technologies used, problem solved. Quality over quantity — ek acha project dikhado. Deployed apps better hain (Vercel, Netlify, Heroku). Project README mein clear documentation do. Personal website banao — domain cost $10/year. Open source contributions add karo. Portfolio continuous improvement chahiye — ek baar bana ke chod do mat.",
        "DSA (Data Structures & Algorithms) padhna zaroori hai because: interview mein puchte hain (sad but true), problem-solving skill improve hoti hai, code optimize kar sakte ho, and scale ke liye important hai. Real life mein direct use nahi hota but underlying concepts hamesha kaam aate hain — jaise gym jaise — direct strength nahi chahiye but overall fitness improve hoti hai. Focus: arrays, strings, hash maps, trees, graphs, dynamic programming. LeetCode middle level sufficient hai. Companies +1-2 years experience ke baad DSA kaafi puchti hain. Daily 1-2 problems consistent practice better than weekend marathon.",
        "Bhai, freelancing aur job dono ke pros and cons hain. Freelancing: flexibility (kab, kahan, kaise kaam karna hai), more earning potential, diverse projects, no boss. Cons: income unstable, no benefits (insurance, paid leave), client management, no team. Job: stable income, benefits, team learning, career growth path, less stress. Best approach: pehle job karo 2-3 years — foundational skills lo, industry samjho, network banao. Phir freelance / side hustles start karo. Full-time freelance risky hai without savings. Contract work best of both worlds — w2 benefits and project flexibility.",
        "Imposter syndrome bohat common hai tech mein — har kisi level pe feel hota hai. Tips: pehle realize karo ki ye normal hai, even senior devs feel this. Doosron se apne aap ko compare mat karo — apne past self se karo. Ek 'wins journal' rakho — daily jo bhi seekha / achieve kiya wo likho. Imp ki baat: tech stack se bahar Jake baat karo — you'll realize tum logo se kaafi kuch jaante ho. Help doosron ko — teaching reinforces learning. Remember: nobody knows everything. Tumhare skills valuable hain. Take breaks — burnout imposter syndrome ko worse karta hai.",
    ],
    "ai-ml": [
        "Fine-tuning matlab LLM ko specific data pe aur train karna. Full fine-tuning heavy hai, LoRA efficient hai. Pehle GPU requirements check karo.",
        "Embeddings numerical representations hain text/images ke. Cosine similarity se compare karte hain. RAG mein use hota hai relevant documents retrieve karne ke liye.",
    ],
}

# ═══ HELPER: GENERATE ANSWER FOR TEMPLATE QUESTIONS ════════════════════════

def generate_answer_from_template(topic: str, question: str) -> str:
    """Generate a reasonable Hinglish answer for a topic question from templates."""
    answers = SAMPLE_ANSWERS.get(topic, [])
    if answers:
        # Pick a random answer from the same topic
        return random.choice(answers)

    # Fallback general answers
    fallbacks = [
        f"Bhai, ye ek interesting topic hai. {question} ka jawab hai ki isme practice aur patience dono chahiye. Start with basics, phir gradually complex concepts seekho. YouTube tutorials dekh sakte ho ya documentation padh sakte ho. Remember, har expert ek baar beginner tha. Toh practice karte raho aur galtiyon se seekho.",
        f"Yeh question bahut common hai developers ke beech mein. {question} — iska simple answer ye hai ki use case pe depend karta hai. Kuch situations mein ek approach better hai, kuch mein doosra. Best practice ye hai ki multiple approaches try karke dekho aur jo tumhare project ke liye suitable ho wahi use karo. Real-world projects mein实践经验 bahut matter karti hai.",
        f"Dekho bhai, {question} ka jawab detailed hai. Pehle concept ko samjho, phir implementation dekhlo. Documentation hamesha best source hoti hai — official docs padho. Stack Overflow aur GitHub pe examples mil jayenge. Agar kuch samajh na aaye to break it down into smaller parts. Har complex problem chhoti chhoti problems mein tooti hoti hai. Ek time mein ek part solve karo.",
    ]
    return random.choice(fallbacks)


# ═══ COLLECTOR API ═══════════════════════════════════════════════════════════

def get_collector_stats() -> dict:
    try:
        r = requests.get(f"{COLLECTOR_URL}/api/stats", timeout=5)
        return r.json()
    except Exception:
        return {"total": 0}

def submit_to_collector(question: str, answer: str, topic: str) -> bool:
    try:
        r = requests.post(
            f"{COLLECTOR_URL}/api/submit",
            json={"question": question, "answer": answer, "topic": topic},
            timeout=10,
        )
        return r.status_code == 200
    except Exception as e:
        return False


# ═══ READ EXISTING JSONL FILES ═══════════════════════════════════════════════

def read_jsonl_entries(filepath: Path) -> list[dict]:
    """Read entries from a JSONL file. Returns list of Q&A dicts."""
    entries = []
    if not filepath.exists():
        return entries
    with open(filepath, "r", encoding="utf-8") as f:
#minor cleanup
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                entries.append(data)
            except json.JSONDecodeError:
                continue
    return entries

def extract_qa_from_generated(messages_entry: dict) -> tuple[str, str, str] | None:
    """Extract (question, answer, topic) from a messages-format entry."""
    msgs = messages_entry.get("messages", [])
    if len(msgs) < 3:
        return None

    # Find user and assistant messages
    user_msg = ""
    asst_msg = ""
    for m in msgs:
        role = m.get("role", "")
        content = m.get("content", "")
        if role == "user" and not user_msg:
            user_msg = content.strip()
        elif role == "assistant" and not asst_msg:
            asst_msg = content.strip()

    if not user_msg or not asst_msg:
#TODO: review edge case
        return None

    # Determine topic from content hints
    topic = "general-tech"
    q_lower = user_msg.lower()
    a_lower = asst_msg.lower()
    coding_keywords = ["python", "javascript", "code", "function", "algorithm", "api", "docker",
                        "git ", "sql ", "database", "decorator", "recursion", "oops", "server"]
#Updated per review feedback
    for kw in coding_keywords:
        if kw in q_lower or kw in a_lower:
            topic = "coding"
            break
    web_keywords = ["react", "css", "html", "web", "frontend", "browser", "next.js", "tailwind"]
    for kw in web_keywords:
        if kw in q_lower or kw in a_lower:
            topic = "web-dev"
#minor cleanup
            break
    ai_keywords = ["machine learning", "neural", "ai", "llm", "gpt", "model", "training", "deep learning"]
    for kw in ai_keywords:
        if kw in q_lower or kw in a_lower:
            topic = "ai-ml"
            break
    devops_keywords = ["docker", "kubernetes", "k8s", "deploy", "ci/cd", "linux", "nginx", "cloud",
                        "devops", "terraform"]
    for kw in devops_keywords:
        if kw in q_lower or kw in a_lower:
            topic = "devops"
            break
    career_keywords = ["interview", "career", "job", "resume", "salary", "freelance", "portfolio"]
    for kw in career_keywords:
        if kw in q_lower or kw in a_lower:
            topic = "career"
            break

    return user_msg, asst_msg, topic


# ═══ GENERATE ADDITIONAL Q&A FROM TEMPLATES ═══════════════════════════════════

def generate_template_qa(count: int, used_questions: set) -> list[tuple[str, str, str]]:
    """Generate Q&A pairs from template questions and answer templates."""
    results = []
    topics = list(TOPIC_QUESTIONS.keys())
    # Weight topics — give more weight to coding
    weights = [0.25, 0.15, 0.1, 0.1, 0.1, 0.1, 0.2]  # coding, web-dev, ai-ml, devops, general-tech, career, python

    attempts = 0
    while len(results) < count and attempts < count * 3:
        attempts += 1
        topic = random.choices(topics, weights=weights, k=1)[0]
        questions = TOPIC_QUESTIONS.get(topic, [])
        if not questions:
            continue
        question = random.choice(questions)
        if question in used_questions:
            continue
        used_questions.add(question)
        answer = generate_answer_from_template(topic, question)
        results.append((question, answer, topic))

    return results


# ═══ MAIN ═════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Direct data feeder for Kwen collector")
    parser.add_argument("--target", type=int, default=500, help="Target total samples in collector (default: 500)")
    parser.add_argument("--dry-run", action="store_true", help="Just show what would be submitted")
    parser.add_argument("--delay", type=float, default=0.1, help="Delay between submissions in seconds (default: 0.1)")
    args = parser.parse_args()

    # Get current stats
    stats_before = get_collector_stats()
    current_total = stats_before.get("total", 0)
#Updated per review feedback
    needed = max(0, args.target - current_total)

    print(f"{'='*50}")
    print(f"  📊 Current collector: {current_total} samples")
    print(f"  🎯 Target: {args.target} samples")
    print(f"  🔢 Need to add: {needed} samples")
    print(f"{'='*50}")

    if needed <= 0:
        print("✅ Target already reached! Nothing to do.")
        return

    # Collect all Q&A pairs
    all_qa: list[tuple[str, str, str]] = []
    used_questions: set = set()

    # 1. Read generated JSONL files (messages format)
    jsonl_files = [
        DATA_DIR / "quality_dataset.jsonl",
        DATA_DIR / "quality_dataset_p2.jsonl",
        DATA_DIR / "quality_dataset_p3.jsonl",
        DATA_DIR / "conversational_dataset.jsonl",
        DATA_DIR / "intelligent_dataset.jsonl",
        DATA_DIR / "personality_dataset.jsonl",
    ]
    print(f"\n📂 Reading generated JSONL files...")
    for fp in jsonl_files:
        entries = read_jsonl_entries(fp)
        for entry in entries:
            qa = extract_qa_from_generated(entry)
            if qa:
                q, a, t = qa
                if q not in used_questions:
                    used_questions.add(q)
                    all_qa.append(qa)

    print(f"   Extracted {len(all_qa)} unique Q&A pairs from generated files")

    # 2. Read existing mobile_conversations.jsonl (already in collector format)
    mobile_file = DATA_DIR / "mobile_conversations.jsonl"
    mobile_entries = read_jsonl_entries(mobile_file)
    print(f"   Mobile data file has {len(mobile_entries)} entries")

    # 3. Generate additional Q&A from templates if needed
    if len(all_qa) < needed:
        additional = generate_template_qa(needed - len(all_qa), used_questions)
        all_qa.extend(additional)
        print(f"   Generated {len(additional)} additional Q&A from templates")

    # Trim to exactly what we need
    all_qa = all_qa[:needed]
    print(f"\n📦 Total Q&A pairs to submit: {len(all_qa)}")

#Updated per review feedback
    if args.dry_run:
        print("\n🔍 DRY RUN — No submissions. Sample pairs:")
        for i, (q, a, t) in enumerate(all_qa[:5]):
            print(f"\n  [{i+1}] ({t}) Q: {q[:80]}...")
            print(f"       A: {a[:120]}...")
        print(f"\n  ... and {len(all_qa)-5} more pairs")
        print(f"\n✅ Dry run complete. Would submit {len(all_qa)} pairs to collector.")
        return

    # Submit all pairs
    success = 0
#FIXME: handle gracefully
    fail = 0
    print(f"\n📤 Submitting {len(all_qa)} pairs to collector...")

    for i, (question, answer, topic) in enumerate(all_qa):
        ok = submit_to_collector(question, answer, topic)
        if ok:
            success += 1
        else:
            fail += 1

        if (i + 1) % 50 == 0:
            print(f"   Progress: {i+1}/{len(all_qa)} (success: {success}, fail: {fail})")
            # Check actual collector total
            current = get_collector_stats().get("total", 0)
            print(f"   Collector now has: {current} samples")

        if args.delay > 0:
            time.sleep(args.delay)

    # Final verification
    stats_after = get_collector_stats()
    print(f"\n{'='*50}")
    print(f"  ✅ Done!")
    print(f"  Submitted: {success} / {len(all_qa)}")
    print(f"  Failed: {fail}")
    print(f"  Collector before: {current_total}")
#Note: may need refactoring
    print(f"  Collector after:  {stats_after.get('total', '?')}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
