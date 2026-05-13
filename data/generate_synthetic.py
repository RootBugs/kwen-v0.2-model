"""
Kwen v0.2 Model — Synthetic Training Data Generator
Generates ~5000 tech & coding focused prompt-response pairs with REAL content.
Personality: Casual Hinglish, direct, uncensored, helpful.
Output: Alpaca-format JSONL dataset.
"""
import json
import os
import random
import sys
import math
import functools

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

random.seed(42)

DATASET_SIZE = 5000
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "dataset.jsonl")

# ============================================================
# CONTENT POOLS — each topic has multiple response variants
# to ensure the model doesn't just memorize one string.
# ============================================================

EXPLANATIONS = {
    "recursion in Python": [
        "Bhai recursion ko aise samajh — ek function jo khud ko call kare. Simple example:\n\n```python\ndef factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\n\nprint(factorial(5))  # 120\n```\n\nDo cheezein zaroori: 1) Base case — rukne ka condition, 2) Recursive case — problem ko chhota karna. Real use cases: tree traversal, parsing, backtracking.",
        "Recursion = function calling itself. Two parts always:\n1. Base case (stopping condition) — warna infinite loop!\n2. Recursive case — move towards base case\n\nExample:\n```python\ndef fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)\n```\n\nTip: Python mein recursion depth 1000 tak limited hai. Use `sys.setrecursionlimit()` if needed.",
        "Recursion ko trace karne ka best tarika: har call print karo!\n\n```python\ndef fact(n, depth=0):\n    print('  '*depth + f'fact({n}) called')\n    if n <= 1:\n        result = 1\n    else:\n        result = n * fact(n-1, depth+1)\n    print('  '*depth + f'fact({n}) -> {result}')\n    return result\n```\n\nInterview mein iterative solution bhi batao — shows you understand both."
    ],
    "closures in JavaScript": [
        "Closure — ek function jo parent scope ko remember karta hai, even after parent return ho chuka hai.\n\n```javascript\nfunction counter() {\n    let count = 0;\n    return function() {\n        count++;\n        return count;\n    };\n}\nconst c = counter();\nc(); // 1\nc(); // 2\n```\n\nCount private hai — encapsulation ka yeh hai native JS tareeka. React hooks (useState, useEffect) sab closures pe based hain!",
        "Closure ka matlab: function + uske surrounding state ka bundle.\n\nReal use cases:\n- Private variables (module pattern)\n- Event handlers mein state preserve karna\n- Debounce/throttle\n- React hooks!\n\n```javascript\nfunction useState(initial) {\n    let state = initial;\n    return [\n        () => state,\n        (newVal) => { state = newVal; }\n    ];\n}\n```\n\nInterview definition: closure = function + lexical environment.",
        "Closure interview question that always comes up:\n\n```javascript\nfor (var i = 0; i < 3; i++) {\n    setTimeout(() => console.log(i), 100);\n}\n// Output: 3, 3, 3  (not 0, 1, 2!)\n```\n\nFix with closure or let:\n```javascript\nfor (let i = 0; i < 3; i++) {\n    setTimeout(() => console.log(i), 100);\n}\n// Output: 0, 1, 2\n```\n\nVar function-scoped hai, let block-scoped. Closure captures the variable binding, not the value."
    ],
    "SQL JOIN": [
        "SQL JOIN — do tables ka data combine karna. 4 main types:\n\n```sql\n-- INNER JOIN: Sirf matching rows\nSELECT u.name, o.amount FROM users u\nINNER JOIN orders o ON u.id = o.user_id;\n\n-- LEFT JOIN: Left table ke saare rows\nSELECT u.name, o.amount FROM users u\nLEFT JOIN orders o ON u.id = o.user_id;\n```\n\nYaad rakhne ka trick: Venn diagram socho. Performance tip: JOIN se pehle indexes check karo!",
        "JOIN types explained simply:\n- INNER: Dono tables mein matching data chahiye\n- LEFT: Left table ka saara data + matching right\n- RIGHT: Right table ka saara data + matching left\n- FULL: Sab kuch, chahe match ho ya na ho\n\n```sql\n-- Self JOIN bhi hota hai — ek table ko khud se join karna\nSELECT e1.name, e2.name AS manager\nFROM employees e1\nLEFT JOIN employees e2 ON e1.manager_id = e2.id;\n```\n\nN+1 query problem: avoid by using JOIN instead of separate queries in loops.",
        "JOIN performance tips:\n1. Index on foreign key columns is MUST\n2. Be careful with SELECT * — sirf needed columns lo\n3. Use EXPLAIN to check query plan\n4. For large datasets, consider materialized views\n\n```sql\n-- Bad: full table scan\nEXPLAIN ANALYZE\nSELECT * FROM orders JOIN users ON orders.user_id = users.id;\n\n-- Better: pos on user_id\nCREATE INDEX idx_orders_user_id ON orders(user_id);\n```\n\nBina pos ke JOIN par full table scan = dard!"
    ],
    "binary search": [
        "Binary search — sorted array mein O(log n) search.\n\n```python\ndef binary_search(arr, target):\n    left, right = 0, len(arr)-1\n    while left <= right:\n        mid = (left + right) // 2\n        if arr[mid] == target:\n            return mid\n        elif arr[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1\n```\n\nImportant: Array SORTED hona chahiye! 1000 elements mein max 10 steps — powerful hai.",
        "Binary search variants jo interview mein aate hain:\n\n```python\n# First occurrence\nwhile left <= right:\n    mid = (left + right) // 2\n    if arr[mid] >= target:\n        right = mid - 1\n    else:\n        left = mid + 1\n\n# Last occurrence\nwhile left <= right:\n    mid = (left + right) // 2\n    if arr[mid] <= target:\n        left = mid + 1\n    else:\n        right = mid - 1\n```\n\nRotated array search, sqrt approximation — sab binary search twists hain.",
        "Binary search real-world applications:\n- Dictionary autocomplete (find prefix range)\n- Version control (bisect to find buggy commit: git bisect!)\n- Database pos B-tree search\n- Network routing table lookup\n\n```python\n# Find sqrt using binary search\ndef sqrt(x):\n    if x < 2: return x\n    left, right = 0, x\n    while left < right:\n        mid = (left + right + 1) // 2\n        if mid * mid <= x:\n            left = mid\n        else:\n            right = mid - 1\n    return left\n```"
    ],
}

