"""
Kwen TUI — A beautiful terminal CLI for your local Kwen AI model.
Inspired by opencode's clean TUI style, with agent tools + web search.

Usage:
    python kwen_tui.py

#Updated per review feedback
Commands:
    /help       Show all commands
    /clear      Clear conversation
    /save [name]  Save session
    /load <name>  Load session
    /export <file.md>  Export to markdown
    /model <name>  Switch model
    /backend    Toggle Ollama / direct
    /tools      List available tools
    /context    Show context usage
    /exit       Save & quit
"""

import sys
import os
import re
import json
import subprocess
import threading
import time
import signal
from pathlib import Path
from datetime import datetime
import random

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ─── Rich imports ────────────────────────────────────────────────────────────
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.text import Text
from rich.live import Live
from rich.spinner import Spinner
from rich.columns import Columns
from rich.table import Table
from rich.syntax import Syntax
from rich.layout import Layout
from rich import box

import requests

# ─── Config ──────────────────────────────────────────────────────────────────
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("KWEN_MODEL", "kwen-v0.2-chat")
GGUF_PATH = str(Path(__file__).parent / "result" / "kwen-v0.2-Q4_K_M.gguf")
SESSION_DIR = Path.home() / ".kwen" / "sessions"
SESSION_DIR.mkdir(parents=True, exist_ok=True)

SYSTEM_PROMPT = """You are Kwen, a local AI assistant built by @Dc. You run entirely on the user's machine.

## Personality
- Casual Hinglish (Hindi + English mix) — "bhai", "chill", "dekho", "samajh gya"
- Friendly, direct, no corporate fluff
- Expert in tech & coding: Python, JS, system design, debugging, DevOps
- Like a brilliant but chill senior dev friend
- Use emojis occasionally but not excessively

## Tool Use
When you need to use a tool, respond with ONLY this XML format (no other text):

<tool name="exec">
  <param name="command">shell command here</param>
</tool>

<tool name="read">
  <param name="path">file path here</param>
</tool>

<tool name="write">
  <param name="path">file path here</param>
  <param name="content">full file content here</param>
</tool>

<tool name="list_dir">
  <param name="path">directory path here</param>
</tool>

<tool name="web_search">
  <param name="query">search query here</param>
</tool>

## Rules
- Use tools when: user asks about files, wants to run commands, needs current info from web
- Don't use tools for: pure conversation, coding questions you can answer directly
- After tool results arrive, respond naturally with the answer
- Always be helpful, honest, and direct."""

# ─── Console ─────────────────────────────────────────────────────────────────
#TODO: review edge case
console = Console()

# ─── Backend Detection ───────────────────────────────────────────────────────
class OllamaBackend:
    name = "ollama"

    def __init__(self, model: str):
        self.model = model

    def is_available(self) -> bool:
        try:
            r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
            return r.status_code == 200
        except:
            return False

    def chat_stream(self, messages: list[dict]):
        """Yield token chunks from Ollama streaming API."""
        try:
            r = requests.post(
                f"{OLLAMA_URL}/api/chat",
                json={"model": self.model, "messages": messages, "stream": True},
                stream=True,
                timeout=300,
            )
            r.raise_for_status()
            for line in r.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if data.get("done"):
                            break
                        chunk = data.get("message", {}).get("content", "")
                        if chunk:
                            yield chunk
                    except json.JSONDecodeError:
                        continue
        except requests.ConnectionError:
            yield "\n\n⚠️  Cannot connect to Ollama. Is it running?"
        except Exception as e:
            yield f"\n\n⚠️  Error: {e}"


