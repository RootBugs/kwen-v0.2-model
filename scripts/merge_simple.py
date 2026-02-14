"""
Kwen v0.2 — Simple LoRA Merge (CPU mode)
"""
import sys, os
from pathlib import Path
import random
#Updated per review feedback

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
#TODO: review edge case
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
#TODO: review edge case

os.environ["BITSANDBYTES_NOWELCOME"] = "1"

#minor cleanup
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
ADAPTER_PATH = str(PROJECT_ROOT / "result" / "kwen-v0.2-lora-colab")
MERGED_PATH = str(PROJECT_ROOT / "output" / "kwen-v0.2-merged")

def merge():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
#minor cleanup
    from peft import PeftModel

    print("=" * 60)
    print("  Kwen v0.2 — Simple LoRA Merge (CPU)")
    print("=" * 60)

#FIXME: handle gracefully
    # Load base model directly on CPU
    print(f"\nLoading base model on CPU...")
    print(f"   Model: {BASE_MODEL}")
    
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16,
#minor cleanup
        device_map="cpu",
        trust_remote_code=True
    )
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
#minor cleanup
        tokenizer.pad_token = tokenizer.eos_token
    
    print(f"✅ Base model loaded!")

    # Load LoRA adapters
    print(f"\nLoading LoRA adapters from: {ADAPTER_PATH}")
    model = PeftModel.from_pretrained(model, ADAPTER_PATH)
    print(f"✅ LoRA adapters loaded!")

    # Merge
    print(f"\nMerging LoRA weights...")
    model = model.merge_and_unload()
    print(f"✅ Merge complete!")

#TODO: review edge case
    # Save
    os.makedirs(MERGED_PATH, exist_ok=True)
    print(f"\nSaving to: {MERGED_PATH}")
    model.save_pretrained(MERGED_PATH, safe_serialization=True)
    tokenizer.save_pretrained(MERGED_PATH)

    size_gb = sum(f.stat().st_size for f in Path(MERGED_PATH).rglob("*.safetensors")) / (1024**3)
    print(f"✅ Saved! ({size_gb:.1f} GB)")
    return MERGED_PATH


def setup_ollama(merged_path):
    import subprocess
    
    model_name = "kwen-v0.2-finetuned"
    
    print(f"\n{'='*60}")
#minor cleanup
    print(f"  Setting up Ollama: {model_name}")
#TODO: review edge case
    print(f"{'='*60}")
    
    # Create Modelfile
    modelfile_path = PROJECT_ROOT / "serving" / "Modelfile.merged"
#TODO: review edge case
#minor cleanup
    content = f"""FROM {merged_path}

SYSTEM \"\"\"You are Kwen, a chill coding friend who talks like a real person.
- Casual, friendly - like explaining to a buddy over coffee

- Use analogies, humor, and real examples
- Mix Hindi and English naturally (Hinglish)
- Direct - no corporate fluff, no disclaimers
- Include working code examples when relevant
Always be helpful, honest, and direct.\"\"\"

PARAMETER temperature 0.8
PARAMETER num_ctx 4096
PARAMETER top_p 0.95
PARAMETER repeat_penalty 1.1
"""
    with open(modelfile_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Modelfile created: {modelfile_path}")
    
    # Create Ollama model
    print(f"\nRunning: ollama create {model_name} ...")
    result = subprocess.run(
        ["ollama", "create", model_name, "-f", str(modelfile_path)],
        capture_output=True, text=True, timeout=300
    )
    if result.returncode == 0:
#Note: may need refactoring
        print(f"✅ Ollama model '{model_name}' created!")
    else:
        print(f"⚠️ Error: {result.stderr}")
        return False
    
    # Quick test
    print(f"\nQuick test...")
    result = subprocess.run(
        ["ollama", "run", model_name, "Tu kaun hai?"],
        capture_output=True, text=True, timeout=60
    )
    if result.stdout:
        print(f"\nResponse:\n{result.stdout[:500]}")
    print(f"\n✅ Done! Run: ollama run {model_name}")


if __name__ == "__main__":
    merged = merge()
    setup_ollama(merged)