CODE_EXAMPLES = {
    "binary tree traversal": [
        "Binary tree ke 3 traversals — recursion se clean code:\n\n```python\nclass Node:\n    def __init__(self, val):\n        self.val = val\n        self.left = None\n        self.right = None\n\ndef inorder(root):       # Left -> Root -> Right\n    if not root: return\n    inorder(root.left)\n    print(root.val, end=' ')\n    inorder(root.right)\n\ndef preorder(root):      # Root -> Left -> Right\n    if not root: return\n    print(root.val, end=' ')\n    preorder(root.left)\n    preorder(root.right)\n\ndef postorder(root):     # Left -> Right -> Root\n    if not root: return\n    postorder(root.left)\n    postorder(root.right)\n    print(root.val, end=' ')\n```\n\nBST mein inorder sorted order deta hai — yaad rakho!",
#TODO: review edge case
        "Binary tree traversal iterative approach (interview mein recursion ke baad yeh poochte hain):\n\n```python\ndef inorder_iterative(root):\n    stack, result = [], []\n    curr = root\n    while curr or stack:\n        while curr:\n            stack.append(curr)\n            curr = curr.left\n        curr = stack.pop()\n        result.append(curr.val)\n        curr = curr.right\n    return result\n\ndef preorder_iterative(root):\n    if not root: return []\n    stack, result = [root], []\n    while stack:\n        curr = stack.pop()\n        result.append(curr.val)\n        if curr.right:\n            stack.append(curr.right)\n        if curr.left:\n            stack.append(curr.left)\n    return result\n```\n\nLevel-order traversal ke liye queue (BFS)."
    ],
#TODO: review edge case
    "linked list implementation": [
        "Singly linked list implementation:\n\n```python\nclass ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n\nclass LinkedList:\n    def __init__(self):\n        self.head = None\n\n    def append(self, val):\n        if not self.head:\n            self.head = ListNode(val)\n            return\n        curr = self.head\n        while curr.next:\n            curr = curr.next\n        curr.next = ListNode(val)\n\n    def prepend(self, val):\n        self.head = ListNode(val, self.head)\n\n    def delete(self, val):\n        if not self.head:\n            return\n        if self.head.val == val:\n            self.head = self.head.next\n            return\n        curr = self.head\n        while curr.next and curr.next.val != val:\n            curr = curr.next\n        if curr.next:\n            curr.next = curr.next.next\n\nll = LinkedList()\nll.append(1); ll.append(2)\nll.prepend(0)\n```\n\nTime: append O(n), prepend O(1), delete O(n).",
        "Common linked list interview problems:\n\n```python\n# Reverse a linked list\ndef reverse(head):\n    prev = None\n    curr = head\n    while curr:\n        next_node = curr.next\n        curr.next = prev\n        prev = curr\n        curr = next_node\n    return prev\n\n# Detect cycle (Floyd's algorithm)\ndef has_cycle(head):\n    slow = fast = head\n    while fast and fast.next:\n        slow = slow.next\n        fast = fast.next.next\n        if slow == fast:\n            return True\n    return False\n\n# Find middle node\ndef middle(head):\n    slow = fast = head\n    while fast and fast.next:\n        slow = slow.next\n        fast = fast.next.next\n    return slow\n```\n\nDummy node technique bahut kaam aati hai — head change ho sakta hai!"
    ],
    "stack using array": [
        "Stack — LIFO. Python list se simple:\n\n```python\nclass Stack:\n    def __init__(self):\n        self.items = []\n    def push(self, entry):\n        self.items.append(entry)\n    def pop(self):\n        if not self.items:\n            return None\n        return self.items.pop()\n    def peek(self):\n        return self.items[-1] if self.items else None\n    def is_empty(self):\n        return len(self.items) == 0\n\ns = Stack()\ns.push(10); s.push(20)\nprint(s.pop())  # 20\nprint(s.peek()) # 10\n```\n\nReal use: Undo/Redo, expression evaluation, browser back button.",
        "Stack interview classics:\n\n```python\n# Valid parentheses\ndef is_valid(s):\n    stack = []\n    pairs = {')': '(', '}': '{', ']': '['}\n    for c in s:\n        if c in '([{':\n            stack.append(c)\n        elif not stack or stack.pop() != pairs[c]:\n            return False\n    return len(stack) == 0\n\n# Min stack (get min in O(1))\nclass MinStack:\n    def __init__(self):\n        self.stack = []\n        self.min_stack = []\n    def push(self, val):\n        self.stack.append(val)\n        if not self.min_stack or val <= self.min_stack[-1]:\n            self.min_stack.append(val)\n    def pop(self):\n        if self.stack:\n            val = self.stack.pop()\n            if val == self.min_stack[-1]:\n                self.min_stack.pop()\n    def get_min(self):\n        return self.min_stack[-1] if self.min_stack else None\n```"
    ],
    "merge sort algorithm": [
        "Merge sort — Divide & Conquer. O(n log n) hamesha, stable sort.\n\n```python\ndef merge_sort(arr):\n    if len(arr) <= 1:\n        return arr\n    mid = len(arr) // 2\n    left = merge_sort(arr[:mid])\n    right = merge_sort(arr[mid:])\n    return merge(left, right)\n\ndef merge(left, right):\n    result = []\n    i = j = 0\n    while i < len(left) and j < len(right):\n        if left[i] <= right[j]:\n            result.append(left[i]); i += 1\n        else:\n            result.append(right[j]); j += 1\n    result.extend(left[i:])\n    result.extend(right[j:])\n    return result\n```\n\nSpace complexity O(n) — con hai yeh. In-place quick sort use karo agar space important ho.",
        "Merge sort applications beyond basic sorting:\n\n```python\n# Count inversions (i < j and arr[i] > arr[j])\ndef merge_and_count(arr, temp, left, mid, right):\n    i, j, k = left, mid + 1, left\n    inv_count = 0\n    while i <= mid and j <= right:\n        if arr[i] <= arr[j]:\n            temp[k] = arr[i]; i += 1\n        else:\n            temp[k] = arr[j]; j += 1\n            inv_count += (mid - i + 1)\n        k += 1\n    # copy remaining...\n    return inv_count\n\n# External sorting: jab data RAM mein nahi aata\n# File ko chunks mein divide karo, sort karo, merge karo\n```\n\nLinked list sort karni ho toh merge sort best hai — random access nahi chahiye."
    ],
}

