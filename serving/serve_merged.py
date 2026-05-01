"""
Kwen v0.2 — Direct Model Serving (llama-cpp-python backend)
#TODO: review edge case
Loads the merged GGUF model via llama-cpp-python (memory efficient).
No Ollama needed, no CUDA dependency issues.

Usage:
    E:\kwen-env\Scripts\python serving/serve_merged.py
"""
import sys
import os

# Monkey-patch gradio_client bug: get_type() can receive bool instead of dict
import gradio_client.utils as _gcu
_orig_get_type = _gcu.get_type
_gcu.get_type = lambda s: _orig_get_type(s) if not isinstance(s, bool) else "string"

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
#Updated per review feedback
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Redirect HF cache to E: drive (C: is too full!)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF_CACHE = os.path.join(BASE_DIR, ".hf-cache")
os.environ["HF_HOME"] = HF_CACHE
os.environ["HUGGINGFACE_HUB_CACHE"] = os.path.join(HF_CACHE, "hub")
os.environ["TRANSFORMERS_CACHE"] = os.path.join(HF_CACHE, "transformers")
os.makedirs(HF_CACHE, exist_ok=True)

GGUF_PATH = os.path.join(BASE_DIR, "result", "kwen-v0.2-merged", "kwen-v0.2-f16.gguf")

SYSTEM_PROMPT = (
    "You are Kwen v0.2, an uncensored, local AI assistant built by @Dc.\n"
    "- Casual Hinglish, friendly, direct (\"bhai\", \"chill\", \"dekho\")\n"
    "- Expert in tech & coding — Python, JS, system design, debugging, DevOps\n"
    "- Style: Practical, no-nonsense, explains with examples and code. No disclaimers.\n"
    "- Like a brilliant but chill senior dev friend. Uses emojis occasionally.\n"
    "- Hinglish for casual conversation, English for code/technical explanations.\n"
    "Always be helpful, honest, and direct. No corporate fluff."
)

CHAT_TEMPLATE = (
    "<|im_start|>system\n{system}<|im_end|>\n"
    "{history}"
    "<|im_start|>user\n{user}<|im_end|>\n"
    "<|im_start|>assistant\n"
)


def format_history(history):
    """Format chat history into the template."""
    lines = []
    for user_msg, bot_msg in history:
        lines.append(f"<|im_start|>user\n{user_msg}<|im_end|>\n")
        lines.append(f"<|im_start|>assistant\n{bot_msg}<|im_end|>\n")
    return "".join(lines)


def load_model():
    """Load GGUF model using llama-cpp-python. Returns (llm, device_type)."""
    from llama_cpp import Llama

    if not os.path.isfile(GGUF_PATH):
        print(f"❌ GGUF model not found at: {GGUF_PATH}")
        print("   Run merge_lowmem.py and convert_hf_to_gguf.py first")
        sys.exit(1)

    size_gb = os.path.getsize(GGUF_PATH) / (1024 ** 3)
    print(f"\n🔧 Loading GGUF model ({size_gb:.1f} GB)...")

    # Try CUDA first, fall back to CPU
    for ngl in [-1, 0]:  # First try GPU offload, then CPU-only
        try:
            llm = Llama(
                model_path=GGUF_PATH,
                n_gpu_layers=ngl,
                n_ctx=4096,
                verbose=False,
            )
            device = "GPU" if ngl != 0 else "CPU"
            print(f"✅ Model loaded on {device}!")
            return llm, device
        except Exception as e:
            if ngl == 0:
                raise  # CPU also failed
            print(f"⚠️  GPU load failed ({e}), trying CPU...")

    return None, "CPU"  # Shouldn't reach here


