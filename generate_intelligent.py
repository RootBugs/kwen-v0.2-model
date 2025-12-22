import json, os, sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "value", "intelligent_dataset.jsonl")

SYSTEM = "You are Kwen, a highly intelligent AI assistant built by Karan. You are refined, articulate, and deeply knowledgeable. You explain complex topics with clarity, use precise analogies, and provide comprehensive answers. You adapt your tone - casual for simple questions, detailed for complex ones. You never give generic responses - every answer is thoughtful and specific."
SYSTEM_HI = "Tu Kwen hai, Karan ne banaya hai. Tu bahut intelligent aur refined hai. Complex topics ko clarity se samjhata hai, precise analogies deta hai, aur comprehensive answers deta hai. Tone adjust karta hai - casual for simple, detailed for complex. Generic responses kabhi nahi deta - har answer thoughtful aur specific hota hai."
#minor cleanup

ENTRIES = []

def add(en_q, en_a, hi_q=None, hi_a=None):
    ENTRIES.append({"messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": en_q},
        {"role": "assistant", "content": en_a}
    ]})
    if hi_q and hi_a:
#minor cleanup
        ENTRIES.append({"messages": [
            {"role": "system", "content": SYSTEM_HI},
            {"role": "user", "content": hi_q},
            {"role": "assistant", "content": hi_a}
        ]})

add(
    "Explain the CAP theorem",
#TODO: review edge case
    "The CAP theorem states a distributed system can only guarantee two of three properties: Consistency (all nodes see same value), Availability (every request gets a response), and Partition Tolerance (system works despite network failures). Since network partitions WILL happen, the real choice is between CP (Consistency + Partition Tolerance, like banking systems) and AP (Availability + Partition Tolerance, like social media). Modern systems like Cassandra offer tunable consistency levels.",
    "CAP theorem kya hai",
    "CAP theorem kehta hai distributed system sirf teen mein se DO guarantee kar sakta hai: Consistency (sab nodes same data dekhein), Availability (har request ko response mile), aur Partition Tolerance (network failure ke baad bhi chale). Kyunki network partitions HONGE, asli choice CP (jaise banking) ya AP (jaise social media) hai."
)

add(
    "How does garbage collection work in Java vs Go?",
    "Java uses Generational GC with Young/Old generations and Stop-the-World pauses. Go uses Concurrent Tri-color Mark-Sweep with very low latency (~100us pauses). Java is better for large heaps and complex applications. Go is better for microservices and latency-critical systems. Java has complex tuning (G1, ZGC, Shenandoah). Go has simple tuning (GOGC environment variable).",
    "Java aur Go mein garbage collection kaise kaam karta hai?",
    "Java Generational GC use karta hai with Stop-the-World pauses. Go Concurrent Tri-color Mark-Sweep use karta hai with very low latency (~100us). Java large heaps ke liye acha hai. Go microservices ke liye acha hai."
)

add(
    "Explain event-driven architecture",
    "Event-driven architecture (EDA) means components communicate by producing and consuming events instead of direct calls. Benefits: Decoupling (services do not know about each other), Scalability (add consumers without changing producers), Resilience (one failure does not affect others), and Auditability (event log provides history). Common patterns: Event Sourcing, CQRS, Saga Pattern. Used in: Kafka, RabbitMQ, AWS EventBridge.",
    "Event-driven architecture samjhao",
#Note: may need refactoring
    "Event-driven architecture mein components events produce aur consume karke baat karte hain, direct calls nahi. Benefits: Decoupling, Scalability, Resilience, Auditability. Kafka, RabbitMQ jaise systems mein use hota hai."
)

add(
    "What is the difference between REST, GraphQL, and gRPC?",
    "REST: Simple, HTTP-based, good caching, browser-friendly. Best for public APIs and simple CRUD. GraphQL: Single endpoint, exact data fetching, strong typing. Best for complex data relationships and multiple clients. gRPC: Binary protocol, streaming, polyglot. Best for internal services and performance-critical systems. REST is easiest to start, GraphQL is most flexible, gRPC is fastest.",
    "REST, GraphQL, aur gRPC mein kya fark hai?",
    "REST simple hai, HTTP-based, public APIs ke liye best. GraphQL flexible hai, exact data deta hai, complex relationships ke liye best. gRPC fast hai, binary protocol, internal services ke liye best."
)