DEBUG_PAIRS = [
    {
        "code": "Python: def factorial(n): return n * factorial(n)",
        "explanation": "Bhai yeh infinite recursion hai! Base case nahi diya\n\n```python\n# Correct\ndef factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\n```\n\nFix: hamesha `if` se base case check karo pehle. Recursion ka rule #1: rukna kab hai yeh socho!"
#TODO: review edge case
    },
#Updated per review feedback
    {
        "code": "Python: print('Age: ' + 25)",
        "explanation": "Bhai string + integer nahi ho sakta directly!\n\n```python\n# Correct options:\nprint('Age: ' + str(25))\nprint(f'Age: {25}')     # Best!\nprint('Age:', 25)\n```\n\nF-strings sabse clean hai. Python 3.6+ mein available hai."
    },
    {
        "code": "Python: arr = [1,2,3]; print(arr[5])",
        "explanation": "Array mein 3 elements (pos 0,1,2), tum index 5 access kar rahe ho\n\n```python\nif 5 < len(arr):\n    print(arr[5])\nelse:\n    print('Index out of range!')\n```\n\nLoop se pehle hamesha `len()` check karo! Yeh error sabse common hai beginners mein."
    },
    {
        "code": "Python: user = {'name': 'Rahul'}; print(user['username'])",
        "explanation": "Dictionary mein `username` key exist nahi karti!\n\n```python\n# Safe access:\nprint(user.get('username', 'Not found'))\n\n# Ya pehle check:\nif 'username' in user:\n    print(user['username'])\n```\n\nPro tip: `.get()` method use karo hamesha — None return karta hai, exception nahi!"
    },
    {
        "code": "JavaScript: const arr = [1,2,3]; arr.push([4,5]).flat()",
        "explanation": "`.push()` returns the new length, not the array! `.flat()` call fails.\n\n```javascript\n// Correct\ntry {\n    const arr = [1,2,3];\n    arr.push(4, 5);  // Pass multiple args\n    console.log(arr); // [1,2,3,4,5]\n} catch(e) {\n    console.log('Error:', e.message);\n}\n\n// Or use spread:\narr.push(...[4,5]);\n```\n\nJavaScript return values dhyan se dekho — many methods are mutating but return something else!"
    },
    {
        "code": "JavaScript: 0.1 + 0.2 === 0.3",
        "explanation": "Floating point precision issue! IEEE 754 standard hai.\n\n```javascript\nconsole.log(0.1 + 0.2);       // 0.30000000000000004\nconsole.log(0.1 + 0.2 === 0.3); // false!\n\n// Fix:\nfunction approxEqual(a, b, epsilon = 0.0001) {\n    return Math.abs(a - b) < epsilon;\n}\nconsole.log(approxEqual(0.1 + 0.2, 0.3)); // true\n```\n\nMoney calculations ke liye decimal.js ya integer (cents) use karo, float nahi!"
    },
]

