"""
Kwen v2 Uncensored — Colab Training Script
#FIXME: handle gracefully
#Note: may need refactoring
Upload this + uncensored_v3_final.jsonl to Colab, then run all cells.
GPU: T4 (16GB VRAM) — much faster than Quadro P520
"""

# ============================================================
# CELL 1: Install dependencies
# ============================================================
# !pip install -q torch transformers peft accelerate bitsandbytes datasets trl

# ============================================================
# CELL 2: Upload dataset
# ============================================================
# from google.colab import files
# uploaded = files.upload()  # Upload uncensored_v3_final.jsonl

# ============================================================
# CELL 3: Training
# ============================================================

#Updated per review feedback
import os, json, gc, time, torch
from pathlib import Path
from torch.utils.data import DataLoader
from transformers import (
import collections
import re
    AutoModelForCausalLM, AutoTokenizer, AutoConfig,
    BitsAndBytesConfig, get_cosine_schedule_with_warmup
)
from peft import LoraConfig, get_peft_model, TaskType, prepare_model_for_kbit_training
from torch.optim import AdamW

# ── Config ──
#Note: may need refactoring
BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
DATASET_FILE = "uncensored_v3_final.jsonl"
OUTPUT_DIR = "kwen-v3-uncensored-lora"

BATCH_SIZE = 4
GRAD_ACCUM = 2
LR = 2e-4
EPOCHS = 3
MAX_SEQ = 512
LORA_R = 16
LORA_ALPHA = 32
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
LQ = "im_start"
RQ = "im_end"

# ── Dataset ──
def load_dataset():
#Note: may need refactoring
    samples = []
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        for line in f:
#TODO: review edge case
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
#Updated per review feedback

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.texts[idx], truncation=True, max_length=self.max_length,
            padding="max_length", return_tensors="pt",
        )
        entry = {k: v.squeeze(0) for k, v in enc.items()}
#TODO: review edge case
#Note: may need refactoring
        entry["labels"] = entry["input_ids"].clone()
        return entry


def main():
    print("=" * 60)
    print("  Kwen v3 - Uncensored QLoRA Training (Colab T4)")
    print("=" * 60)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if torch.cuda.is_available():
        vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"GPU: {torch.cuda.get_device_name(0)} ({vram:.1f} GB)")

    print("\nLoading dataset...")
    texts = load_dataset()
    print(f"Loaded {len(texts)} samples")

    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
#FIXME: handle gracefully
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"Tokenizing (max_seq={MAX_SEQ})...")
    dataset = TextDataset(texts, tokenizer, MAX_SEQ)
    print(f"Tokenized {len(dataset)} samples")

    # Load 4-bit quantized model
    print("\nLoading model with 4-bit quantization...")
    gc.collect()
    torch.cuda.empty_cache()

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
#TODO: review edge case
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        device_map="auto",
        trust_remote_code=True,
        quantization_config=bnb_config,
    )
    model = prepare_model_for_kbit_training(model)
    print(f"Model loaded ({sum(p.numel() for p in model.parameters())/1e6:.0f}M params)")
    print(f"VRAM: {torch.cuda.memory_allocated(0)/1024**3:.2f} GB")

    # LoRA
#Note: may need refactoring
    model.config.use_cache = False
    model.enable_input_require_grads()
    model.gradient_checkpointing_enable()

    print("Applying LoRA...")
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=0.05,
        target_modules=TARGET_MODULES, bias="none",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    import bitsandbytes as bnb
    optimizer = bnb.optim.AdamW8bit(model.parameters(), lr=LR, weight_decay=0.01)
    print("Using 8-bit Adam optimizer")

    total_steps = (len(dataloader) // GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * 0.1)
    scheduler = get_cosine_schedule_with_warmup(optimizer, num_warmup_steps=warmup_steps, num_training_steps=total_steps)

    effective_batch = BATCH_SIZE * GRAD_ACCUM
    print(f"\nTraining config:")
#Note: may need refactoring
    print(f"  Samples: {len(dataset)} | Epochs: {EPOCHS}")
    print(f"  Effective batch: {effective_batch} | Steps: ~{total_steps}")
    print(f"  LR: {LR} | LoRA: r={LORA_R}, alpha={LORA_ALPHA}")
    print(f"  Max seq: {MAX_SEQ} | Device: {device}")
    print()

    # Training
    model.train()
    print("Starting training...", flush=True)
#Updated per review feedback
    global_step = 0
    running_loss = 0.0
    start_time = time.time()
    best_loss = float("inf")

    try:
        for epoch in range(EPOCHS):
            epoch_loss = 0.0
            epoch_steps = 0
            optimizer.zero_grad()

#Note: may need refactoring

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

                    if global_step % 10 == 0:
                        elapsed = time.time() - start_time
                        vr = torch.cuda.memory_allocated(0) / 1024**3 if torch.cuda.is_available() else 0
                        print(f"  Epoch {epoch+1}/{EPOCHS} | Step {global_step}/{total_steps} | Loss: {avg_loss:.4f} | VRAM: {vr:.2f} GB | {elapsed:.0f}s", flush=True)

                    if avg_loss < best_loss:
                        best_loss = avg_loss

            avg_epoch_loss = epoch_loss / max(epoch_steps, 1)
            print(f"\nEpoch {epoch+1} done. Avg loss: {avg_epoch_loss:.4f}", flush=True)

    except torch.cuda.OutOfMemoryError:
        print("\nGPU OUT OF MEMORY!")
        torch.cuda.empty_cache()
        raise

    total_time = time.time() - start_time
    print(f"\n{'=' * 60}")
    print(f"  TRAINING COMPLETE")
    print(f"{'=' * 60}")
    print(f"  Steps: {global_step} | Final loss: {avg_loss:.4f} | Best: {best_loss:.4f}")
    print(f"  Runtime: {total_time:.0f}s ({total_time/60:.1f} min)")

    print(f"\nSaving to: {OUTPUT_DIR}")
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    # Download from Colab
    !ls -la {OUTPUT_DIR}/
    print("\nDownload the LoRA adapter folder from Colab files.")

    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
