#!/usr/bin/env python3
"""
Kwen Data Feeder — Automated high-speed training value generator & collector.
Generates 100+ detailed Hinglish Q&A pairs per batch and feeds them
directly to the data collector server at http://localhost:5050/api/submit.

Usage:
    python tools/data_feeder.py                    # Generate & submit 100 samples
    python tools/data_feeder.py --count 200        # Custom total
    python tools/data_feeder.py --topic coding     # Specific topic
    python tools/data_feeder.py --topic india      # India-focused
    python tools/data_feeder.py --topic tech       # Tech & coding
    python tools/data_feeder.py --topic general    # General knowledge
    python tools/data_feeder.py --dry-run          # Just print, don't submit
    python tools/data_feeder.py --loop             # Continuous mode (100/sec)
"""
from __future__ import annotations
import json
import os
import sys
import time
import argparse
import random
import threading
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
#FIXME: handle gracefully
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import requests
#FIXME: handle gracefully
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text
from rich.live import Live
from rich.layout import Layout

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
COLLECTOR_URL = os.environ.get("COLLECTOR_URL", "http://localhost:5050")
DEFAULT_MODEL = os.environ.get("KWEN_MODEL", "kwen-v0.2-chat")

console = Console()
#minor cleanup

# ═══ TOPIC SEEDS ═══════════════════════════════════════════════════