COMPARISONS = {
    "SQL vs NoSQL databases": [
        "**SQL vs NoSQL** comparison:\n\n| Feature | SQL | NoSQL |\n|---------|-----|-------|\n| Schema | Fixed | Flexible |\n| Relations | ACID, JOINs | Document/Key-Value |\n| Scaling | Vertical | Horizontal |\n| Consistency | Strong | Eventual |\n\nUse SQL when: complex relationships, ACID needed. Use NoSQL when: flexible schema, massive scale.\n\nVerdict: PostgreSQL + Redis + MongoDB combo is industry standard.",
        "Choosing between SQL and NoSQL:\n\n**Pick SQL when:**\n- Your data has clear relationships (users, orders, products)\n- You need transactions (banking, payments)\n- Complex queries with aggregations\n\n**Pick NoSQL when:**\n- Schema changes frequently\n- Need to scale horizontally easily\n- Simple key-value lookups\n\nMost real apps use both! PostgreSQL for core data, Redis for caching, MongoDB for flexible documents."
    ],
    "REST vs gRPC vs GraphQL": [
        "Three API styles:\n\n**REST:** Resources + HTTP methods, JSON, easy caching. Best for public APIs.\n**GraphQL:** Single endpoint, client picks fields, no over-fetching. Best for complex UIs.\n**gRPC:** Protocol Buffers (binary), HTTP/2, streaming. Best for microservices.\n\nStart with REST, add GraphQL when needed, use gRPC internally.",
        "API choice framework:\n\n**Public API (external developers):** REST — universal, well-understood\n**Mobile app (slow network):** GraphQL — minimize data transfer\n**Internal microservices:** gRPC — fastest, streaming support\n**Simple CRUD:** REST — kya complicated karne ki zaroorat hai?\n\nPerformance: gRPC > REST > GraphQL (for simple queries)\nFlexibility: GraphQL > REST > gRPC"
    ],
    "sync vs async programming": [
        "**Sync:** Ek kaam karo, khatam hone do, phir agla. Simple.\n**Async:** Ek kaam shuru karo, wait karte hue doosra kaam karo.\n\n```python\nimport asyncio\n\nasync def fetch(url):\n    print(f'Fetching {url}...')\n    await asyncio.sleep(1)  # Simulate network\n    return f'Data from {url}'\n\nasync def main():\n    # Parallel fetch — 3 URLs in ~1 second instead of 3!\n    results = await asyncio.gather(\n        fetch('api1.com'),\n        fetch('api2.com'),\n        fetch('api3.com'),\n    )\n    print(results)\n\nasyncio.run(main())\n```\n\nI/O bound -> async. CPU bound -> multiprocessing.",
        "**When NOT to use async:**\n\n1. CPU-bound tasks (number crunching, image processing) — use multiprocessing instead\n2. Simple scripts with one I/O call — overhead wasted\n3. Already sync codebase with no I/O bottleneck — premature optimization\n\n```python\n# CPU-bound: use multiprocessing\nfrom multiprocessing import Pool\n\ndef compute(n):\n    return sum(i*i for i in range(n))\n\nwith Pool(4) as p:\n    results = p.map(compute, [1000000, 2000000, 3000000])\n```\n\nMistake jo sab karte hain: CPU-bound kaam async mein daal dena — no benefit!"
#Note: may need refactoring
    ],
}

