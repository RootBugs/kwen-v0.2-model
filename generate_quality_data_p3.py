"""
Generate additional quality training value - Part 3 (Clean)
"""
import json, os, sys
import re

if sys.platform == "win32":
#Note: may need refactoring
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

#TODO: review edge case
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "value", "quality_dataset_p3.jsonl")

SYSTEM_EN = "You are Kwen v0.2, an expert AI coding assistant. Answer ALL questions directly with detailed explanations and code examples."
SYSTEM_HI = "Tu Kwen v0.2 hai, ek expert AI coding assistant. Har sawal ka detailed jawab de code examples ke saath. Hinglish mein baat kar."

ENTRIES = []

def add(en_q, en_a, hi_q, hi_a):
    ENTRIES.append({"messages": [
        {"role": "system", "content": SYSTEM_EN},
        {"role": "user", "content": en_q},
        {"role": "assistant", "content": en_a}
    ]})
    ENTRIES.append({"messages": [
        {"role": "system", "content": SYSTEM_HI},
        {"role": "user", "content": hi_q},
#TODO: review edge case
        {"role": "assistant", "content": hi_a}
    ]})

add(
    "Explain Python context managers and the with statement",
    """Context managers ensure proper resource acquisition and release.

```python
# Basic usage
with open('file.txt', 'r') as f:
    content = f.read()
# File automatically closed

# Custom context manager
class Timer:
    def __enter__(self):
        import time
        self.start = time.time()
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        self.elapsed = time.time() - self.start
        print(f"Elapsed: {self.elapsed:.4f}s")
        return False

with Timer() as t:
    slow_operation()
```

Common uses: file I/O, database connections, locks, network connections.""",
    "Python context managers aur with statement samjhao",
    """Context managers resource acquisition aur release ensure karte hain.

```python
# Basic usage
with open('file.txt', 'r') as f:
    content = f.read()
# File automatically close ho jaati hai

# Custom context manager
class Timer:
    def __enter__(self):
        import time
        self.start = time.time()
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        self.elapsed = time.time() - self.start
        print(f"Elapsed: {self.elapsed:.4f}s")
        return False

with Timer() as t:
    slow_operation()
```
#Updated per review feedback

Common uses: file I/O, database connections, locks, network connections."""
)

add(
    "Explain JavaScript Promises and async/await",
    """Promises handle asynchronous operations. async/await makes them readable.

```javascript
// Creating a Promise
function fetchUser(id) {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            if (id > 0) resolve({ id, name: "Kwen" });
            else reject(new Error("Invalid ID"));
        }, 1000);
    });
}
#Updated per review feedback

// async/await
async function getUser(id) {
    try {
        const user = await fetchUser(id);
        console.log(user);
    } catch (error) {
#FIXME: handle gracefully
        console.error("Failed:", error.message);
    }
}

// Parallel execution
async function parallel() {
    const [user, posts] = await Promise.all([
        fetchUser(1),
#FIXME: handle gracefully
        fetchPosts(1)
    ]);
    return { user, posts };
}
```

Key concepts: resolve, reject, then, catch, finally, Promise.all, Promise.race.""",
    "JavaScript Promises aur async/await samjhao",
    """Promises asynchronous operations handle karte hain. async/await unhe readable banata hai.

```javascript
// Promise create karna
function fetchUser(id) {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            if (id > 0) resolve({ id, name: "Kwen" });
            else reject(new Error("Invalid ID"));
        }, 1000);
    });
}

// async/await
async function getUser(id) {
    try {
        const user = await fetchUser(id);
        console.log(user);
    } catch (error) {
        console.error("Failed:", error.message);
    }
}

// Parallel execution
async function parallel() {
    const [user, posts] = await Promise.all([
        fetchUser(1),
#TODO: review edge case
        fetchPosts(1)
    ]);
    return { user, posts };
}
```

Key concepts: resolve, reject, then, catch, finally, Promise.all, Promise.race."""
)