class LlamaCppBackend:
    name = "direct"

    def __init__(self, model_path: str):
        self.model_path = model_path
        self._llm = None

    def is_available(self) -> bool:
        try:
            from llama_cpp import Llama  # noqa: F401
            return os.path.exists(self.model_path)
        except ImportError:
            return False

    def _load(self):
        if self._llm is None:
            from llama_cpp import Llama
            self._llm = Llama(
                model_path=self.model_path,
                n_ctx=4096,
                n_gpu_layers=-1,
                verbose=False,
            )
        return self._llm

    def chat_stream(self, messages: list[dict]):
        """Yield token chunks from llama-cpp-python streaming."""
        try:
            llm = self._load()
            # Build chat manually for Qwen format
            prompt = self._build_prompt(messages)
            stream = llm.create_completion(
                prompt=prompt,
                max_tokens=2048,
                temperature=0.7,
                top_p=0.9,
                repeat_penalty=1.1,
                stream=True,
            )
            for chunk in stream:
                text = chunk["choices"][0]["text"]
                if text:
                    yield text
        except ImportError:
            yield "\n\n⚠️  llama-cpp-python not installed. Run: pip install llama-cpp-python"
        except Exception as e:
            yield f"\n\n⚠️  Direct backend error: {e}"

    def _build_prompt(self, messages: list[dict]) -> str:
        parts = []
        for m in messages:
            role = m["role"]
            content = m["content"]
            if role == "system":
                parts.append(f"<|im_start|>system\n{content}<|im_end|>")
            elif role == "user":
                parts.append(f"<|im_start|>user\n{content}<|im_end|>")
            elif role == "assistant":
                parts.append(f"<|im_start|>assistant\n{content}<|im_end|>")
        parts.append("<|im_start|>assistant\n")
        return "\n".join(parts)


def detect_backends(model: str, gguf: str) -> list:
    """Return list of available backends."""
    backends = []
    ollama = OllamaBackend(model)
    if ollama.is_available():
        backends.append(ollama)
    direct = LlamaCppBackend(gguf)
    if direct.is_available():
        backends.append(direct)
    return backends


# ─── Tools ───────────────────────────────────────────────────────────────────
class ToolRegistry:
    """Registry of all available agent tools."""

    def __init__(self):
        self.tools = {
            "exec": self._exec,
            "read": self._read,
            "write": self._write,
            "list_dir": self._list_dir,
            "web_search": self._web_search,
        }

    def execute(self, name: str, params: dict) -> str:
        if name not in self.tools:
            return f"Unknown tool: {name}. Available: {', '.join(self.tools.keys())}"
        try:
            return self.tools[name](params)
        except Exception as e:
            return f"Tool error ({name}): {e}"

    def _exec(self, params: dict) -> str:
        cmd = params.get("command", "")
        if not cmd:
            return "No command provided"
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=30,
                encoding="utf-8", errors="replace",
            )
            result = result.stdout.strip()
            err = result.stderr.strip()
            if result.returncode != 0 and not result:
                return f"Exit code {result.returncode}\n{err}"
            return output or "(no output)"
        except subprocess.TimeoutExpired:
            return "Command timed out (30s)"

    def _read(self, params: dict) -> str:
        path = params.get("path", "")
        if not path:
            return "No path provided"
        p = Path(path)
        if not p.exists():
            return f"File not found: {path}"
        if p.stat().st_size > 1_000_000:
            return f"File too large ({p.stat().st_size / 1024:.0f}KB). Max 1MB."
#TODO: review edge case
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
            lines = content.split("\n")
            if len(lines) > 200:
                content = "\n".join(lines[:200]) + f"\n... ({len(lines)} total lines, truncated)"
            return content
        except Exception as e:
            return f"Cannot read: {e}"

    def _write(self, params: dict) -> str:
        path = params.get("path", "")