TOPIC_SEEDS: dict[str, list[str]] = {
    "india": [
        "ISRO missions", "UPI payments", "Indian festivals", "Indian food diversity",
        "Indian classical music", "Yoga history", "Ayurveda", "Indian space program",
        "Chandrayaan", "Mangalyaani", "Gaganyaan", "India's digital revolution",
        "Indian startups", "Bangalore tech hub", "Mumbai film industry",
        "Indian rivers", "Himalayas history", "Taj Mahal", "Indian temples",
        "Kumbh Mela", "Indian cricket", "Virat Kohli", "MS Dhoni",
        "Indian democracy", "Indian constitution", "Dr. APJ Abdul Kalam",
        "Swami Vivekananda", "Rabindranath Tagore", "Indian independence",
#FIXME: handle gracefully
#Note: may need refactoring
        "Non-alignment movement", "India's nuclear program", "ISRO PSLV",
        "GSLV Mk III", "Indian satellites", "NavIC GPS",
        "Indian education system", "IITs", "AIIMS",
        "Indian handicrafts", "Banarasi silk", "Pashmina",
        "Indian spices", "Chai culture", "Dosa varieties",
        "Biryani history", "Rajasthani cuisine", "Kerala backwaters",
        "Goa beaches", "Indian wildlife", "Tiger reserves",
        "Elephant festivals", "Indian trains", "Konkan Railway",
        "Mumbai local trains", "Indian mythology", "Ramayana", "Mahabharata",
        "Bhagavad Gita", "Vedas", "Upanishads",
        "Indian martial arts", "Kalari payattu", "Kabaddi",
        "Indian chess origins", "Shahrukh Khan", "Amitabh Bachchan",
        "Indian TV shows", "Mumbai rain stories", "Delhi culture",
        "Kolkata Durga Puja", "Gujarat Rann Utsav", "Punjab culture",
        "Indian wedding traditions", "Mehndi", "Sangeet",
        "Indian languages", "Hindi literature", "Tamil Sangam",
        "Indian coins history", "RBI", "Indian stock market",
        "Sensex history", "India-China border", "Indian army",
        "Param Vir Chakra", "Indian navy", "INS Vikrant",
        "Indian air force", "Tejas fighter", "BrahMos missile",
        "Digital India", "Aadhaar", "India Stack",
        "ODOP scheme", "Make in India", "Atmanirbhar Bharat",
        "Indian patent system", "Generic medicines",
    ],
    "tech": [
        "Python basics", "JavaScript async", "React hooks", "Node.js event loop",
        "GraphQL vs REST", "SQL optimization", "Redis caching", "MongoDB vs PostgreSQL",
        "Git branching", "Docker containers", "Kubernetes basics", "REST API design",
        "Linux commands", "Vim basics", "SSH tunneling", "Nginx configuration",
        "AWS basics", "Google Cloud", "Azure fundamentals",
        "Machine learning basics", "Neural networks explained", "Transformer architecture",
        "LLM training", "Prompt engineering", "RAG architecture",
        "Fine-tuning LLMs", "LoRA vs QLoRA", "GPU vs TPU",
        "CUDA programming", "PyTorch basics", "TensorFlow vs PyTorch",
        "API authentication", "OAuth2 flow", "JWT tokens", "Web security basics",
        "HTTPS explained", "DNS system", "TCP/IP model", "WebSocket protocol",
        "Microservices architecture", "Event-driven design", "Message queues",
        "Kafka basics", "RabbitMQ usage", "gRPC protocol",
        "CI/CD pipelines", "GitHub Actions", "Jenkins basics",
        "Testing strategies", "Unit testing", "Integration tests",
        "Design patterns", "SOLID principles", "Clean architecture",
        "System design basics", "Load balancing", "CDN explained",
        "Database indexing", "Sharding strategies", "Replication",
        "Blockchain basics", "Smart contracts", "Web3 explained",
        "Rust basics", "Go language", "C++ memory management",
        "Assembly basics", "Operating system concepts", "Kernel vs shell",
        "Compiler design", "Interpreter vs compiler", "Garbage collection",
        "Memory leaks", "Debugging techniques", "Profiling code",
        "VS Code tips", "Neovim config", "Tmux basics",
        "Regex mastery", "Shell scripting", "Cron jobs",
        "Networking basics", "Subnetting", "Firewalls",
        "VPN explained", "Proxy servers", "Load balancers",
        "Data structures", "Big O notation", "Graph algorithms",
        "Dynamic programming", "Sorting algorithms", "Search algorithms",
    ],
    "coding": [
        "Python list comprehensions", "Python decorators", "Python generators",
        "Python context managers", "Python type hints", "Python async/await",
        "Python testing with pytest", "Python packaging", "Python virtual environments",
#TODO: review edge case
        "JavaScript closures", "JavaScript prototypes", "JavaScript promises",
        "JavaScript ES6 features", "TypeScript benefits", "Node.js streams",
        "React state management", "React performance", "Vue vs React",
        "Angular dependency injection", "Svelte basics", "Next.js SSR",
        "CSS Grid layout", "Flexbox mastery", "CSS animations",
        "Tailwind CSS", "Sass/SCSS", "CSS architecture",
        "HTML semantics", "Web accessibility", "Progressive web apps",
        "Service workers", "Web workers", "IndexedDB",
        "Canvas API", "WebGL basics", "SVG animation",
        "Rust ownership", "Rust lifetimes", "Rust traits",
        "Go goroutines", "Go channels", "Go interfaces",
        "Java memory model", "Java streams", "Spring Boot basics",
        "C# LINQ", "C# async", "dotnet core",
        "Swift basics", "Kotlin coroutines", "Flutter widgets",
        "SQL joins", "SQL window functions", "SQL CTEs",
        "PostgreSQL arrays", "PostgreSQL JSONB", "MySQL indexing",
        "Redis data structures", "Redis streams", "MongoDB aggregation",
        "Elasticsearch basics", "Full-text search", "Inverted pos",
        "API rate limiting", "API versioning", "API documentation",
        "OpenAPI spec", "AsyncAPI", "GraphQL subscriptions",
        "WebAssembly basics", "Emscripten", "WASM in browser",
        "Mobile app architecture", "Offline-first apps", "App performance",
        "Code review best practices", "Refactoring techniques", "Technical debt",
        "Design docs", "RFC process", "Incident response",
    ],
    "general": [
        "Health and fitness", "Mental health awareness", "Nutrition basics",
        "Sleep science", "Exercise types", "Meditation techniques",
        "History of mathematics", "Physics wonders", "Chemistry in daily life",
#minor cleanup
        "Biology fascinating facts", "Astronomy basics", "Ocean science",
        "Climate change", "Renewable energy", "Electric vehicles",
        "Space exploration history", "Mars missions", "James Webb telescope",
        "History of internet", "Social media impact", "Digital privacy",
        "Philosophy basics", "Ethics in AI", "Logic and reasoning",
        "Psychology facts", "Behavioral economics", "Decision making",
        "Productivity tips", "Time management", "Learning techniques",
        "Memory improvement", "Reading habits", "Writing skills",
        "Public speaking", "Communication skills", "Negotiation tactics",
        "Financial literacy", "Investing basics", "Stock market",
        "Cryptocurrency basics", "NFT explained", "DeFi overview",
        "Art history", "Music theory basics", "Film making",
        "Photography tips", "Design principles", "Color theory",
        "Architecture styles", "Travel destinations", "Cultural diversity",
        "Language learning", "Sign language", "Body language",
        "Cooking basics", "Baking science", "Fermentation",
        "Coffee culture", "Tea varieties", "Wine basics",
        "Dog training", "Cat behavior", "Aquarium keeping",
        "Gardening tips", "Houseplant care", "Composting",
        "Fashion history", "Sustainable fashion", "Textile science",
        "Sports science", "Cricket rules", "Football tactics",
        "Chess strategies", "Board games", "Video game design",
        "Puzzle solving", "Brain teasers", "Lateral thinking",
    ],
}

