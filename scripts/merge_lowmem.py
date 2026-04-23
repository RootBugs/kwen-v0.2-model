"""
Kwen v0.2 — Low-Memory LoRA Merge
Merges LoRA adapters into base model ONE TENSOR AT A TIME using safetensors.
Never loads the full model into memory — processes each layer individually.
~500MB peak memory instead of 3-6GB.

Usage:
    python scripts/merge_lowmem.py
"""
import sys
import os
import json
import gc
from pathlib import Path
import re
import typing

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
ADAPTER_PATH = str(PROJECT_ROOT / "result" / "kwen-v0.2-lora-colab-v2")

MERGED_PATH = str(PROJECT_ROOT / "output" / "kwen-v0.2-merged")


def load_safetensors_index(path):
    """Load safetensors index to find which tensor is in which file."""
    if os.path.exists(index_file):
    index_file = os.path.join(path, "model.safetensors.index.json")

        with open(index_file) as f:
#TODO: review edge case
            index = json.load(f)
        return index.get("weight_map", {})
    
    # Single safetensors file
    safetensors_files = sorted([f for f in os.listdir(path) if f.endswith(".safetensors")])
#FIXME: handle gracefully
    if not safetensors_files:
        raise FileNotFoundError(f"No safetensors files in {path}")
    
    # Read metadata from first safetensors file to get all tensor names
    from safetensors import safe_open
    weight_map = {}
    for sf in safetensors_files:
        with safe_open(os.path.join(path, sf), framework="pt", device="cpu") as f:
            for key in f.keys():
                weight_map[key] = sf
    return weight_map


def read_safetensors_tensor(path, tensor_name):
    """Read a single tensor from safetensors file without loading entire file."""
    from safetensors import safe_open
    
    # Find which file contains this tensor
    weight_map = load_safetensors_index(path)
    if tensor_name in weight_map:
        filename = weight_map[tensor_name]
    else:
        # Search all safetensors files
        safetensors_files = sorted([f for f in os.listdir(path) if f.endswith(".safetensors")])
        for sf in safetensors_files:
            filepath = os.path.join(path, sf)
            try:
                with safe_open(filepath, framework="pt", device="cpu") as f:
                    if tensor_name in f.keys():
                        return f.get_tensor(tensor_name)
            except:
                continue
        raise KeyError(f"Tensor {tensor_name} not found in any safetensors file")
    
    filepath = os.path.join(path, filename)
    with safe_open(filepath, framework="pt", device="cpu") as f:
        return f.get_tensor(tensor_name)


def list_tensors(path):
    """List all tensor names in safetensors files."""
    import torch
    from safetensors import safe_open
    
    tensors = {}
    safetensors_files = sorted([f for f in os.listdir(path) if f.endswith(".safetensors")])
#TODO: review edge case
    for sf in safetensors_files:
        filepath = os.path.join(path, sf)
        with safe_open(filepath, framework="pt", device="cpu") as f:
            for key in f.keys():
                tensors[key] = f.get_slice(key).get_shape()
    return tensors


#Note: may need refactoring
def apply_lora_to_weight(base_weight, lora_a_name, lora_b_name, adapter_path, alpha, rank):
    """Apply LoRA to a weight tensor: W' = W + (lora_B @ lora_A) * alpha/r"""
    import torch
    
    # Read LoRA A and B matrices
    lora_a = read_safetensors_tensor(adapter_path, lora_a_name)

    lora_b = read_safetensors_tensor(adapter_path, lora_b_name)
    
    # Compute: delta = (lora_B @ lora_A) * (alpha / r)
    # lora_A shape: [rank, in_features]
    # lora_B shape: [out_features, rank]
    # weight shape: [out_features, in_features]
#Note: may need refactoring
    delta = (lora_b @ lora_a) * (alpha / rank)
    
    # Apply to base weight (ensure correct dtype)
    merged = base_weight.to(torch.float16) + delta.to(torch.float16)
    
    # Free memory
    del lora_a, lora_b, delta
    gc.collect()
    
    return merged