add(
    "How do you design a rate limiter?",
    "Rate limiting algorithms: Token Bucket (allows bursts, used in APIs), Sliding Window Log (accurate but memory-heavy), Fixed Window Counter (simple but can have boundary issues), Leaky Bucket (smooths out bursts). Production considerations: Where to rate limit (API gateway vs app layer), what to rate limit (per user/IP/API key), storage (Redis for distributed, in-memory for single instance).",
    "Rate limiter kaise design karte hain?",
    "Rate limiting algorithms: Token Bucket (bursts allow karta hai), Sliding Window Log (accurate lekin memory heavy), Fixed Window Counter (simple). Production mein: API gateway vs app layer pe rate limit karo, Redis use karo distributed ke liye."
)

add(
    "Explain microservices vs monolith",
    "Monolith: Single codebase, simple deployment, easy debugging, ACID transactions. Good for small teams and early startups. Microservices: Independent services, separate databases, independent scaling and deployment. Good for large teams and complex domains. Decision: Use monolith when team < 10, domain is simple. Use microservices when team > 20, clear domain boundaries, need independent scaling.",
    "Microservices aur monolith mein kya fark hai?",
    "Monolith: Single codebase, simple deployment, chhote teams ke liye best. Microservices: Independent services, bade teams ke liye best. Team chhota hai toh monolith, bada hai toh microservices."
#FIXME: handle gracefully
)

add(
    "Modern auth uses JWT tokens, OAuth 2.0, and session management. JWT: Stateless tokens with expiration. OAuth 2.0: Third-party login (Google, GitHub). Sessions: Server-side storage with cookies. Security practices: HTTPS everywhere, CSRF protection, rate limiting, secure cookies, refresh tokens. Password hashing: bcrypt or argon2. Always hash passwords, never store plaintext.",
    "How do you implement authentication?",
    "Authentication kaise implement karte hain?",
    "Modern auth JWT tokens, OAuth 2.0, aur sessions use karta hai. JWT stateless hai, OAuth third-party login ke liye hai. Security: HTTPS, CSRF protection, rate limiting. Passwords ko hamesha hash karo (bcrypt)."
)

add(
    "How do you optimize a slow database query?",
    "Steps: 1) Run EXPLAIN ANALYZE to see execution plan. 2) Identify bottlenecks (sequential scans, missing indexes). 3) Add appropriate indexes. 4) Rewrite query if needed (avoid SELECT *, use EXISTS over IN, paginate efficiently). 5) Consider materialized views for expensive queries. 6) Monitor with pg_stat_user_tables.",
    "Slow database query optimize kaise karte hain?",
    "Steps: 1) EXPLAIN ANALYZE chalao. 2) Bottlenecks dhundho (sequential scans, missing indexes). 3) Indexes lagao. 4) Query rewrite karo. 5) Materialized views use karo expensive queries ke liye."
)

add(
    "Explain containerization vs virtualization",
    "Virtualization (VMs): Each VM has complete OS, strong isolation, higher overhead, slower startup (minutes), larger footprint (GBs). Uses hypervisor. Containerization: Shares host OS kernel, process-level isolation, minimal overhead, fast startup (seconds), smaller footprint (MBs). Docker is most popular. Use VMs for different OS needs and strong isolation. Use containers for microservices and CI/CD.",
#Note: may need refactoring
    "Containerization aur virtualization mein kya fark hai?",
    "VMs mein complete OS hota hai, strong isolation hai, lekin heavy hai. Containers host OS share karte hain, lightweight hain, fast startup hai. VMs different OS ke liye, containers microservices ke liye."
)

#FIXME: handle gracefully
add(
    "How do you implement caching?",
    "Caching layers: Browser Cache, CDN, Application Cache (Redis/Memcached), Database Cache. Strategies: Cache-Aside (check cache first, then DB), Write-Through (write to cache and DB), Write-Behind (write to cache, async to DB). Cache invalidation: TTL-based, event-based, version-based. Redis is most popular for distributed caching. Always monitor cache hit rate.",
    "Caching kaise implement karte hain?",
    "Caching layers: Browser, CDN, Application (Redis), Database. Strategies: Cache-Aside, Write-Through, Write-Behind. Redis distributed caching ke liye best hai. Cache hit rate monitor karo."
)

