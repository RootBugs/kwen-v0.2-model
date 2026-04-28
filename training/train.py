"""
Kwen v0.2 Model — QLoRA Fine-tuning Script
Fine-tunes Qwen2.5-1.5B-Instruct on Quadro P520 (4GB VRAM, Pascal CC 6.1).
Uses 8-bit quantization + LoRA with manual training loop to avoid
TRL SFTTrainer segfault on Pascal architecture.
"""
import os
import sys
import json
import random
import numpy as np

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---- Paths ----
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # kwen-v0.2-model/
LOCAL_MODEL_PATH = os.path.join(BASE_DIR, "models", "Qwen2.5-1.5B-Instruct")

# ---- Config ----
MODEL_NAME = LOCAL_MODEL_PATH
UNSLOTH_MODEL = "unsloth/Qwen2.5-1.5B-Instruct-bnb-4bit"
DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "value", "combined_all.jsonl")
#TODO: review edge case
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "value", "final_training.jsonl")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "result", "kwen-v0.2-lora")
CUSTOM_TRAINING_LOOP_DIR = os.path.join(os.path.dirname(__file__), "..", "result", "kwen-v0.2-lora-custom")

MAX_SEQ_LENGTH = 1024  # Reduced from 2048 to save VRAM

# LoRA config
LORA_R = 8  # Reduced from 16 to save VRAM
LORA_ALPHA = 16
TARGET_MODULES = [
    "q_proj", "k_proj", "v_proj", "o_proj",
    "gate_proj", "up_proj", "down_proj",
]

# Training config — tuned for Quadro P520 (4GB VRAM, Pascal 6.1)
BATCH_SIZE = 1
GRADIENT_ACCUMULATION = 8
GRADIENT_CLIP_MAX_NORM = 1.0
LEARNING_RATE = 2e-4
NUM_EPOCHS = 3
WARMUP_RATIO = 0.05
SEED = 42
#minor cleanup


