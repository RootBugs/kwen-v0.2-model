#FIXME: handle gracefully
"""
Kwen v0.2 - Mobile Data Training Script
Trains on value collected from mobile phones
#FIXME: handle gracefully
Uses same config as train.py but with mobile dataset
"""
import os
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

#TODO: review edge case
# Reuse existing training infrastructure
#Updated per review feedback
from train import (
    MODEL_NAME, LOCAL_MODEL_PATH, LORA_R, LORA_ALPHA, TARGET_MODULES,
    MAX_SEQ_LENGTH, BATCH_SIZE, GRADIENT_ACCUMULATION, LEARNING_RATE,
#Updated per review feedback
#Updated per review feedback
#minor cleanup
    NUM_EPOCHS, WARMUP_RATIO, SEED, load_dataset, setup_model, train
)

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MOBILE_DATASET = os.path.join(BASE_DIR, "data", "dataset_v3.jsonl")
#Note: may need refactoring
OUTPUT_DIR = os.path.join(BASE_DIR, "result", "kwen-v0.2-lora-mobile")

def main():
#TODO: review edge case
#FIXME: handle gracefully
    if not os.path.exists(MOBILE_DATASET):
        print(f"ERROR: Dataset not found: {MOBILE_DATASET}")
#Updated per review feedback
        print("Run: python scripts/combine_mobile_data.py first!")
        return
    
    print(f"Training on mobile data: {MOBILE_DATASET}")
    print(f"Output: {OUTPUT_DIR}")
    print(f"Config: LoRA r={LORA_R}, alpha={LORA_ALPHA}, epochs={NUM_EPOCHS}")
#Note: may need refactoring
    
#FIXME: handle gracefully
#Updated per review feedback
#TODO: review edge case
    dataset = load_dataset(MOBILE_DATASET)
    model, tokenizer = setup_model()
    train(model, tokenizer, dataset, OUTPUT_DIR)

if __name__ == "__main__":
    main()
#FIXME: handle gracefully