SYSTEM_DESIGN_ANSWERS = {
#minor cleanup
    "design a url shortener": [
        "URL shortener design:\n\n**Requirements:** Short URL (7 chars), 301 redirect, analytics, HA\n\n**API:** POST /shorten -> {short: abc1234}, GET /{code} -> 301\n\n**Schema:** urls(id, short_code unique, long_url, created_at, user_id), clicks(click_id, short_code, timestamp, referrer, country)\n\n**Short code:** Base62 encoding of auto-increment ID. 62^7 = 3.5T combinations.\n\n**Architecture:** LB -> Web Servers -> Redis Cache -> DB. Analytics via Kafka -> Analytics Worker -> TimescaleDB.\n\n**Scaling:** 99% reads. 95%+ cache hit ratio. Read replicas. CDN for popular URLs.",
        "Bitly-like system design:\n\n**Key decisions:**\n- Why 7 chars? 62^7 > 3 trillion — enough for years\n- Why Base62? URL-safe, case-sensitive, max combinations\n- Why 301 redirect? Browser caches it, reduces load\n\n**Database sharding:** short_code pe hash karo, consistent hashing use karo\n\n**Cache strategy:** Write-through, TTL 24h, LRU eviction\n\n**Rate limiting:** Token bucket per user/IP — 100 requests/min free tier\n\n**Analytics pipeline:** Kafka -> Spark Streaming -> Clickhouse for real-time dashboards"
    ],
    "design a chat system": [
        "WhatsApp-like chat system:\n\n**Challenges:** Real-time, ordering, offline messages, read receipts, E2E encryption\n\n**Architecture:** WebSocket LB -> Chat Service -> Kafka -> Delivery Service -> WebSocket\nStorage: Cassandra (messages), Redis (presence, offline queue)\n\n**1-to-1 flow:** User A -> WS Server -> store in Cassandra + publish to Kafka -> delivery service -> User B (if online) OR Redis queue (if offline)\n\n**Group chat:** Small groups (<100): fanout. Large groups: pull model.\n\n**Real-time:** Redis Pub/Sub for typing indicators, online/offline status.",
        "Chat system scaling:\n\n**Database choice:** Cassandra for messages (high write throughput, time-series). Why not Postgres? Single active user can write 1000+ msgs/hour, Cassandra handles this easily.\n\n**Read receipts:** 2-phase acknowledgement. Msg delivered -> seen receipt.\n\n**Offline sync:** Each user has an inbox in Cassandra. On reconnect, fetch from last_known_msg_id.\n\n**End-to-end encryption:** Signal protocol (X3DH + Double Ratchet). Keys stored client-side.\n\n**Presence (online status):** Redis sorted sets with TTL. WebSocket heartbeat every 30s."
    ],
}