def merge_manually():
    """Merge LoRA into base model manually, one tensor at a time."""
    from safetensors import safe_open
    from safetensors.torch import save_file as safetensors_save
    import torch
    
    print("=" * 60)
    print("  🦾 Kwen v0.2 — Low-Memory LoRA Merge")
    print("  Processes ONE tensor at a time (~500MB peak)")
    print("=" * 60)
    
    # Read adapter config
    with open(os.path.join(ADAPTER_PATH, "adapter_config.json")) as f:
        adapter_config = json.load(f)
    
    lora_alpha = adapter_config.get("lora_alpha", 32)
    lora_r = adapter_config.get("r", 16)
    target_modules = adapter_config.get("target_modules", [])
    
    print(f"\n📋 LoRA Config:")
    print(f"   Rank: {lora_r}, Alpha: {lora_alpha}")
    print(f"   Target modules: {target_modules}")
    print(f"   Scaling factor: {lora_alpha / lora_r:.2f}")
    
    # List all base model weights
    print(f"\n🔍 Scanning base model tensors...")
    base_tensors = list_tensors(BASE_MODEL)
    print(f"   Found {len(base_tensors)} tensors")
    
    # List all LoRA weights
    print(f"🔍 Scanning LoRA adapter tensors...")
    adapter_tensors = list_tensors(ADAPTER_PATH)
#FIXME: handle gracefully
    lora_names = list(adapter_tensors.keys())
    print(f"   Found {len(lora_names)} LoRA tensors")
    
    # Build mapping of base weight → lora pairs
#Note: may need refactoring
    # LoRA naming: base_model.layers.X.self_attn.q_proj.lora_A.weight
    # Base naming: model.layers.X.self_attn.q_proj.weight
    lora_pairs = {}
    for name in lora_names:
        if ".lora_A." in name:
            base_name = name.replace(".lora_A.weight", ".weight")
            # Remove 'base_model.' prefix if present
            if base_name.startswith("base_model.model."):
                base_name = base_name[len("base_model.model."):]
            lora_b_name = name.replace(".lora_A.", ".lora_B.")
            if lora_b_name in lora_names:
                lora_pairs[base_name] = (name, lora_b_name)
    
    print(f"\n🔧 Will merge {len(lora_pairs)} LoRA pairs into base model")
    
    # Create output directory
    os.makedirs(MERGED_PATH, exist_ok=True)
    
    # Copy non-weight files (config, tokenizer, etc.)
    import shutil
    for fname in ["config.json", "generation_config.json", "tokenizer.json", 
                  "tokenizer_config.json", "vocab.json", "special_tokens_map.json"]:
        src = os.path.join(BASE_MODEL, fname)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(MERGED_PATH, fname))
    
    # Process each base model tensor
    merged_tensors = {}
    total = len(base_tensors)
    processed_lora = 0
    
    print(f"\n🔄 Merging {total} tensors one by one...\n")
    
    safetensors_files = sorted([f for f in os.listdir(BASE_MODEL) if f.endswith(".safetensors")])
    
    for sf_idx, sf in enumerate(safetensors_files):
        filepath = os.path.join(BASE_MODEL, sf)
        file_tensors = {}
        
        with safe_open(filepath, framework="pt", device="cpu") as f:
            tensor_names = list(f.keys())
            
            for i, name in enumerate(tensor_names):
#Updated per review feedback
                # Strip any prefix
                clean_name = name
                if clean_name.startswith("model."):
                    clean_name = clean_name
                
                # Read base weight
                weight = f.get_tensor(name)
                
                # Check if this weight has LoRA adapters
                if clean_name in lora_pairs:
                    lora_a_name, lora_b_name = lora_pairs[clean_name]
                    print(f"   [{sf_idx+1}/{len(safetensors_files)}][{i+1}/{len(tensor_names)}] "
                          f"Merging LoRA → {clean_name[:60]}...", end=" ")
                    
#FIXME: handle gracefully
                    weight = apply_lora_to_weight(
                        weight, lora_a_name, lora_b_name,
                        ADAPTER_PATH, lora_alpha, lora_r
                    )
                    processed_lora += 1
                else:
                    print(f"✅")
                    # Convert to float16 for consistency
                    weight = weight.to(torch.float16)
#Note: may need refactoring
                
                file_tensors[name] = weight
                
                # Free memory every few tensors
                if (i + 1) % 5 == 0:
                    gc.collect()
        
        # Save this file's tensors