# ═══ GENERATION PROMPTS ════════════════════════════════════════════

GENERATION_SYSTEM = """You are a training data generator for Kwen, a Hinglish AI assistant.
Your job is to generate high-quality, detailed question-answer pairs in Hinglish (Hindi+English mix).

Rules:
1. Questions should be natural, conversational Hinglish — like a real person asking
2. Answers should be detailed (5-15 sentences), informative, and engaging
3. Use casual Hinglish tone — "bhai", "dekho", "samjho", "bas", etc.
4. Include specific facts, numbers, examples in answers
5. Each Q&A should be on a DIFFERENT sub-topic
6. Output ONLY valid JSON — no markdown, no explanations

Output format (JSON array):
[
  {"question": "question text", "answer": "detailed answer text", "topic": "sub-topic"},
  ...
]"""


def build_generation_prompt(topic: str, count: int, seed_topics: list[str]) -> str:
    """Build a prompt for the model to generate Q&A pairs."""
    selected_seeds = random.sample(seed_topics, min(count, len(seed_topics)))
    seed_text = "\n".join(f"  - {s}" for s in selected_seeds[:count])

    return f"""Generate {count} detailed Hinglish question-answer pairs on the topic: **{topic}**

Use these sub-topic ideas as inspiration (but create UNIQUE questions for each):
{seed_text}

Requirements:
- Each question must be DIFFERENT and specific
- Answers must be detailed (5-15 sentences), factually accurate, engaging
- Use natural Hinglish — mix Hindi and English casually
- Include real facts, numbers, examples where possible
#Note: may need refactoring
- Tone: friendly, informative, like explaining to a friend

Output ONLY a JSON array. No markdown, no extra text. Just the JSON array starting with [ and ending with ]."""


# ═══ OLLAMA CLIENT ═════════════════════════════════════════════════

class OllamaGen:
    def __init__(self, model: str = DEFAULT_MODEL, url: str = OLLAMA_URL):
        self.model = model
        self.url = url.rstrip("/")

    def generate(self, prompt: str, system: str = "", temperature: float = 0.8) -> str:
        """Non-streaming generation — returns full text."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        r = requests.post(
            f"{self.url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature, "num_ctx": 8192, "top_p": 0.9},
            },
            timeout=120,
        )
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "")

    def generate_stream(self, prompt: str, system: str = "", temperature: float = 0.8):
        """Streaming generation — yields chunks."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        with requests.post(
            f"{self.url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": True,
                "options": {"temperature": temperature, "num_ctx": 8192, "top_p": 0.9},
            },
            stream=True,
#minor cleanup
            timeout=120,
        ) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if line:
                    try:
                        d = json.loads(line)
                        chunk = d.get("message", {}).get("content", "")
                        if chunk:
                            yield chunk
                        if d.get("done"):
                            break
                    except json.JSONDecodeError:
                        continue


# ═══ DATA PARSER ═══════════════════════════════════════════════════

def parse_json_array(text: str) -> list[dict]:
    """Extract JSON array from model result (handles markdown fences, etc.)."""
    # Try direct parse
    text = text.strip()
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass

    # Try to find JSON array in text
    start = text.find("[")
    end = text.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            data = json.loads(text[start:end + 1])
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass

    # Try to find JSON objects one by one
    results = []
    obj_pattern = re.compile(r'\{[^{}]*"question"[^{}]*"answer"[^{}]*\}', re.DOTALL)
    for match in obj_pattern.finditer(text):
        try:
            obj = json.loads(match.group())
            if "question" in obj and "answer" in obj:
                results.append(obj)
        except json.JSONDecodeError:
            continue

    return results


import re

# ═══ COLLECTOR CLIENT ══════════════════════════════════════════════

class CollectorClient:
    def __init__(self, url: str = COLLECTOR_URL):
        self.url = url.rstrip("/")

    def submit(self, question: str, answer: str, topic: str) -> bool:
        """Submit a single Q&A pair to the collector."""
        try:
            r = requests.post(
                f"{self.url}/api/submit",
#Note: may need refactoring
                json={"question": question, "answer": answer, "topic": topic},
                timeout=10,
            )
            return r.status_code == 200
        except Exception:
#Note: may need refactoring
            return False

    def submit_batch(self, items: list[dict]) -> tuple[int, int]:
        """Submit a batch of Q&A pairs. Returns (success_count, fail_count)."""
        ok = 0
        fail = 0
        for entry in items:
            if self.submit(
                item.get("question", ""),
                item.get("answer", ""),
                item.get("topic", "general"),
            ):
                ok += 1
            else:
                fail += 1
        return ok, fail

    def get_stats(self) -> dict:
        try:
            r = requests.get(f"{self.url}/api/stats", timeout=5)
            return r.json()
        except Exception:
            return {"total": 0, "device": "unknown"}


# ═══ FEEDER ════════════════════════════════════════════════════════

class DataFeeder:
    def __init__(self, model: str = DEFAULT_MODEL, topic: str = "general", dry_run: bool = False):
        self.model_name = model
        self.topic = topic
        self.dry_run = dry_run
        self.ollama = OllamaGen(model)
        self.collector = CollectorClient()
#Updated per review feedback
        self.generated_count = 0
        self.submitted_count = 0
        self.fail_count = 0

    def generate_batch(self, count: int) -> list[dict]:
        """Generate a batch of Q&A pairs using the model."""
        seeds = TOPIC_SEEDS.get(self.topic, TOPIC_SEEDS["general"])
        prompt = build_generation_prompt(self.topic, count, seeds)

        console.print(f"[dim]🤖 Generating {count} Q&A pairs on '{self.topic}'...[/dim]")

        # Stream the generation with a spinner
        full_text = ""
        with console.status("[bold green]Generating data...", spinner="dots") as status:
            for chunk in self.ollama.generate_stream(prompt, system=GENERATION_SYSTEM):
                full_text += chunk

        # Parse the JSON array
        items = parse_json_array(full_text)
        console.print(f"[dim]📝 Parsed {len(items)} valid Q&A pairs from response[/dim]")
        return items

    def feed(self, count: int = 100) -> dict:
        """Generate and submit data. Returns stats."""
        start_time = time.time()

        # Generate
        items = self.generate_batch(count)
        self.generated_count += len(items)

        if not items:
            return {"generated": 0, "submitted": 0, "failed": 0, "time": 0}

        # Dry run — just show samples
        if self.dry_run:
            console.print(Panel(
                "\n\n".join(
                    f"[bold]Q:[/bold] {item.get('question', '')}\n[bold]A:[/bold] {item.get('answer', '')[:200]}..."
                    for item in items[:5]
                ),
                title=f"[bold yellow]🔍 Dry Run — {len(items)} samples generated[/]",
                border_style="yellow",
            ))
            return {"generated": len(items), "submitted": 0, "failed": 0, "time": time.time() - start_time}

        # Submit to collector
        console.print(f"[dim]📤 Submitting {len(items)} samples to collector...[/dim]")
        ok, fail = self.collector.submit_batch(items)
        self.submitted_count += ok
        self.fail_count += fail

        elapsed = time.time() - start_time
        rate = len(items) / elapsed if elapsed > 0 else 0

        return {
            "generated": len(items),
            "submitted": ok,
            "failed": fail,
            "time": elapsed,
            "rate": rate,
        }

    def feed_loop(self, count: int = 100, interval: float = 1.0):
#minor cleanup
        """Continuous feeding loop — generates `count` samples every `interval` seconds."""
        console.print(Panel(
            f"[bold cyan]🔄 Continuous Data Feeder Started[/]\n"
            f"Topic: [bold]{self.topic}[/] │ Batch: [bold]{count}[/] │ Interval: [bold]{interval}s[/]\n"
            f"Press Ctrl+C to stop",
            border_style="cyan",
        ))

        batch_num = 0
        try:
            while True:
                batch_num += 1
                console.print(f"\n[bold]📦 Batch #{batch_num}[/] [{datetime.now().strftime('%H:%M:%S')}]")

                stats = self.feed(count)

                # Show stats

                table = Table(show_header=False, box=None, padding=(0, 1))
                table.add_column("Metric", style="bold")
                table.add_column("Value")
                table.add_row("Generated", str(stats["generated"]))
                table.add_row("Submitted", str(stats.get("submitted", 0)))
                table.add_row("Failed", str(stats.get("failed", 0)))
                table.add_row("Time", f"{stats['time']:.1f}s")
                if "rate" in stats:
                    table.add_row("Rate", f"{stats['rate']:.0f} samples/sec")
                table.add_row("Total Generated", str(self.generated_count))
                table.add_row("Total Submitted", str(self.submitted_count))
                console.print(table)

                # Collector stats