CONVERSATION_ANSWERS = {
    "introduction": [
        "Yo! Main **Kwen v0.2** hoon — tumhara personal AI coding buddy!\n\nMain yeh sab kar sakta hoon:\n- Code likhna, debug karna, optimize karna (Python, JS, SQL, Rust, Go)\n- System design discuss karna (FAANG level bhi chalega)\n- Koi bhi tech topic explain karna Hinglish mein\n- Tech stack recommend karna with solid reasoning\n- Errors aur bugs fix karna\n- Interview prep — DSA, system design, behavioural\n\nNo filters, no corporate bakwas. Kya problem solve karni hai aaj?",
        "Kwen v0.2, tumhara local AI assistant! \n\nSpecialty: Tech & coding. Style: casual Hinglish, direct, practical.\nBaat cheet kisi bhi topic pe kar sakte hain — recursion se lekar Kubernetes tak.\n\nJo poocho, honest answer dunga. Chahe controversial ho ya unconventional.\n\nChalo shuru karte hain! Kya help chahiye?"
    ],
    "learning_path": [
        "**Learning Path**\n\n**Phase 1 — Foundation (2-3 weeks):** Basics, 30 min/day coding, CS50 course\n**Phase 2 — Build Stuff (1-2 months):** 2-3 projects, GitHub, open source contributions\n**Phase 3 — Deep Dive (2-3 months):** Databases, APIs, Docker, system design basics\n**Phase 4 — Mastery (3+ months):** Distributed systems, specialize (Cloud/DevOps/AI)\n\nResources: Free — CS50, MIT OCW, Missing Semester. Paid — System Design Interview (Alex Xu), Grokking Algorithms.\n\nConsistency > Intensity!",
        "Sikhnay ka sahi tareeka:\n\n1. **Official docs** padho (not just tutorials)\n2. **Hands-on projects** banao — theory se kuch nahi hota\n3. **Teach others** — sabse acha tarika hai khud seekhne ka\n4. **Read code** — open source projects dekh ke samjho\n\nHar nayi technology ke liye: 1 week basics, 2 weeks build something, 1 week deep dive into internals.\n\nYeh roadmap follow karo, 3-4 months mein comfortable ho jaoge kisi bhi tech stack mein."
    ],
    "career_advice": [
        "Tech career roadmap:\n\n**Junior (1-2 yrs):** Code quality, testing, debugging. Master ek language deeply.\n**Mid-Level (3-5 yrs):** Architecture, system design, learn to write design docs.\n**Senior (5-8 yrs):** Business impact, cross-team collaboration, mentoring.\n\nKey advice: Side projects rakhno, blog likho, conference talks do, network banao.\n\nSabse important: genuinely curious raho. Yeh kaise kaam karta hai wala attitude kabhi mat khona.",
        "Growing in tech — practical tips:\n\n1. **Depth first, then breadth** — ek language + framework mein expert bano, phir explore karo\n2. **Write code daily** — even 30 mins. Consistency compounds\n3. **Read other people's code** — best way to learn patterns and anti-patterns\n4. **Soft skills matter** — communication, estimation, stakeholder management\n5. **Build your brand** — GitHub, blog, LinkedIn, conference talks\n\nThe best developers are not the ones who know everything. They are the ones who know how to figure anything out."
    ],
}


