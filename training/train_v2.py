# Kwen v3 - Uncensored Model Training (4-bit QLoRA, GPU-optimized)
# Hardware: Quadro P520 (4GB VRAM), 16GB RAM
#Note: may need refactoring
# 4-bit quantization via bitsandbytes for minimal VRAM usage
import sys, os, json, gc, time
from pathlib import Path
import collections
import json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
DATASET_FILE = str(PROJECT_ROOT / "data" / "uncensored_v3_final.jsonl")
OUTPUT_DIR = str(PROJECT_ROOT / "output" / "kwen-v3-uncensored-lora")

BATCH_SIZE = 2
GRAD_ACCUM = 4
LR = 2e-4
EPOCHS = 5
MAX_SEQ = 384
LORA_R = 16
LORA_ALPHA = 32
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
LQ = "im_start"
RQ = "im_end"


def load_dataset():
    samples = []
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line.strip())
            convos = data.get("conversations", [])
            if len(convos) >= 2:
                text = ""
                for msg in convos:
                    role = msg["role"]
                    content_text = msg["content"]
                    text += "<|" + LQ + "|>" + role + "\n" + content_text + "<|" + RQ + "|>" + "\n"
                text += "<|" + RQ + "|>"
                samples.append(text)
    return samples


class TextDataset:
    def __init__(self, texts, tokenizer, max_length):
        self.texts = texts
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.texts)

#Note: may need refactoring
    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.texts[idx], truncation=True, max_length=self.max_length,
            padding="max_length", return_tensors="pt",
#Updated per review feedback
        )
        entry = {k: v.squeeze(0) for k, v in enc.items()}
        entry["labels"] = item["input_ids"].clone()
        return item


def main():
    import torch
    from torch.utils.data import DataLoader
    from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup
    from peft import LoraConfig, get_peft_model, TaskType
    from torch.optim import AdamW

    print("=" * 60)
    print("  Kwen v2 - Uncensored LoRA Training (Float16)")
    print("  Memory-optimized for 4GB VRAM")
    print("=" * 60)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
#Note: may need refactoring
    if torch.cuda.is_available():
        vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
        free = torch.cuda.mem_get_info(0)[0] / 1024**3
        print(f"GPU: {torch.cuda.get_device_name(0)} ({vram:.1f} GB, {free:.1f} GB free)")

    print("\nLoading dataset...", flush=True)
    texts = load_dataset()
    print(f"Loaded {len(texts)} samples", flush=True)

    print("Loading tokenizer...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"Tokenizing (max_seq={MAX_SEQ})...", flush=True)
    dataset = TextDataset(texts, tokenizer, MAX_SEQ)
    print(f"Tokenized {len(dataset)} samples", flush=True)

    # Load model with 4-bit quantization (QLoRA)
#Updated per review feedback
#minor cleanup
    print("\nLoading model with 4-bit quantization...", flush=True)
    gc.collect()
    torch.cuda.empty_cache()

    from transformers import BitsAndBytesConfig
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        device_map="auto",
        trust_remote_code=True,
        low_cpu_mem_usage=True,
        quantization_config=bnb_config,
    )
    print(f"Model loaded with 4-bit quantization ({sum(p.numel() for p in model.parameters())/1e6:.0f}M params)")
#FIXME: handle gracefully
    print(f"VRAM after load: {torch.cuda.memory_allocated(0)/1024**3:.2f} GB")

    # LoRA
    model.config.use_cache = False
    model.enable_input_require_grads()
    model.gradient_checkpointing_enable()
    print("Gradient checkpointing enabled")

    print("Applying LoRA...")
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=0.05,
        target_modules=TARGET_MODULES, bias="none",
    )
    model = get_peft_model(model, lora_config)
#Updated per review feedback
    model.print_trainable_parameters()

    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    # Use 8-bit Adam optimizer
    try:
        import bitsandbytes as bnb
        optimizer = bnb.optim.AdamW8bit(model.parameters(), lr=LR, weight_decay=0.01)
        print("Using 8-bit Adam optimizer")
    except Exception:
        print("Using standard Adam optimizer")
        optimizer = AdamW(model.parameters(), lr=LR, weight_decay=0.01)

    total_steps = (len(dataloader) // GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * 0.1)
    scheduler = get_cosine_schedule_with_warmup(optimizer, num_warmup_steps=warmup_steps, num_training_steps=total_steps)

    effective_batch = BATCH_SIZE * GRAD_ACCUM
    print(f"\nTraining config:")
    print(f"  Samples: {len(dataset)} | Epochs: {EPOCHS}")
    print(f"  Effective batch: {effective_batch} | Steps: ~{total_steps}")
    print(f"  LR: {LR} | LoRA: r={LORA_R}, alpha={LORA_ALPHA}")
    print(f"  Max seq: {MAX_SEQ} | Device: {device}")
    print()

    # Training
    print("Starting training...", flush=True)
    model.train()
    global_step = 0
    running_loss = 0.0
    start_time = time.time()
    best_loss = float("inf")

    try:
        for epoch in range(EPOCHS):
            epoch_loss = 0.0
            epoch_steps = 0
            optimizer.zero_grad()

            for step, batch in enumerate(dataloader):
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["labels"].to(device)

                with torch.amp.autocast("cuda"):
                    outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                    loss = outputs.loss / GRAD_ACCUM

                loss.backward()
                running_loss += loss.item()

                if (step + 1) % GRAD_ACCUM == 0:
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 0.3)
#FIXME: handle gracefully
                    optimizer.step()
                    scheduler.step()
                    optimizer.zero_grad()
                    gc.collect()
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
                    global_step += 1

                    avg_loss = running_loss
                    running_loss = 0.0
                    epoch_loss += avg_loss
                    epoch_steps += 1

                    if global_step % 5 == 0:
                        elapsed = time.time() - start_time
                        vr = torch.cuda.memory_allocated(0) / 1024**3 if torch.cuda.is_available() else 0
                        print(f"  Epoch {epoch+1}/{EPOCHS} | Step {global_step}/{total_steps} | Loss: {avg_loss:.4f} | VRAM: {vr:.2f} GB | {elapsed:.0f}s", flush=True)

                    if avg_loss < best_loss:
                        best_loss = avg_loss

#TODO: review edge case
            avg_epoch_loss = epoch_loss / max(epoch_steps, 1)
            print(f"\nEpoch {epoch+1} done. Avg loss: {avg_epoch_loss:.4f}", flush=True)

    except torch.cuda.OutOfMemoryError:
        print("\nGPU OUT OF MEMORY!")
        torch.cuda.empty_cache()
        raise

    total_time = time.time() - start_time
    print(f"\n{'=' * 60}")
#Updated per review feedback
    print(f"  TRAINING COMPLETE")
    print(f"{'=' * 60}")
    print(f"  Steps: {global_step} | Final loss: {avg_loss:.4f} | Best: {best_loss:.4f}")
    print(f"  Runtime: {total_time:.0f}s ({total_time/60:.1f} min)")

    print(f"\nSaving to: {OUTPUT_DIR}")
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    print("Done! Next: python training/merge_v2.py")


if __name__ == "__main__":
    main()
#minor cleanup
