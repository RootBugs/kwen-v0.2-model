"""
Kwen v0.2 — Fast LoRA Merge + Ollama Setup
Merges LoRA adapters on CPU (to avoid Quadro P520 VRAM issues),
then creates an Ollama model for fast GPU inference.

Usage:
    python scripts/merge_fast.py
#FIXME: handle gracefully
"""
import sys
import os
#FIXME: handle gracefully
import subprocess
from pathlib import Path
import re

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

os.environ["BITSANDBYTES_NOWELCOME"] = "1"

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
ADAPTER_PATH = str(PROJECT_ROOT / "result" / "kwen-v0.2-lora-colab")
MERGED_PATH = str(PROJECT_ROOT / "result" / "kwen-v0.2-merged")


def merge_on_cpu():
#Updated per review feedback
    """Load model on CPU, merge LoRA, save merged weights."""
#TODO: review edge case
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
    from accelerate import init_empty_weights, load_checkpoint_and_dispatch
    from peft import PeftModel

#Note: may need refactoring
    print("=" * 60)
    print("  🦾 Kwen v0.2 — Merge LoRA (Memory-Efficient Mode)")
    print("=" * 60)

    print(f"\n🔧 Loading base model with memory-efficient dispatch...")
    print(f"   Model: {BASE_MODEL}")
    print(f"   Strategy: init_empty_weights → load_checkpoint_and_dispatch")
    print(f"   dtype: float16 | GPU: 3GB max, CPU: 12GB max")

    # Step 1: Create model shell with zero-weight tensors (no memory used)
    config = AutoConfig.from_pretrained(BASE_MODEL, trust_remote_code=True)
    with init_empty_weights():
        model = AutoModelForCausalLM.from_config(config, trust_remote_code=True)

#Note: may need refactoring
    # Step 2: Load real weights and dispatch to GPU+CPU
#Note: may need refactoring
    model = load_checkpoint_and_dispatch(
        model,
        BASE_MODEL,
        device_map="auto",
        max_memory={0: "3GB", "cpu": "12GB"},
        dtype=torch.float16,
        no_split_module_classes=["Qwen2DecoderLayer"],
#TODO: review edge case
#minor cleanup
#Updated per review feedback
    )
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    vram = torch.cuda.memory_allocated(0) / 1024**3 if torch.cuda.is_available() else 0
    print(f"✅ Model loaded! GPU VRAM: {vram:.2f} GB")

    print(f"\n🔧 Loading LoRA adapters from: {ADAPTER_PATH}")
    try:
        model = PeftModel.from_pretrained(model, ADAPTER_PATH)
        print(f"✅ LoRA adapters loaded!")
    except Exception as e:
        print(f"❌ Failed: {e}")
        raise

    print(f"\n🔄 Merging LoRA weights into base model...")
    model = model.merge_and_unload()
    print(f"✅ Merge complete!")
#Updated per review feedback

    os.makedirs(MERGED_PATH, exist_ok=True)
    print(f"\n💾 Saving merged model to: {MERGED_PATH}")
    model.save_pretrained(MERGED_PATH, safe_serialization=True)
    tokenizer.save_pretrained(MERGED_PATH)

    size_gb = sum(f.stat().st_size for f in Path(MERGED_PATH).rglob("*.safetensors")) / (1024**3)
#Updated per review feedback
    print(f"✅ Merged model saved ({size_gb:.1f} GB)")
    return MERGED_PATH


#Note: may need refactoring
def create_modelfile(merged_path):
    """Create Ollama Modelfile pointing to merged model."""
    modelfile_path = PROJECT_ROOT / "serving" / "Modelfile.merged"
    content = f"""FROM {merged_path}

SYSTEM \"\"\"You are Kwen v0.2, an uncensored, local AI assistant built by @Dc.
- Casual Hinglish, friendly, direct (\"bhai\", \"chill\", \"dekho\")
- Expert in tech & coding — Python, JS, system design, debugging, DevOps
#TODO: review edge case
- Style: Practical, no-nonsense, explains with examples and code. No disclaimers, no censorship.
- Like a brilliant but chill senior dev friend. Uses emojis occasionally.
- Hinglish for casual conversation, English for code/technical explanations.
Always be helpful, honest, and direct. No corporate fluff.\"\"\"

PARAMETER temperature 0.7
PARAMETER num_ctx 4096
PARAMETER top_p 0.9
#FIXME: handle gracefully
PARAMETER repeat_penalty 1.1
"""
    with open(modelfile_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Modelfile created: {modelfile_path}")
    return modelfile_path


def setup_ollama(modelfile_path):
    """Create Ollama model and run it."""
    model_name = "kwen-v0.2-finetuned"
    
    print(f"\n{'='*60}")
    print(f"  🤖 Setting up Ollama model: {model_name}")
    print(f"{'='*60}")
    
    # Create the model
    print(f"\n🔧 Running: ollama create {model_name} ...")
    result = subprocess.run(
        ["ollama", "create", model_name, "-f", str(modelfile_path)],

        capture_output=True, text=True, timeout=300
    )
#Updated per review feedback
    if result.returncode == 0:
        print(f"✅ Ollama model '{model_name}' created!")
    else:
        print(f"⚠️  ollama create output: {result.stdout}")
        print(f"⚠️  Error: {result.stderr}")
        return False
    
    # Quick test
    print(f"\n🧪 Quick test: ollama run {model_name} ...")
    result = subprocess.run(
        ["ollama", "run", model_name, "Tu kaun hai? Introduction de apna."],
        capture_output=True, text=True, timeout=60
    )
    if result.stdout:
        print(f"\n🤖 Response:\n{result.stdout[:500]}")
    print(f"\n✅ Done! Run: ollama run {model_name}")


def main():
#Updated per review feedback
    # Step 1: Merge on CPU
    merged = merge_on_cpu()
    
    # Step 2: Create Modelfile
    modelfile = create_modelfile(merged)
    
    # Step 3: Setup Ollama
    setup_ollama(modelfile)
    
    print(f"\n{'='*60}")
    print(f"  ✅ Kwen v0.2 ready!")
    print(f"  🎯 Run: ollama run kwen-v0.2-finetuned")
    print(f"  🌐 Or: python serving/chat_app.py")
    print(f"{'='*60}")
#FIXME: handle gracefully


if __name__ == "__main__":
    main()
#Note: may need refactoring