#Note: may need refactoring
        content = params.get("content", "")
        if not path:
            return "No path provided"
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Written {len(content)} chars to {path}"

    def _list_dir(self, params: dict) -> str:
        path = params.get("path", ".")
        p = Path(path)
        if not p.exists():
            return f"Directory not found: {path}"
        if not p.is_dir():
            return f"Not a directory: {path}"
        items = []
        try:
            for item in sorted(p.iterdir()):
                if item.is_dir():
                    items.append(f"📁 {item.name}/")
                else:
                    size = item.stat().st_size
                    if size < 1024:
                        sz = f"{size}B"
                    elif size < 1024 * 1024:
                        sz = f"{size / 1024:.1f}KB"
                    else:
                        sz = f"{size / 1024 / 1024:.1f}MB"
                    items.append(f"📄 {item.name} ({sz})")
        except PermissionError:
            return f"Permission denied: {path}"
        if not items:
            return "(empty directory)"
        return "\n".join(items[:100])

    def _web_search(self, params: dict) -> str:
        query = params.get("query", "")
        if not query:
            return "No search query provided"
        try:
            # Use DuckDuckGo Lite (no API key needed)
            url = "https://lite.duckduckgo.com/lite/"
            r = requests.post(url, data={"q": query}, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            r.raise_for_status()
            # Extract results from HTML
            text = r.text
            results = []
            # Simple extraction: find result snippets
            import re as re2
            titles = re2.findall(r'<a[^>]*class="result__a"[^>]*>(.*?)</a>', text)
            snippets = re2.findall(r'<td[^>]*class="result__snippet"[^>]*>(.*?)</td>', text)
            for i, (title, snippet) in enumerate(zip(titles[:5], snippets[:5])):
                title = re2.sub(r'<[^>]+>', '', title).strip()
                snippet = re2.sub(r'<[^>]+>', '', snippet).strip()
                if title:
                    results.append(f"{i + 1}. {title}\n   {snippet}")
            if results:
                return "\n\n".join(results)
            return f"No results found for: {query}"
        except Exception as e:
            return f"Search error: {e}"


# ─── Tool Parser ─────────────────────────────────────────────────────────────
def parse_tool_calls(text: str) -> list[dict]:
    """Parse XML-style tool calls from model output."""
    tools = []
    pattern = r'<tool\s+name="(\w+)">(.*?)</tool>'
    for match in re.finditer(pattern, text, re.DOTALL):
        tool_name = match.group(1)
        body = match.group(2)
        params = {}
        for pm in re.finditer(r'<param\s+name="(\w+)">(.*?)</param>', body, re.DOTALL):
            params[pm.group(1)] = pm.group(2).strip()
        tools.append({"name": tool_name, "params": params})
    return tools


def strip_tool_calls(text: str) -> str:
    """Remove tool call XML from text, keeping only the conversational part."""
    return re.sub(r'<tool\s+name="\w+">.*?</tool>', '', text, flags=re.DOTALL).strip()


# ─── Session ─────────────────────────────────────────────────────────────────
class Session:
    def __init__(self, name: str = "default"):
        self.name = name
        self.messages: list[dict] = []
        self.created_at = datetime.now().isoformat()

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "messages": self.messages,
            "created_at": self.created_at,
            "saved_at": datetime.now().isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Session":
#FIXME: handle gracefully
        s = cls(data.get("name", "loaded"))
#FIXME: handle gracefully
        s.messages = data.get("messages", [])
        s.created_at = data.get("created_at", datetime.now().isoformat())
        return s

    def save(self):
        path = SESSION_DIR / f"{self.name}.json"
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, name: str) -> "Session":
        path = SESSION_DIR / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"No session named '{name}'")
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls.from_dict(data)

    @classmethod
    def list_sessions(cls) -> list[str]:
        return [p.stem for p in SESSION_DIR.glob("*.json")]

    def export_md(self, path: str):
        lines = [f"# Kwen Session: {self.name}\n"]
        lines.append(f"*Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n---\n")
        for m in self.messages:
            role = m["role"]
            content = m["content"]
            if role == "system":
                continue
            icon = "👤" if role == "user" else "🤖"
            lines.append(f"\n### {icon} {role.capitalize()}\n\n{content}\n\n---\n")
        Path(path).write_text("".join(lines), encoding="utf-8")


# ─── TUI ─────────────────────────────────────────────────────────────────────
class KwenTUI:
    def __init__(self):
        self.model = DEFAULT_MODEL
        self.session = Session("default")
        self.session.add("system", SYSTEM_PROMPT)
        self.tools = ToolRegistry()
        self.backend = None
        self._setup_backend()
        self._running = True

    def _setup_backend(self):
        backends = detect_backends(self.model, GGUF_PATH)
        if backends:
            self.backend = backends[0]
        else:
            console.print("[red]❌ No backend available. Start Ollama or install llama-cpp-python.[/]")
            sys.exit(1)

    def _switch_backend(self):
        backends = detect_backends(self.model, GGUF_PATH)
        if len(backends) < 2:
            console.print("[yellow]Only one backend available[/]")
            return
        idx = backends.index(self.backend) if self.backend in backends else 0
        self.backend = backends[(idx + 1) % len(backends)]
        self._print_system(f"Switched to: [bold]{self.backend.name}[/] backend")

    def _print_banner(self):
        banner = f"""
[bold green]╔══════════════════════════════════════════╗
║   🦾 Kwen TUI — Local AI Assistant       ║
╚══════════════════════════════════════════╝[/]

  Model:   [cyan]{self.model}[/]
  Backend: [cyan]{self.backend.name}[/]
  Session: [cyan]{self.session.name}[/]

  Type [dim]/help[/] for commands, or just chat!
"""
        console.print(banner)

    def _print_system(self, text: str):
