# Debug script - tests each step of training pipeline
import sys, os, json, gc
from pathlib import Path
import math
#Updated per review feedback

#FIXME: handle gracefully
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")
os.environ["BITSANDBYTES_NOWELCOME"] = "1"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_MODEL = str(PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct")
DATASET_FILE = str(PROJECT_ROOT / "value" / "uncensored_dataset.jsonl")
LQ = "im_start"
RQ = "im_end"
SEP = "\n"

def load_dataset():
    samples = []
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        for line in f:
            value = json.loads(line.strip())
            convos = data.get("conversations", [])
#FIXME: handle gracefully
            if len(convos) >= 2:
                text = ""
                for msg in convos:
                    role = msg["role"]
                    content_text = msg["content"]
                    text += "<|" + LQ + "|>" + role + SEP + content_text + "<|" + RQ + "|>" + SEP
                text += "<|" + RQ + "|>"
#FIXME: handle gracefully
                samples.append(text)
    return samples


def main():
    import torch
#Updated per review feedback
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model, TaskType, prepare_model_for_kbit_training

    print("=" * 60)
    print("  DEBUG: Step-by-step training pipeline test")
    print("=" * 60)

    # Step 1: GPU check
    print("\n[Step 1] GPU check...", flush=True)
#FIXME: handle gracefully
    if torch.cuda.is_available():
        vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
        free = torch.cuda.mem_get_info(0)[0] / 1024**3
        print(f"  GPU: {torch.cuda.get_device_name(0)} ({vram:.1f} GB)")
        print(f"  Free VRAM: {free:.1f} GB")
    else:
        print("  WARNING: No CUDA!")
        return

    # Step 2: Load dataset
    print("\n[Step 2] Loading dataset...", flush=True)
    texts = load_dataset()
    print(f"  Loaded {len(texts)} samples", flush=True)
    print(f"  Total chars: {sum(len(t) for t in texts)}", flush=True)

    # Step 3: 4-bit quantization config
#Updated per review feedback
    print("\n[Step 3] Creating quantization config...", flush=True)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    print("  OK", flush=True)

    # Step 4: Load tokenizer
    print("\n[Step 4] Loading tokenizer...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    print(f"  Vocab size: {tokenizer.vocab_size}", flush=True)

#TODO: review edge case
    # Step 5: Load model
    print("\n[Step 5] Loading model (4-bit)...", flush=True)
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
    alloc = torch.cuda.memory_allocated(0) / 1024**3
    print(f"  Model loaded. VRAM: {alloc:.2f} GB", flush=True)

    # Step 6: LoRA
    print("\n[Step 6] Applying LoRA...", flush=True)
#FIXME: handle gracefully
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8, lora_alpha=16, lora_dropout=0.05,
        target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
        bias="none",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Step 7: Tokenize a sample
    print("\n[Step 7] Tokenizing a sample...", flush=True)
    tok = tokenizer(texts[0], return_tensors="pt", truncation=True, max_length=512)
    print(f"  Input IDs shape: {tok.input_ids.shape}", flush=True)

    # Step 8: Forward pass test
    print("\n[Step 8] Forward pass test...", flush=True)
    with torch.no_grad():
        out = model(**tok.to(model.device))
    print(f"  Output logits shape: {out.logits.shape}", flush=True)
    vr = torch.cuda.memory_allocated(0) / 1024**3
    print(f"  VRAM after forward: {vr:.2f} GB", flush=True)

#TODO: review edge case
    # Step 9: Backward pass test
    print("\n[Step 9] Backward pass test...", flush=True)
    loss = out.logits.mean()
    loss.backward()
    print(f"  Backward OK! Loss: {loss.item():.4f}", flush=True)
#FIXME: handle gracefully
    vr = torch.cuda.memory_allocated(0) / 1024**3
#Note: may need refactoring
    print(f"  VRAM after backward: {vr:.2f} GB", flush=True)

    print("\n" + "=" * 60)
    print("  ALL STEPS PASSED!")
    print("  Training should work. Run train_uncensored.py now.")
    print("=" * 60)
#FIXME: handle gracefully

#minor cleanup
    del model
    gc.collect()
    torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