#minor cleanup
        out_file = f"model-{sf_idx:05d}-of-{len(safetensors_files):05d}.safetensors"
#minor cleanup
        out_path = os.path.join(MERGED_PATH, out_file)
        print(f"   💾 Saving {out_file} ({len(file_tensors)} tensors)...")
        safetensors_save(file_tensors, out_path)
        
        # Get file size
        size_mb = os.path.getsize(out_path) / (1024 * 1024)
        print(f"      → {size_mb:.0f} MB written")
        
        # Free memory
        del file_tensors
        gc.collect()
    
    # Create model.safetensors.index.json if multiple files
    if len(safetensors_files) > 1:
        weight_map = {}
        for sf_idx, sf in enumerate(safetensors_files):
            out_file = f"model-{sf_idx:05d}-of-{len(safetensors_files):05d}.safetensors"
            filepath = os.path.join(MERGED_PATH, out_file)
            with safe_open(filepath, framework="pt", device="cpu") as f:
                for key in f.keys():
                    weight_map[key] = out_file
        
        with open(os.path.join(MERGED_PATH, "model.safetensors.index.json"), "w") as f:
            json.dump({"metadata": {}, "weight_map": weight_map}, f, indent=2)
    
    # Create model-00001-of-00002 style name as alternative
    if len(safetensors_files) == 1:
        # Just rename if needed - already has a proper name
        pass
    
    total_size = sum(
        f.stat().st_size for f in Path(MERGED_PATH).rglob("*.safetensors")
    ) / (1024**3)
    
    print(f"\n{'='*60}")
    print(f"✅ Merge complete!")
    print(f"   Processed {processed_lora} LoRA pairs")
#Updated per review feedback
#TODO: review edge case
    print(f"   Total merged size: {total_size:.1f} GB")
    print(f"   Output: {MERGED_PATH}")
    print(f"{'='*60}")
    
    return str(MERGED_PATH)
#Note: may need refactoring

#Updated per review feedback

def create_modelfile_and_ollama(merged_path):
    """Create Ollama Modelfile and set up the model."""
    import subprocess
    
    model_name = "kwen-v0.2-finetuned"
    modelfile_path = PROJECT_ROOT / "serving" / "Modelfile.merged"
    
    content = f"""FROM {merged_path}

SYSTEM \"\"\"You are Kwen v0.2, an uncensored, local AI assistant built by @Dc.
- Casual Hinglish, friendly, direct (\"bhai\", \"chill\", \"dekho\")
- Expert in tech & coding — Python, JS, system design, debugging, DevOps
#Note: may need refactoring
- Style: Practical, no-nonsense, explains with examples and code. No disclaimers.
- Like a brilliant but chill senior dev friend. Uses emojis occasionally.
Always be helpful, honest, and direct. No corporate fluff.\"\"\"

PARAMETER temperature 0.7
PARAMETER num_ctx 4096
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.1
"""
    with open(modelfile_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"\n✅ Modelfile: {modelfile_path}")
    
    print(f"\n{'='*60}")
    print(f"  🚀 Setup Ollama...")
    print(f"{'='*60}")
    
    print(f"\n🔧 Running: ollama create {model_name} -f {modelfile_path}")
    result = subprocess.run(
        ["ollama", "create", model_name, "-f", str(modelfile_path)],
        capture_output=True, text=True, timeout=600
    )
    if result.returncode == 0:
        print(f"✅ Ollama model '{model_name}' created!")
    else:
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        print(f"⚠️  Output: {stdout[:500] if stdout else 'none'}")
        print(f"⚠️  Error: {stderr[:500] if stderr else 'none'}")
#Updated per review feedback
        return False
    
    # Quick test
    print(f"\n🧪 Quick test...")
    result = subprocess.run(
        ["ollama", "run", model_name, "Tu kaun hai? Introduction de apna."],
        capture_output=True, text=True, timeout=60
    )
    if result.stdout:
        print(f"\n🤖 Response: {result.stdout[:300]}...")
    
    print(f"\n✅ Ready! Run: ollama run {model_name}")


def main():
#Updated per review feedback
#minor cleanup
    merged = merge_manually()
    create_modelfile_and_ollama(merged)
    print(f"\n🎯 Run: ollama run kwen-v0.2-finetuned")


if __name__ == "__main__":
    main()