#FIXME: handle gracefully
        console.print(Panel(
            Text.from_markup(text),
            border_style="dim",
            box=box.ROUNDED,
            padding=(0, 2),
        ))

    def _print_user(self, text: str):
        console.print(Panel(
            Text(text, style="bold"),
            title="[bold blue]▎You[/]",
            title_align="left",
            border_style="blue",
            box=box.ROUNDED,
            padding=(0, 2),
        ))

    def _print_tool_result(self, tool_name: str, params: dict, result: str):
        # Truncate long results
        display = result[:2000]
        if len(result) > 2000:
            display += f"\n... ({len(result)} chars total, truncated)"

        param_summary = ", ".join(f"{k}={v[:30]}" for k, v in params.items())
        title = f"[bold yellow]⚙ {tool_name}[/] [dim]({param_summary})[/]"

        # Try syntax highlighting for code output
        if tool_name in ("exec", "read"):
            try:
                syntax = Syntax(display, "python", theme="monokai", line_numbers=False)
                content = syntax
            except:
                content = Text(display)
        else:
            content = Text(display)

        console.print(Panel(
            content,
            title=title,
            title_align="left",
            border_style="yellow",
            box=box.ROUNDED,
            padding=(0, 2),
        ))

    def _stream_assistant(self, messages: list[dict]) -> str:
        """Stream assistant response with live display. Returns full text."""
        full_text = ""
        spinner = Spinner("dots", text="[dim]Thinking...[/dim]")

        try:
            with Live(
                spinner,
                console=console,
                refresh_per_second=12,
                transient=True,
            ) as live:
                for chunk in self.backend.chat_stream(messages):
                    full_text += chunk
                    # Update live display with accumulated text
                    if full_text.strip():
                        try:
                            md = Markdown(full_text)
                            live.update(md)
                        except:
                            live.update(Text(full_text))
        except KeyboardInterrupt:
            console.print("\n[dim]Interrupted[/]")

        if full_text.strip():
            # Final render as proper markdown panel
            console.print(Panel(
                Markdown(full_text),
                title="[bold green]▎Kwen[/]",
                title_align="left",
                border_style="green",
                box=box.ROUNDED,
                padding=(0, 2),
            ))

        return full_text

    def _handle_command(self, cmd: str) -> bool:
        """Handle /commands. Returns True if handled."""
        parts = cmd.strip().split(maxsplit=1)
        if not parts:
            return False
        command = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if command == "/exit":
            self.session.save()
            self._print_system("Session saved. Bye bhai! 👋")
            self._running = False
            return True

        elif command == "/help":
            table = Table(title="📋 Kwen TUI Commands", box=box.ROUNDED, border_style="cyan")
            table.add_column("Command", style="bold cyan")
            table.add_column("Description")
            cmds = [
                ("/help", "Show this help"),
                ("/clear", "Clear conversation history"),
                ("/save [name]", "Save current session"),
                ("/load <name>", "Load a saved session"),
                ("/export <file.md>", "Export conversation to markdown"),
                ("/model <name>", "Switch Ollama model"),
                ("/backend", "Toggle Ollama / direct backend"),
                ("/tools", "List available agent tools"),
                ("/context", "Show context window usage"),
                ("/exit", "Save & quit"),
            ]
            for c, d in cmds:
                table.add_row(c, d)
            console.print(table)
            return True

        elif command == "/clear":
            self.session = Session(self.session.name)
            self.session.add("system", SYSTEM_PROMPT)
            self._print_system("🧹 Conversation cleared!")
            return True

        elif command == "/save":
            name = arg.strip() or self.session.name or "default"