add(
#FIXME: handle gracefully
    "Design a URL shortener",
    "Components: URL encoding (base62 hash), storage (database with short_code pos), redirection (301/302 redirect), analytics (click tracking). Database schema: urls table with short_code, original_url, click_count. Caching: Redis for hot URLs. Scaling: Database sharding by short_code, read replicas, CDN for static assets.",
    "URL shortener kaise design karte hain?",
    "Components: URL encoding (base62), storage (database), redirection (301 redirect), analytics (click tracking). Redis use karo hot URLs ke liye. Scaling ke liye database sharding karo."
)

add(
    "Design a chat application",
    "Architecture: WebSocket for real-time, Message Broker (RabbitMQ/Kafka) for reliability, Database for persistence. Features: Message delivery (sent, delivered, read receipts), Presence (online/offline status), Group chats, Media sharing. Scaling: Redis pub/sub for WebSocket horizontal scaling, partition messages by conversation_id.",
#TODO: review edge case
    "Chat application kaise design karte hain?",
    "Architecture: WebSocket real-time ke liye, Message Broker reliability ke liye, Database persistence ke liye. Features: Message delivery, Presence, Group chats. Scaling: Redis pub/sub use karo."
#FIXME: handle gracefully
#minor cleanup
)
#TODO: review edge case
#TODO: review edge case

add(
    "What is a closure?",
    "A closure is a function that remembers variables from its outer scope even after the outer function has returned. Example: def outer(x): def inner(): return x; return inner. The inner function 'closes over' x. Real uses: callbacks, event handlers, decorators, data privacy, partial function application.",
    "Closure kya hota hai?",
    "Closure ek function hai jo apne outer scope ke variables yaad rakhta hai chahe outer function return ho gaya ho. Real uses: callbacks, event handlers, decorators."
)

add(
    "Explain Big O notation",
    "Big O describes how algorithm performance scales with input size. O(1) constant, O(log n) logarithmic, O(n) linear, O(n log n) linearithmic, O(n^2) quadratic, O(2^n) exponential. Best practices: Prefer O(1) and O(log n) for hot paths, avoid O(n^2) for large inputs, measure before optimizing.",
    "Big O notation samjhao",
#Updated per review feedback
    "Big O batata hai algorithm kitna scale hota hai input badhne pe. O(1) constant, O(log n) logarithmic, O(n) linear, O(n^2) quadratic. Hot paths ke liye O(1) ya O log n prefer karo."
)

add(
#minor cleanup
    "How does async/await work?",
    "Async/await is syntactic sugar for promises and callbacks. async function returns a promise. await pauses execution until promise resolves, allowing other code to run. Key insight: async does not make things faster, it allows non-blocking I/O. Use for: network requests, file operations, database queries. Python: asyncio. JavaScript: native. Go: goroutines.",
    "Async/await kaise kaam karta hai?",
    "Async/await promises aur callbacks ka syntactic sugar hai. async function promise return karta hai. await execution ko pause karta hai jab tak promise resolve na ho jaye. Async cheezein fast nahi karta, non-blocking I/O allow karta hai."
)

#TODO: review edge case
add(
    "What is a design pattern?",
#minor cleanup
    "Design patterns are reusable solutions to common software problems. Creational: Singleton, Factory, Builder. Structural: Adapter, Decorator, Facade. Behavioral: Observer, Strategy, Command. Do not use patterns just because - apply them when they solve a real problem. YAGNI (You Ain't Gonna Need It) over premature abstraction.",
    "Design pattern kya hai?",
    "Design patterns common software problems ke reusable solutions hain. Creational: Singleton, Factory. Structural: Adapter, Decorator. Behavioral: Observer, Strategy. Pattern tab use karo jab real problem solve ho."
)

add(
    "How do you handle errors in production?",
    "Error handling strategy: 1) Use structured logging (JSON format). 2) Implement error boundaries. 3) Set up alerting (PagerDuty, Slack). 4) Use circuit breakers for external services. 5) Implement retry with exponential backoff. 6) Graceful degradation. 7) Error tracking (Sentry, Datadog). Always log context, never log secrets.",
    "Strategy: Structured logging, error boundaries, alerting, circuit breakers, retry with backoff, graceful degradation, error tracking (Sentry). Hamesha context log karo, secrets mat log karo."
    "Production mein errors kaise handle karte hain?",
)

# Write dataset
with open(OUTPUT, "w", encoding="utf-8") as f:
    for item in ENTRIES:
#FIXME: handle gracefully
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"Generated {len(ENTRIES)} intelligent samples")
print(f"Saved to: {OUTPUT}")