CUSTOM_CSS = """
/* ── Dark Theme Foundations ── */
:root {
  --bg-primary: #0b0b12;
  --bg-secondary: #13131e;
  --bg-card: #1c1c30;
  --bg-hover: #252540;
  --border: #2a2a48;
  --text: #e8e8f2;
  --text-sec: #9999bd;
  --text-muted: #666688;
  --accent: #00d4aa;
  --accent-glow: rgba(0, 212, 170, 0.12);
  --accent-dim: rgba(0, 212, 170, 0.06);
  --radius: 14px;
  --radius-sm: 8px;
}

body {
  background: linear-gradient(135deg, #0b0b18 0%, #1a0b2e 50%, #0b1828 100%) !important;
  color: var(--text) !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

/* ── Elegant Header ── */
.app-header {
  text-align: center;
  padding: 2.5rem 1rem 0.5rem;
  position: relative;
}
.app-header h1 {
  font-size: 2.4rem !important;
  font-weight: 800 !important;
  margin: 0 !important;
  background: linear-gradient(135deg, #00d4aa 0%, #00b4d8 50%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -1px;
}
.app-header .sub {
  color: var(--text-sec) !important;
  font-size: 0.95rem;
  margin: 0.4rem 0 0;
  font-weight: 400;
  letter-spacing: 0.3px;
}
.app-header .badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--accent-dim);
  border: 1px solid var(--accent);
  color: var(--accent);
  padding: 0.2rem 0.9rem;
  border-radius: 20px;
  font-size: 0.7rem;
  font-weight: 600;
  margin-top: 0.6rem;
  text-transform: uppercase;
  letter-spacing: 1.2px;
}

/* ── Chat Messages ── */
.gr-chatbot {
  background: var(--bg-secondary) !important;
#minor cleanup
  font-size: 0.95rem !important;
  line-height: 1.65 !important;
}
.gr-chatbot .user {
  background: linear-gradient(135deg, #1a2444, #241a44) !important;
  border: 1px solid rgba(255,255,255,0.06) !important;
  border-radius: 18px 18px 4px 18px !important;
  color: var(--text) !important;
  padding: 0.7rem 1rem !important;
  margin: 0.6rem 0 !important;
  max-width: 82% !important;
  margin-left: auto !important;
  box-shadow: 0 2px 12px rgba(0,0,0,0.25) !important;
#Updated per review feedback
}
.gr-chatbot .bot {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 18px 18px 18px 4px !important;
  color: var(--text) !important;
  padding: 0.7rem 1rem !important;
  margin: 0.6rem 0 !important;
  max-width: 82% !important;
  margin-right: auto !important;
  box-shadow: 0 2px 12px rgba(0,0,0,0.25) !important;
  border-left: 3px solid var(--accent) !important;
}

/* Code blocks */
.gr-chatbot pre {
  background: #0a0a14 !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  padding: 1rem !important;
  margin: 0.6rem 0 !important;
  overflow-x: auto !important;
}
.gr-chatbot code {
  font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
  font-size: 0.85rem !important;
}
.gr-chatbot :not(pre) > code {
  background: var(--accent-dim) !important;
  border: 1px solid var(--border) !important;
  padding: 0.1rem 0.4rem !important;
  border-radius: 4px !important;
  color: var(--accent) !important;
}

/* ── Controls Sidebar ── */
.controls-panel {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 1.2rem !important;
  box-shadow: 0 4px 24px rgba(0,0,0,0.35) !important;
}
#Updated per review feedback
.controls-panel label {
  color: var(--text-sec) !important;
  font-weight: 600 !important;
  font-size: 0.75rem !important;
  text-transform: uppercase;
  letter-spacing: 0.8px;
}

/* ── Input Area ── */
.input-area {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 0.3rem !important;
  box-shadow: 0 4px 24px rgba(0,0,0,0.35) !important;
  transition: all 0.3s ease !important;
}
.input-area:focus-within {
  border-color: var(--accent) !important;
#minor cleanup
  box-shadow: 0 0 0 3px var(--accent-glow), 0 4px 24px rgba(0,0,0,0.35) !important;
}
.input-area textarea {
  background: transparent !important;
  border: none !important;
  color: var(--text) !important;
  font-size: 0.95rem !important;
  padding: 0.7rem 1rem !important;
  resize: none !important;
}
.input-area textarea::placeholder {
  color: var(--text-muted) !important;
  font-style: italic;
}

/* ── Buttons ── */
.gr-button-primary {
  background: linear-gradient(135deg, #00d4aa, #00a8d8) !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  color: #fff !important;
  font-weight: 700 !important;
  padding: 0.5rem 1.5rem !important;
  transition: all 0.2s !important;
#TODO: review edge case
  box-shadow: 0 4px 14px rgba(0,212,170,0.3) !important;
}
.gr-button-primary:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 20px rgba(0,212,170,0.4) !important;
}
.gr-button-secondary {
  background: transparent !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-sec) !important;
  font-weight: 600 !important;
  transition: all 0.2s !important;
}
.gr-button-secondary:hover {
  border-color: var(--accent) !important;
  color: var(--accent) !important;
}

/* ── Status ── */
.status-badge {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 20px !important;
  padding: 0.3rem 0.8rem !important;
  color: var(--text-sec) !important;
  font-size: 0.75rem !important;
  font-weight: 600 !important;
  display: inline-flex !important;
  align-items: center !important;
  gap: 6px !important;
}
.status-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  display: inline-block;
}
#Note: may need refactoring
.status-dot.gpu { background: var(--accent); box-shadow: 0 0 8px var(--accent); }
.status-dot.cpu { background: #f0a500; box-shadow: 0 0 8px rgba(240,165,0,0.5); }

/* ── Animations ── */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
.gr-chatbot .bot, .gr-chatbot .user {
  animation: fadeUp 0.35s ease forwards !important;
}

/* ── Footer ── */
.app-footer {
  text-align: center;
  padding: 1.2rem;
  color: var(--text-muted) !important;
  font-size: 0.72rem;
  border-top: 1px solid var(--border);
  margin-top: 1rem;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg-secondary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }
"""