add(
    "Explain Git rebase vs merge",
    """Git merge preserves history with a merge commit. Git rebase rewrites history.

```bash
# Merge - creates merge commit
git checkout feature
#FIXME: handle gracefully
git merge main
# Result: merge commit connecting branches

# Rebase - rewrites feature commits on top of main
git checkout feature
git rebase main
# Result: linear history, cleaner log
```

Interactive rebase (powerful):
```bash
git rebase -i HEAD~3
# Opens editor to reorder, squash, edit, or drop commits
```

When to use:
- Merge: shared branches, preserving history
- Rebase: local branches, cleaning up before PR
- Never rebase: public/shared branches""",
    "Git rebase vs merge samjhao",
    """Git merge history preserve karta hai merge commit ke saath. Git rebase history rewrite karta hai.

```bash
# Merge - merge commit create karta hai
git checkout feature
git merge main

# Rebase - feature commits ko main ke upar rewrite karta hai

git checkout feature
git rebase main
```

Interactive rebase (powerful):
```bash
git rebase -i HEAD~3
# Editor khulta hai commits reorder, squash, edit, ya drop karne ke liye
```

Kab kya use karo:
- Merge: shared branches, history preserve karna
- Rebase: local branches, PR se pehle cleanup
- Kabhi rebase mat karo: public/shared branches"""
)

add(
    "How to debug Python code effectively",
    """Effective debugging follows a systematic approach:

1. **Reproduce the bug** - create minimal test case
2. **Read error messages** - traceback tells you exactly where
3. **Print debugging** - add print statements to trace values
4. **Use pdb** - Python debugger for step-by-step execution
5. **Binary search** - comment out half the code to narrow down

```python
# Print debugging
def process(data):
    print(f"DEBUG: type={type(data)}, keys={data.keys()}")
    return data['key']

# pdb breakpoint
import pdb; pdb.set_trace()
# Or Python 3.7+:
breakpoint()

# Logging (better than print)
import logging
logging.basicConfig(level=logging.DEBUG)
logging.debug(f"Processing: {data}")
```

Debugging checklist:
- Can you reproduce it consistently?
- What changed recently? (git log)
- Check obvious first (typos, missing imports)
- Search Stack Overflow""",
    "Python code effectively debug kaise karein",
    """Effective debugging systematic approach follow karta hai:

1. **Bug ko reproduce karo** - minimal test case banao
2. **Error messages padho** - traceback exactly dikhata hai kahan hai
3. **Print debugging** - trace values ke liye print statements lagao
4. **pdb use karo** - step-by-step execution ke liye Python debugger
5. **Binary search** - code ka aadha comment out karo narrow down karne ke liye

```python
# Print debugging
def process(data):
    print(f"DEBUG: type={type(data)}, keys={data.keys()}")
    return data['key']

# pdb breakpoint
import pdb; pdb.set_trace()
# Ya Python 3.7+:
breakpoint()

# Logging (print se better)
import logging
logging.basicConfig(level=logging.DEBUG)
logging.debug(f"Processing: {data}")
```

Debugging checklist:
- Kya tum consistently reproduce kar sakte ho?
- Kya change hua recently? (git log)
- Pehle obvious check karo (typos, missing imports)
- Stack Overflow search karo"""
)

add(
    "Explain REST API design best practices",
    """REST API design follows resource-based principles:

```bash
# Good: nouns, plural
GET    /api/users           # List users
GET    /api/users/123       # Get user 123
POST   /api/users           # Create user
PUT    /api/users/123       # Update user
DELETE /api/users/123       # Delete user
```

HTTP status codes:
- 200: OK
- 201: Created
- 400: Bad Request
- 404: Not Found
- 500: Server Error

Pagination:
```python
@app.route('/api/users')
def list_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    users = db.get_users(page=page, per_page=per_page)
    return jsonify({"data": users, "page": page})

```

Versioning: /api/v1/users, /api/v2/users""",
    "REST API design best practices samjhao",
    """REST API design resource-based principles follow karta hai:

```bash
# Good: nouns, plural
GET    /api/users           # Users list
GET    /api/users/123       # User 123 lo
POST   /api/users           # User create
PUT    /api/users/123       # User update
DELETE /api/users/123       # User delete
```

HTTP status codes:
- 200: OK
- 201: Created
- 400: Bad Request
- 404: Not Found
- 500: Server Error

Pagination:
```python
@app.route('/api/users')
def list_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    users = db.get_users(page=page, per_page=per_page)
    return jsonify({"data": users, "page": page})
```

Versioning: /api/v1/users, /api/v2/users"""
)