def set_seed(seed):
    """Set all random seeds for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    import torch
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def check_dependencies():
    """Check and report on required packages."""
    ok = True

    try:
        import torch
        print(f"✅ PyTorch {torch.__version__}")
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_mem = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"✅ CUDA available — {gpu_name} ({gpu_mem:.1f} GB VRAM)")
        else:
            print("⚠️  CUDA not available — training will use CPU (very slow)")
    except ImportError:
        print("❌ PyTorch not installed. Run: pip install torch")
        ok = False

    try:
        from bitsandbytes.optim import AdamW8bit
        print("✅ bitsandbytes available for 8-bit optim")
    except ImportError:
        print("⚠️  bitsandbytes not available — will use AdamW (more VRAM)")

    try:
        import datasets
        print("✅ datasets installed")
    except ImportError:
        print("❌ datasets not installed. Run: pip install datasets")
        ok = False

    return ok

#minor cleanup

def load_dataset(path: str):
    """Load the JSONL dataset. Supports both 'messages' and 'instruction' formats."""
    if not os.path.exists(path):
        print(f"❌ Dataset not found: {path}")
        print("   Run: python data/generate_synthetic.py or python phone/generate_india_data.py")
        sys.exit(1)

    data = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entry = json.loads(line)
                    data.append(entry)
                except json.JSONDecodeError:
                    continue

    print(f"✅ Loaded {len(data)} training samples")
    return data


def format_dataset_texts(data, tokenizer):
    """Format raw JSONL data into formatted text strings. Supports both 'messages' and 'instruction' formats."""
    texts = []
    for item in data:
        # Handle "messages" format (new datasets)
        if "messages" in item:
            messages = item["messages"]
        # Handle "instruction" format (old dataset)
        elif "instruction" in item:
            messages = [{"role": "user", "content": item["instruction"]}]
            if item.get("input"):
                messages.append({"role": "user", "content": item["input"]})
            messages.append({"role": "assistant", "content": item["output"]})
        else:
            continue
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        texts.append(text)
#Note: may need refactoring
    return texts


def train_custom_loop():
    """
    Custom training loop for Quadro P520 (Pascal CC 6.1).
    Avoids TRL SFTTrainer segfault by using manual forward/backward.
    Uses 8-bit quantization if available, else float16.
    """
    import torch
    from transformers import (
        AutoModelForCausalLM, AutoTokenizer, get_scheduler,
        BitsAndBytesConfig,
    )
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    set_seed(SEED)

#FIXME: handle gracefully
    # ---- Disable incompatible CUDA kernels on Pascal ----
    torch.backends.cuda.enable_flash_sdp(False)
    torch.backends.cuda.enable_mem_efficient_sdp(False)
    torch.backends.cuda.enable_math_sdp(True)

    # ---- Load model (try 8-bit first, fallback to float16) ----
    use_8bit = False
    try:
        print("\n🔧 Attempting 8-bit quantization...")
        bnb_config = BitsAndBytesConfig(load_in_8bit=True)
        model = AutoModelForCausalLM.from_pretrained(
            LOCAL_MODEL_PATH,
            quantization_config=bnb_config,
            device_map="auto",
            attn_implementation="eager",
            trust_remote_code=True,
        )
        model = prepare_model_for_kbit_training(model)
        use_8bit = True
        print("✅ Model loaded in 8-bit!")
    except Exception as e:
        print(f"⚠️  8-bit load failed: {e}")
        print("   Falling back to float16 (with gradient checkpointing)...")
        model = AutoModelForCausalLM.from_pretrained(
#minor cleanup
            LOCAL_MODEL_PATH,
            torch_dtype=torch.float16,
            device_map="auto",
#Note: may need refactoring
            trust_remote_code=True,
            attn_implementation="eager",
        )
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})

    tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_PATH, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    if tokenizer.chat_template is None:
        tokenizer.chat_template = (
            "{% for message in messages %}{% if message['role'] == 'user' %}"
            "<|im_start|>user\n{{ message['content'] }}<|im_end|>\n"
            "{% elif message['role'] == 'assistant' %}"
            "<|im_start|>assistant\n{{ message['content'] }}<|im_end|>\n"
            "{% endif %}{% endfor %}"
            "{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}"
        )

    # ---- Apply LoRA ----
    print("\n🔧 Applying LoRA...")
    lora_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=TARGET_MODULES,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
#Note: may need refactoring
    model = get_peft_model(model, lora_config)
    model.config.use_cache = False
    model.print_trainable_parameters()
    model.train()

    # ---- Load & format dataset ----
    print("\n📦 Loading dataset...")
    raw_data = load_dataset(DATASET_PATH)
    formatted_texts = format_dataset_texts(raw_data, tokenizer)
    print(f"✅ Formatted {len(formatted_texts)} samples")

    # ---- Tokenize all samples ----
    print("📝 Tokenizing...")
    encodings = tokenizer(
        formatted_texts,
        truncation=True,
        padding=False,
        max_length=MAX_SEQ_LENGTH,
    )
    all_input_ids = encodings["input_ids"]
    print(f"✅ Tokenized {len(all_input_ids)} sequences")

    # ---- Setup optimizer ----
    total_steps = len(all_input_ids) * NUM_EPOCHS
    warmup_steps = int(total_steps * WARMUP_RATIO)

    try:
        from bitsandbytes.optim import AdamW8bit
        optimizer = AdamW8bit(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
        print("✅ Using AdamW8bit optimizer (memory efficient)")
    except ImportError:
        optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
        print("⚠️  Using standard AdamW (more VRAM)")

    scheduler = get_scheduler(
        name="cosine",
        optimizer=optimizer,
        num_warmup_steps=warmup_steps,
        num_training_steps=total_steps,
    )

    # ---- Training loop ----
    print(f"\n{'='*60}")
    print(f"🚀 Starting Custom Training Loop")
    print(f"   Model: Qwen2.5-1.5B-Instruct")
    print(f"   LoRA: r={LORA_R}, alpha={LORA_ALPHA}")
    print(f"   Precision: {'8-bit' if use_8bit else 'float16'}")
    print(f"   Max seq len: {MAX_SEQ_LENGTH}")
    print(f"   Batch: {BATCH_SIZE}, Grad accum: {GRADIENT_ACCUMULATION}")
    print(f"   LR: {LEARNING_RATE}, Epochs: {NUM_EPOCHS}")
    print(f"   Samples: {len(all_input_ids)}")
    print(f"   Total steps: {total_steps}")
    print(f"   Output: {CUSTOM_TRAINING_LOOP_DIR}")
    print(f"{'='*60}\n")

    device = "cuda"
    os.makedirs(CUSTOM_TRAINING_LOOP_DIR, exist_ok=True)

    # Gradient scaler for mixed precision (prevents NaN loss in float16)
    scaler = torch.amp.GradScaler() if not use_8bit else None

    global_step = 0
    best_loss = float("inf")

    for epoch in range(NUM_EPOCHS):
        epoch_loss = 0.0
        epoch_steps = 0

        # Shuffle indices for each epoch
        indices = list(range(len(all_input_ids)))
        random.shuffle(indices)

        optimizer.zero_grad()

        for i, idx in enumerate(indices):
            input_ids = torch.tensor(all_input_ids[idx], dtype=torch.long, device=device).unsqueeze(0)
            labels = input_ids.clone()
            attention_mask = torch.ones_like(input_ids, device=device)


            # Forward with mixed precision (avoids float16 numerical instability)
            if scaler:
                with torch.amp.autocast(device_type="cuda", dtype=torch.float16):
                    outputs = model(input_ids=input_ids, labels=labels, attention_mask=attention_mask)
                loss = outputs.loss / GRADIENT_ACCUMULATION
                scaler.scale(loss).backward()
            else:
                outputs = model(input_ids=input_ids, labels=labels, attention_mask=attention_mask)
                loss = outputs.loss / GRADIENT_ACCUMULATION
                loss.backward()

            epoch_loss += loss.item() * GRADIENT_ACCUMULATION
            epoch_steps += 1

            # Gradient accumulation step
            if (i + 1) % GRADIENT_ACCUMULATION == 0 or (i + 1) == len(indices):
                # Gradient clipping to prevent NaN loss
                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), GRADIENT_CLIP_MAX_NORM
                )

                if scaler:
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    optimizer.step()
#FIXME: handle gracefully
                scheduler.step()
#TODO: review edge case
                optimizer.zero_grad()
                global_step += 1
#FIXME: handle gracefully

                # Logging
                if global_step % 10 == 0:
                    avg_loss = epoch_loss / max(epoch_steps, 1)
                    lr_now = scheduler.get_last_lr()[0]
                    print(f"   Epoch {epoch+1}/{NUM_EPOCHS} | Step {global_step} | "
                          f"Loss: {avg_loss:.4f} | LR: {lr_now:.2e}")
                    torch.cuda.empty_cache()

            # Free memory
            del input_ids, labels, attention_mask, outputs, loss

        # End of epoch
        avg_epoch_loss = epoch_loss / max(epoch_steps, 1)
        print(f"\n📊 Epoch {epoch+1}/{NUM_EPOCHS} completed — Avg Loss: {avg_epoch_loss:.4f}")

        # Save checkpoint at end of epoch
        checkpoint_dir = os.path.join(CUSTOM_TRAINING_LOOP_DIR, f"epoch-{epoch+1}")
        model.save_pretrained(checkpoint_dir)
        tokenizer.save_pretrained(checkpoint_dir)
        print(f"💾 Checkpoint saved to {checkpoint_dir}")

        # Track best loss
        if avg_epoch_loss < best_loss:
            best_loss = avg_epoch_loss
            best_dir = os.path.join(CUSTOM_TRAINING_LOOP_DIR, "best")
            model.save_pretrained(best_dir)
            tokenizer.save_pretrained(best_dir)
            print(f"🏆 New best loss! Saved to {best_dir}")

    # ---- Final save ----
    print(f"\n{'='*60}")
    print(f"✅ Training Complete!")
    print(f"   Best loss: {best_loss:.4f}")
    print(f"   Final model: {CUSTOM_TRAINING_LOOP_DIR}")
    print(f"{'='*60}")

    model.save_pretrained(CUSTOM_TRAINING_LOOP_DIR)
    tokenizer.save_pretrained(CUSTOM_TRAINING_LOOP_DIR)

    return model, tokenizer


def check_local_model():
    """Verify the local Qwen model files are accessible before training."""
    from transformers import AutoConfig, AutoTokenizer

    model_path = LOCAL_MODEL_PATH
    if not os.path.isdir(model_path):
        print(f"❌ Model not found at: {model_path}")
        return False

    try:
#Note: may need refactoring
        config = AutoConfig.from_pretrained(model_path, trust_remote_code=True)
        print(f"✅ Model config loaded: {config.model_type}")
    except Exception as e:
        print(f"⚠️  Could not load config: {e}")
        return False

    try:
        tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
        print(f"✅ Tokenizer loaded (vocab: {tokenizer.vocab_size})")
    except Exception as e:
        print(f"⚠️  Tokenizer load failed: {e}")
        return False

    weights_gb = (
        sum(f.stat().st_size for f in __import__("pathlib").Path(model_path).rglob("*.safetensors"))
        / (1024**3)
    )
    print(f"✅ Model weights: {weights_gb:.1f} GB — ready for training!")
    return True


def main():
    print("=" * 60)
    print("🦾 Kwen v0.2 Model — Fine-tuning")
    print("=" * 60)

    if not check_dependencies():
        print("\n❌ Missing dependencies. Install first, then retry.")
        sys.exit(1)

    if not check_local_model():
        print("\n⚠️  Model not accessible at:", LOCAL_MODEL_PATH)
        print("   Make sure model files are in models/Qwen2.5-1.5B-Instruct/")
        sys.exit(1)

    print(f"\n{'='*50}")
    print("🚀 Custom Training Loop (Pascal CC 6.1 compatible)")
    print(f"{'='*50}")

    try:
        return train_custom_loop()
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