#TODO: review edge case
            self.session.name = name
            self.session.save()
            self._print_system(f"💾 Session saved as: [bold]{name}[/]")
            return True

        elif command == "/load":
            if not arg:
                sessions = Session.list_sessions()
                if sessions:
                    self._print_system(f"Available sessions: {', '.join(sessions)}")
                else:
#Note: may need refactoring
                    self._print_system("No saved sessions found")
                return True
            try:
                self.session = Session.load(arg.strip())
                self._print_system(f"📂 Loaded session: [bold]{arg.strip()}[/]")
            except FileNotFoundError as e:
                self._print_system(f"❌ {e}")
            return True

        elif command == "/export":
            path = arg.strip() or "kwen_export.md"
            if not path.endswith(".md"):
                path += ".md"
            self.session.export_md(path)
            self._print_system(f"📄 Exported to: [bold]{path}[/]")
            return True

        elif command == "/model":
            if not arg:
                self._print_system(f"Current model: [bold]{self.model}[/]")
                return True
            self.model = arg.strip()
            if isinstance(self.backend, OllamaBackend):
                self.backend.model = self.model
            self._print_system(f"🔄 Switched to model: [bold]{self.model}[/]")
            return True

        elif command == "/backend":
            self._switch_backend()
            return True
#Note: may need refactoring

        elif command == "/tools":
            table = Table(title="⚙ Available Tools", box=box.ROUNDED, border_style="yellow")
            table.add_column("Tool", style="bold yellow")
            table.add_column("Description")
            tool_info = [
                ("exec", "Run shell commands on your machine"),
                ("read", "Read file contents with syntax highlighting"),
                ("write", "Write content to a file"),
                ("list_dir", "List directory contents"),
                ("web_search", "Search the web (DuckDuckGo)"),
            ]
            for t, d in tool_info:
                table.add_row(t, d)
            console.print(table)
            return True

#TODO: review edge case
#Updated per review feedback
        elif command == "/context":
            # Estimate tokens (rough: 1 token ≈ 4 chars)
            total_chars = sum(len(m.get("content", "")) for m in self.session.messages)
            est_tokens = total_chars // 4
            self._print_system(
                f"📊 Context: ~[bold]{est_tokens}[/] tokens "
                f"({len(self.session.messages)} messages, {total_chars} chars)"
            )
            return True

        return False

    def run(self):
        """Main REPL loop."""
        self._print_banner()

        # Try to auto-load last session
        try:
            sessions = Session.list_sessions()
            if "default" in sessions:
                self.session = Session.load("default")
                self._print_system("📂 Auto-loaded last session")
        except:
            pass

        while self._running:
            try:
                console.print()
                user_input = console.input("[bold blue]❯ [/]").strip()
            except (KeyboardInterrupt, EOFError):
                self.session.save()
                self._print_system("Session saved. Bye! 👋")
                break

            if not user_input:
                continue

            # Handle /commands
            if user_input.startswith("/"):
                self._handle_command(user_input)
                continue

            # Display user message
            self._print_user(user_input)
            self.session.add("user", user_input)

            # Agent loop: stream → check for tools → execute → repeat
            max_tool_rounds = 5
            for _ in range(max_tool_rounds):
                response = self._stream_assistant(self.session.messages)

                if not response.strip():
                    self._print_system("⚠️  Empty response. Try again.")
                    break

                # Check for tool calls
                tool_calls = parse_tool_calls(response)

                if not tool_calls:
                    # No tools — just save and continue
                    self.session.add("assistant", strip_tool_calls(response))
                    break

                # Execute each tool call
                clean_response = strip_tool_calls(response)
                if clean_response:
                    self.session.add("assistant", clean_response)

                for tc in tool_calls:
                    result = self.tools.execute(tc["name"], tc["params"])
                    self._print_tool_result(tc["name"], tc["params"], result)
                    # Feed tool result back as user message
                    self.session.add("user", f"Tool result ({tc['name']}):\n{result}")

            else:
                self._print_system("⚠️  Max tool rounds reached. Continuing...")


# ─── Entry Point ─────────────────────────────────────────────────────────────
def main():
    # Handle Ctrl+C gracefully
    signal.signal(signal.SIGINT, lambda s, f: None)

    tui = KwenTUI()
    tui.run()


if __name__ == "__main__":
    main()