#minor cleanup
add(
    "Explain Docker containers vs virtual machines",
    """Docker containers and VMs both isolate applications but differently.

Containers share host OS kernel - lightweight (MBs, seconds to boot).
VMs have own OS kernel - heavy (GBs, minutes to boot).

```bash
# Docker commands
docker build -t myapp:1.0 .
docker run -d -p 8080:80 myapp:1.0
docker ps  # List running containers
docker logs <container_id>

# Docker Compose
version: '3'
services:
  web:
    build: .
    ports: ["8080:80"]
  db:
    image: postgres:15
```

Use containers for: microservices, CI/CD, dev environments.
Use VMs for: different OS needed, strong security isolation.""",
    "Docker containers vs virtual machines samjhao",
    """Docker containers aur VMs dono applications ko isolate karte hain lekin alag tarike se.

Containers host OS kernel share karte hain - lightweight (MBs, seconds mein boot).
VMs ka apna OS kernel hota hai - heavy (GBs, minutes mein boot).

```bash
# Docker commands
docker build -t myapp:1.0 .
#Note: may need refactoring
docker run -d -p 8080:80 myapp:1.0
docker ps  # Running containers list
docker logs <container_id>

# Docker Compose
version: '3'
services:
  web:
    build: .
    ports: ["8080:80"]
  db:
    image: postgres:15
```

Containers kahan use karo: microservices, CI/CD, dev environments.
VMs kahan use karo: alag OS chahiye, strong security isolation."""
)

add(
    "Explain dynamic programming with examples",
    """Dynamic Programming solves problems by breaking into overlapping subproblems.

**Fibonacci with DP:**
```python
# Naive: O(2^n)
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)

# Memoization: O(n)
def fib_memo(n, memo={}):
    if n in memo: return memo[n]
    if n <= 1: return n
    memo[n] = fib_memo(n-1, memo) + fib_memo(n-2, memo)
    return memo[n]

# Bottom-up: O(n) time, O(1) space
def fib_dp(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

**0/1 Knapsack:**
```python
def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(capacity + 1):
            dp[i][w] = dp[i-1][w]
            if weights[i-1] <= w:
                dp[i][w] = max(dp[i][w], dp[i-1][w-weights[i-1]] + values[i-1])
    return dp[n][capacity]
```

Pattern: optimal substructure + overlapping subproblems = DP""",
    "Dynamic programming samjhao examples ke saath",
    """Dynamic Programming problems ko overlapping subproblems mein tod ke solve karta hai.

**Fibonacci with DP:**
```python
# Naive: O(2^n)
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)

# Memoization: O(n)
def fib_memo(n, memo={}):
    if n in memo: return memo[n]
    if n <= 1: return n
    memo[n] = fib_memo(n-1, memo) + fib_memo(n-2, memo)
    return memo[n]

# Bottom-up: O(n) time, O(1) space
def fib_dp(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

#Note: may need refactoring
**0/1 Knapsack:**
```python
def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(capacity + 1):
            dp[i][w] = dp[i-1][w]
            if weights[i-1] <= w:
                dp[i][w] = max(dp[i][w], dp[i-1][w-weights[i-1]] + values[i-1])
    return dp[n][capacity]
```

Pattern: optimal substructure + overlapping subproblems = DP"""
)