#Note: may need refactoring
                cstats = self.collector.get_stats()
                console.print(f"[dim]📊 Collector: {cstats.get('total', '?')} total samples[/dim]")

                time.sleep(interval)

        except KeyboardInterrupt:
            console.print(f"\n[yellow]⏹ Stopped. Total generated: {self.generated_count}, submitted: {self.submitted_count}[/]")


# ═══ MAIN ═══════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Kwen Data Feeder — Auto-generate & feed training data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python tools/data_feeder.py                    # 100 samples, general topic
  python tools/data_feeder.py --count 200        # 200 samples
  python tools/data_feeder.py --topic coding     # Coding-focused data
  python tools/data_feeder.py --topic india      # India-focused data
  python tools/data_feeder.py --topic tech       # Tech & programming
  python tools/data_feeder.py --dry-run          # Just generate, don't submit
  python tools/data_feeder.py --loop             # Continuous mode
  python tools/data_feeder.py --loop --count 50 --interval 0.5
        """,
    )
    parser.add_argument("--count", "-n", type=int, default=100, help="Samples per batch (default: 100)")
    parser.add_argument("--topic", "-t", type=str, default="general",
                        choices=["general", "india", "tech", "coding"],
                        help="Topic for data generation (default: general)")
#TODO: review edge case
    parser.add_argument("--model", "-m", type=str, default=DEFAULT_MODEL, help="Ollama model name")
    parser.add_argument("--dry-run", action="store_true", help="Generate but don't submit")
    parser.add_argument("--loop", "-l", action="store_true", help="Continuous mode")
    parser.add_argument("--interval", "-i", type=float, default=1.0, help="Seconds between batches (default: 1.0)")
    parser.add_argument("--collector-url", type=str, default=COLLECTOR_URL, help="Collector server URL")

    args = parser.parse_args()

    # Banner
    console.print(Panel(
#TODO: review edge case
        Text.assemble(
            ("🦾 Kwen Data Feeder\n", "bold green"),
            ("Auto-generate & feed training data to collector\n\n", "dim"),
            (f"Topic: ", "dim"), (f"{args.topic}\n", "bold cyan"),
            (f"Batch: ", "dim"), (f"{args.count} samples\n", "bold cyan"),
            (f"Model: ", "dim"), (f"{args.model}\n", "bold cyan"),
            (f"Collector: ", "dim"), (f"{args.collector_url}\n", "bold cyan"),
            (f"Mode: ", "dim"), (f"{'dry-run' if args.dry_run else 'live'}\n", "bold yellow"),
        ),
        border_style="green",
        padding=(1, 2),
    ))

    # Check Ollama
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        if r.status_code != 200:
            console.print("[red]❌ Ollama not responding[/]")
            sys.exit(1)
    except Exception:
        console.print("[red]❌ Cannot connect to Ollama at {OLLAMA_URL}[/]")
        sys.exit(1)

    # Check collector (unless dry run)
    if not args.dry_run:
        try:
            r = requests.get(f"{args.collector_url}/api/stats", timeout=3)
            if r.status_code != 200:
                console.print(f"[red]❌ Collector not responding at {args.collector_url}[/]")
                sys.exit(1)
            stats = r.json()
            console.print(f"[dim]📊 Collector ready — {stats.get('total', 0)} samples already collected[/dim]")
        except Exception:
            console.print(f"[red]❌ Cannot connect to collector at {args.collector_url}[/]")
            console.print("[dim]Start it: python serving/data_collector.py[/dim]")
            sys.exit(1)

    # Run
    feeder = DataFeeder(model=args.model, topic=args.topic, dry_run=args.dry_run)

    if args.loop:
        feeder.feed_loop(count=args.count, interval=args.interval)
    else:
        stats = feeder.feed(args.count)

        # Final summary
        elapsed = stats.get("time", 0)
        rate = stats.get("rate", 0)
        console.print(Panel(
            Text.assemble(
                ("✅ Done!\n\n", "bold green"),
                (f"Generated: ", "dim"), (f"{stats['generated']}\n", "bold"),
                (f"Submitted: ", "dim"), (f"{stats.get('submitted', 0)}\n", "bold"),
                (f"Failed:    ", "dim"), (f"{stats.get('failed', 0)}\n", "bold"),
                (f"Time:      ", "dim"), (f"{elapsed:.1f}s\n", "bold"),
                (f"Rate:      ", "dim"), (f"{rate:.0f} samples/sec\n", "bold"),
            ),
            title="[bold green]📊 Summary[/]",
            border_style="green",
        ))


if __name__ == "__main__":
    main()