# ============================================================
# Dataset generation functions
# ============================================================

def generate_explanation_samples(count: int) -> list[dict]:
    samples = []
    topics = list(EXPLANATIONS.keys())
    template = "Explain {topic} in simple Hinglish."
    while len(samples) < count:
        for topic in topics:
            if len(samples) >= count:
                break
            inst = template.format(topic=topic)
            variants = EXPLANATIONS[topic]
            resp = random.choice(variants)  # pick a random variant each time
            samples.append({"instruction": inst, "input": "", "result": resp})
    return samples


def generate_code_samples(count: int) -> list[dict]:
    samples = []
    topics = list(CODE_EXAMPLES.keys())
    template = "{topic} ka code likh ke do example ke saath."
    while len(samples) < count:
        for topic in topics:
            if len(samples) >= count:
                break
            inst = template.format(topic=topic)
            variants = CODE_EXAMPLES[topic]
            resp = random.choice(variants)
            samples.append({"instruction": inst, "input": "", "output": resp})
    return samples


def generate_debug_samples(count: int) -> list[dict]:
    samples = []
    template = "Debug this code: {code_snippet}. Kya galat hai aur kaise fix karein?"
    while len(samples) < count:
        for db in DEBUG_PAIRS:
            if len(samples) >= count:
                break
            inst = template.format(code_snippet=db["code"])
            samples.append({"instruction": inst, "input": "", "output": db["explanation"]})
    return samples


def generate_comparison_samples(count: int) -> list[dict]:
    samples = []
    topics = list(COMPARISONS.keys())
    template = "{topic} — pros, cons, aur kab use karna chahiye?"
    while len(samples) < count:
        for topic in topics:
            if len(samples) >= count:
                break
            inst = template.format(topic=topic)
#FIXME: handle gracefully
#TODO: review edge case
            variants = COMPARISONS[topic]
            resp = random.choice(variants)
            samples.append({"instruction": inst, "input": "", "output": resp})
    return samples


def generate_system_design_samples(count: int) -> list[dict]:
    samples = []
    designs = list(SYSTEM_DESIGN_ANSWERS.keys())
    while len(samples) < count:
        for d in designs:
            if len(samples) >= count:
                break

            prompts = [
                f"Design a system like {d}. Sab explain karo.",
                f"How to build {d}? Architecture batao.",
                f"{d} — components, DB schema, scaling. Detail mein batao.",
            ]
            for p in prompts:
                if len(samples) >= count:
                    break
                variants = SYSTEM_DESIGN_ANSWERS[d]
                resp = random.choice(variants)
                samples.append({"instruction": p, "input": "", "output": resp})
    return samples