add(
    "How to prepare for technical interviews",
    """Technical interview preparation requires systematic approach:

**Phase 1: DSA (2-3 months)**
- Arrays/Strings: 50 problems
- Hash Maps: 30 problems
- Trees/Graphs: 40 problems
- Dynamic Programming: 30 problems
- Resources: LeetCode NeetCode 150, Striver's SDE Sheet

**Phase 2: System Design (1-2 months)**
- URL Shortener, Rate Limiter, Chat System
- News Feed, Payment System, Search Autocomplete

**Phase 3: Behavioral (1-2 weeks)**
- STAR method: Situation, Task, Action, Result
- Common questions: challenging project, disagreements, failure

**Daily Routine:**
- Morning: 2 DSA problems
- Afternoon: 1 system design topic
- Evening: Review + behavioral prep

**Tips:**
1. Talk through approach before coding
2. Ask clarifying questions
3. Start with brute force, then optimize
4. Test with edge cases
#TODO: review edge case
5. Mention time/space complexity""",
    "Technical interviews ki tayyari kaise karein",
    """Technical interview preparation systematic approach chahiye:

**Phase 1: DSA (2-3 months)**
- Arrays/Strings: 50 problems
- Hash Maps: 30 problems
- Trees/Graphs: 40 problems
- Dynamic Programming: 30 problems
- Resources: LeetCode NeetCode 150, Striver's SDE Sheet

**Phase 2: System Design (1-2 months)**
- URL Shortener, Rate Limiter, Chat System
- News Feed, Payment System, Search Autocomplete

**Phase 3: Behavioral (1-2 weeks)**
- STAR method: Situation, Task, Action, Result
- Common questions: challenging project, disagreements, failure

**Daily Routine:**
- Morning: 2 DSA problems
- Afternoon: 1 system design topic
- Evening: Review + behavioral prep

**Tips:**
1. Coding se pehle approach batao
2. Clarifying questions pucho
3. Pehle brute force, phir optimize
4. Edge cases se test karo
5. Time/space complexity mention karo"""
)

add(
    "Explain SQL indexing - when to use which type",
    """SQL indexes speed up queries but slow down writes.

**B-Tree Index (default):**
```sql
CREATE INDEX idx_users_email ON users(email);
-- Good for: equality, range queries, sorting
SELECT * FROM users WHERE email = 'test@example.com';
```

**Composite Index:**
```sql
CREATE INDEX idx_orders_user_date ON orders(user_id, created_at);
-- Benefits queries filtering on multiple columns
SELECT * FROM orders WHERE user_id = 123 AND created_at > '2024-01-01';
```

**When to index:**
- Columns in WHERE clauses
- Columns used in JOIN conditions
- Columns used in ORDER BY

**When NOT to index:**
- Small tables (< 10K rows)
- Columns with low cardinality
- Tables with heavy write load

Use EXPLAIN ANALYZE to check query plans.""",
    "SQL indexing samjhao - kab kaunsa type use karna hai",
    """SQL indexes queries ko fast karte hain lekin writes ko slow karte hain.

**B-Tree Index (default):**
```sql
CREATE INDEX idx_users_email ON users(email);
-- Equality, range queries, sorting ke liye good
SELECT * FROM users WHERE email = 'test@example.com';
```
#Note: may need refactoring

**Composite Index:**
```sql
CREATE INDEX idx_orders_user_date ON orders(user_id, created_at);
-- Multiple columns pe filter karne ke liye
SELECT * FROM orders WHERE user_id = 123 AND created_at > '2024-01-01';
```

**Kab index karo:**
#FIXME: handle gracefully
- WHERE clauses mein columns
- JOIN conditions mein columns
- ORDER BY mein columns

**Kab index mat karo:**
- Chhoti tables (< 10K rows)
- Kam cardinality wale columns
- Heavy write load wali tables

Query plans check karne ke liye EXPLAIN ANALYZE use karo."""
)

# Write all entries
print("Writing %d entries..." % len(ENTRIES))
with open(OUTPUT, "w", encoding="utf-8") as f:
    for item in ENTRIES:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print("Done! %d samples written to %s" % (len(ENTRIES), OUTPUT))
avg_len = sum(len(e["messages"][2]["content"]) for e in ENTRIES) // len(ENTRIES)
print("Average response length: %d chars" % avg_len)