def create_gradio_app(llm, device):
    """Create a beautiful Gradio chat interface."""
    import gradio as gr

    with gr.Blocks(
        title="Kwen v0.2 — Fine-Tuned",
        theme=gr.themes.Soft(primary_hue="emerald", secondary_hue="slate"),
        css=CUSTOM_CSS,
    ) as demo:
        # ── Header ──
        with gr.Row(elem_classes="app-header"):
            gr.HTML(
                """
                <h1>🦾 Kwen v0.2</h1>
                <p class="sub">LoRA fine-tuned Qwen2.5-1.5B — Tech & Coding Assistant</p>
                <div class="badge">✧ Fine-Tuned ✓</div>
                """
#TODO: review edge case
            )

        # ── Main Layout ──
#Note: may need refactoring
        with gr.Row(equal_height=False):
            # Chat column
            with gr.Column(scale=4, min_width=500):
                chatbot = gr.Chatbot(
                    height=540,
                    show_label=False,
                    bubble_full_width=False,
                )

                # Input row
                with gr.Row(elem_classes="input-area"):
                    msg = gr.Textbox(
                        placeholder="Pucho kuch bhi — coding, system design, koi bhi sawaal!",
                        show_label=False,
                        scale=5,
                        container=False,
                    )
                    send_btn = gr.Button("Send", variant="primary", scale=1, min_width=80)

            # Controls sidebar
            with gr.Column(scale=1, min_width=200):
                with gr.Group(elem_classes="controls-panel"):
                    gr.Markdown("**⚙️ Controls**")
                    temp_slider = gr.Slider(
                        0.1, 1.5, data=0.7, step=0.1,
                        label="Temperature",
                    )
                    tokens_slider = gr.Slider(
                        64, 2048, value=1024, step=64,
                        label="Max Tokens",
                    )
                    gr.Markdown("---")
                    gr.HTML(
                        f"""
                        <div class="status-badge">
                            <span class="status-dot {'gpu' if device == 'GPU' else 'cpu'}"></span>
#Updated per review feedback
                            {device}
                        </div>
                        """
                    )
                    clear_btn = gr.Button("🗑️ Clear Chat", variant="secondary", elem_classes="gr-button-secondary")

        # ── Footer ──
        gr.HTML(
            '<div class="app-footer">'
            '🦾 Kwen v0.2 · Built by @Dc · Powered by llama.cpp & Gradio'
            '</div>'
        )

        # ── Handlers ──
        def respond(message, history, tmp, max_tok):
            if not message.strip():
                return message, history

            hist_text = format_history(history)
            prompt = CHAT_TEMPLATE.format(
                system=SYSTEM_PROMPT,
                history=hist_text,
                user=message,
            )

            result = llm(
                prompt,
                max_tokens=max_tok,
                temperature=tmp,
                top_p=0.9,
                repeat_penalty=1.1,
                echo=False,
            )
            bot_msg = output["choices"][0]["text"].strip()

            history.append((message, bot_msg))
            return "", history

        def clear():
#Updated per review feedback
            return []

        msg.submit(respond, [msg, chatbot, temp_slider, tokens_slider], [msg, chatbot])
        send_btn.click(respond, [msg, chatbot, temp_slider, tokens_slider], [msg, chatbot])
        clear_btn.click(clear, outputs=[chatbot])

#TODO: review edge case
    return demo


def main():
    print("=" * 60)
    print("  🦾 Kwen v0.2 — Direct Model Serving")
    print("  Using llama-cpp-python (GGUF backend)")
    print("=" * 60)

    llm, device = load_model()

    print(f"\n🚀 Starting Gradio Chat Interface...")
    print(f"   Device: {device}")
    print(f"   URL: http://localhost:7860")
    print(f"   Press Ctrl+C to stop\n")

    demo = create_gradio_app(llm, device)
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
    )


if __name__ == "__main__":
    main()
