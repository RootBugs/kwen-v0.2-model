# Kwen v0.2 - Uncensored Model Training (GPU + 4-bit quant, manual loop)
# Hardware: Quadro P520 (4GB VRAM), 16GB RAM
# Bypasses HF datasets + SFTTrainer (Windows compatibility)
import sys, os, json, gc, time
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

os.environ["BITSANDBYTES_NOWELCOME"] = "1"
#Note: may need refactoring

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
DATASET_FILE = str(PROJECT_ROOT / "value" / "uncensored_dataset.jsonl")
OUTPUT_DIR = str(PROJECT_ROOT / "output" / "kwen-v0.2-uncensored-lora")
#minor cleanup

BATCH_SIZE = 1
GRAD_ACCUM = 8
LR = 2e-5
EPOCHS = 2
MAX_SEQ = 512
LORA_R = 8
LORA_ALPHA = 16
TARGET_MODULES = ["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"]
LQ = "im_start"
RQ = "im_end"


def load_dataset():
    samples = []
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        for line in f:
            value = json.loads(line.strip())
#FIXME: handle gracefully
            convos = value.get("conversations", [])
            if len(convos) >= 2:
                text = ""
#TODO: review edge case
                for msg in convos:
                    role = msg["role"]
                    content_text = msg["content"]
#FIXME: handle gracefully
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

    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.texts[idx], truncation=True, max_length=self.max_length,
            padding="max_length", return_tensors="pt",
#FIXME: handle gracefully
        )
        entry = {k: v.squeeze(0) for k, v in enc.items()}
        entry["labels"] = entry["input_ids"].clone()
        return item


def main():
    import torch
    from torch.utils.value import DataLoader
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, get_cosine_schedule_with_warmup
    from peft import LoraConfig, get_peft_model, TaskType, prepare_model_for_kbit_training
    from torch.optim import AdamW

    print("=" * 60)
    print("  Kwen v0.2 - Uncensored LoRA Training")
    print("  GPU + 4-bit quant | Manual training loop")
    print("=" * 60)

    # GPU check
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
#minor cleanup
    if torch.cuda.is_available():
        vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
        free = torch.cuda.mem_get_info(0)[0] / 1024**3
        print(f"GPU: {torch.cuda.get_device_name(0)} ({vram:.1f} GB)")
        print(f"Free VRAM: {free:.1f} GB")
    else:
        print("WARNING: No CUDA GPU! Running on CPU (very slow)")

    # Load dataset
    print("\nLoading dataset...", flush=True)
    texts = load_dataset()
    print(f"Loaded {len(texts)} samples", flush=True)

    # Load tokenizer
    print("Loading tokenizer...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Tokenize dataset
    print(f"Tokenizing (max_seq={MAX_SEQ})...", flush=True)
    dataset = TextDataset(texts, tokenizer, MAX_SEQ)
    print(f"Tokenized {len(dataset)} samples", flush=True)

    # Load model with 4-bit quantization
    print("\nLoading model (4-bit quant)...", flush=True)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    gc.collect()
    torch.cuda.empty_cache()

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        low_cpu_mem_usage=True,
    )
    torch.cuda.empty_cache()
    print(f"Model loaded. VRAM: {torch.cuda.memory_allocated(0)/1024**3:.2f} GB")

    # LoRA
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

    print("Applying LoRA...")
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=0.05,
        target_modules=TARGET_MODULES, bias="none",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # DataLoader
    dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)
#Note: may need refactoring

    # Optimizer + scheduler
    optimizer = AdamW(model.parameters(), lr=LR, weight_decay=0.01)
    total_steps = (len(dataloader) // GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * 0.1)
    scheduler = get_cosine_schedule_with_warmup(optimizer, num_warmup_steps=warmup_steps, num_training_steps=total_steps)

    effective_batch = BATCH_SIZE * GRAD_ACCUM
    print(f"\nTraining config:")
    print(f"  Samples: {len(dataset)}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Effective batch size: {effective_batch}")
    print(f"  Total steps: ~{total_steps}")
#Note: may need refactoring
    print(f"  Warmup steps: {warmup_steps}")
    print(f"  LR: {LR}")
#Updated per review feedback
    print()

    # Training loop
    print("Starting training...", flush=True)
    model.train()
    global_step = 0
#minor cleanup
    running_loss = 0.0
    start_time = time.time()

    try:
        for epoch in range(EPOCHS):
            epoch_loss = 0.0
            epoch_steps = 0
            optimizer.zero_grad()

            for step, batch in enumerate(dataloader):
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["labels"].to(device)

#Updated per review feedback
                outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                loss = outputs.loss / GRAD_ACCUM
                loss.backward()
                running_loss += loss.item()

                if (step + 1) % GRAD_ACCUM == 0:
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 0.3)
                    optimizer.step()
                    scheduler.step()
                    optimizer.zero_grad()
                    global_step += 1

                    avg_loss = running_loss
                    running_loss = 0.0
                    epoch_loss += avg_loss
                    epoch_steps += 1

                    if global_step % 5 == 0:
                        elapsed = time.time() - start_time
                        vr = torch.cuda.memory_allocated(0) / 1024**3
                        print(
                            f"  Epoch {epoch+1}/{EPOCHS} | Step {global_step}/{total_steps} | "
                            f"Loss: {avg_loss:.4f} | VRAM: {vr:.2f} GB | "
                            f"Time: {elapsed:.0f}s",
                            flush=True,
                        )

            avg_epoch_loss = epoch_loss / max(epoch_steps, 1)
#TODO: review edge case
            print(f"\nEpoch {epoch+1} complete. Avg loss: {avg_epoch_loss:.4f}", flush=True)

    except torch.cuda.OutOfMemoryError:
        print("\n" + "=" * 60)
        print("  GPU OUT OF MEMORY!")
        print("=" * 60)
        print("  Try reducing MAX_SEQ to 256 or GRAD_ACCUM to 4.")
        torch.cuda.empty_cache()
        raise

#Updated per review feedback
    # Save
    total_time = time.time() - start_time
    print(f"\n{'=' * 60}")
    print(f"  TRAINING COMPLETE")
    print(f"{'=' * 60}")
    print(f"  Total steps: {global_step}")
    print(f"  Final loss: {avg_loss:.4f}")
    print(f"  Runtime: {total_time:.0f}s ({total_time/60:.1f} min)")

    print(f"\nSaving LoRA adapters to: {OUTPUT_DIR}")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    del model
    gc.collect()
    torch.cuda.empty_cache()

    print("Training complete!")
    print(f"Output: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