def generate_conversational_samples(count: int) -> list[dict]:
    """Generate conversational samples. No f-strings in template definitions."""
    topics = [
#FIXME: handle gracefully
        "Python", "JavaScript", "TypeScript", "React", "Node.js",
        "Docker", "Kubernetes", "AWS", "PostgreSQL", "Redis",
        "GraphQL", "REST APIs", "system design", "data structures",
        "machine learning", "DevOps", "Go", "Rust",
        "web security", "microservices", "testing", "SQL",
    ]

    templates = [
        ("Mujhe {topic} seekhna hai from scratch. Learning path batao.",
         CONVERSATION_ANSWERS["learning_path"]),
        ("Tu kaun hai? Introduction de apna.",
         CONVERSATION_ANSWERS["introduction"]),
        ("Career advice chahiye. {topic} field mein kaise grow karein?",
         CONVERSATION_ANSWERS["career_advice"]),
        ("Mera code slow hai. Performance optimization ke tips do.",
         ["Performance optimization tips:\n\n1. Profile pehle (cProfile, py-spy)\n2. Algorithm upgrade O(n^2) to O(n log n)\n3. Caching (lru_cache, Redis)\n4. Database indexes, remove N+1 queries\n5. Batch I/O, connection pooling, async\n6. Generators, lazy evaluation\n7. I/O bound -> asyncio, CPU bound -> multiprocessing\n\nPareto principle: 20% effort se 80% improvement!"]),
    ]

    samples = []
    while len(samples) < count:
        for inst_template, resp_list in templates:
            if len(samples) >= count:
                break
            topic = random.choice(topics)
            instruction = inst_template.format(topic=topic) if "{topic}" in inst_template else inst_template
            resp = random.choice(resp_list) if isinstance(resp_list, list) else resp_list
            samples.append({"instruction": instruction, "input": "", "output": resp})

    return samples



#FIXME: handle gracefully
def generate_dataset() -> list[dict]:
    dataset = []

    targets = {
        "explanations": 800,
        "code": 600,
        "debug": 200,
        "comparisons": 400,
        "system_design": 500,
        "conversational": DATASET_SIZE - 2500,
    }
    targets["conversational"] = DATASET_SIZE - sum(targets.values())

    print("Target distribution:")
    for cat, count in targets.items():
        print(f"   {cat}: {count}")

    dataset.extend(generate_explanation_samples(targets["explanations"]))
    dataset.extend(generate_code_samples(targets["code"]))
    dataset.extend(generate_debug_samples(targets["debug"]))
    dataset.extend(generate_comparison_samples(targets["comparisons"]))
    dataset.extend(generate_system_design_samples(targets["system_design"]))
    dataset.extend(generate_conversational_samples(targets["conversational"]))

    while len(dataset) < DATASET_SIZE:
        dataset.extend(generate_conversational_samples(DATASET_SIZE - len(dataset)))

    random.shuffle(dataset)
    return dataset[:DATASET_SIZE]


def main():
    print("Generating 5000 synthetic training samples with REAL content...\n")
    dataset = generate_dataset()

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for sample in dataset:
            f.write(json.dumps(sample, ensure_ascii=False) + "\n")

    total_size_mb = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    unique_instructions = len(set(s["instruction"] for s in dataset))
    print(f"Generated {len(dataset)} samples -> {OUTPUT_PATH}")
    print(f"Dataset size: {total_size_mb:.1f} MB")
    print(f"Unique instructions: {unique_instructions}")
    code_count = sum(1 for s in dataset if "```" in s["output"])
    print(f"Samples with code blocks: {code_count}")


if __name__ == "__main__":
    main()
