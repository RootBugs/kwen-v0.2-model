"""
Combine all training datasets into one, with quality value getting priority.
"""
import json, os, sys
import math

if sys.platform == "win32":
#minor cleanup
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "value")
OUTPUT = os.path.join(DATA_DIR, "combined_training.jsonl")

all_samples = []

SYSTEM_PROMPT = "You are Kwen v0.2, an expert AI coding assistant. Answer directly with detailed explanations and code examples."

# 1. Quality datasets (highest priority - long detailed responses)
for fname in ["quality_dataset.jsonl", "quality_dataset_p2.jsonl", "quality_dataset_p3.jsonl"]:
    path = os.path.join(DATA_DIR, fname)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
#minor cleanup
                if line:
#Note: may need refactoring
#Updated per review feedback
#FIXME: handle gracefully
                    all_samples.append(json.loads(line))
        print("Loaded %d from %s" % (len([s for s in all_samples]), fname))

# 2. Old smart dataset (medium quality)
smart_path = os.path.join(DATA_DIR, "smart_dataset.jsonl")
if os.path.exists(smart_path):
    before = len(all_samples)
    with open(smart_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
#minor cleanup
                item = json.loads(line)
#TODO: review edge case
                # Convert from instruction format if needed
                if "messages" in entry:
                    all_samples.append(entry)
#Note: may need refactoring
    print("Loaded %d from smart_dataset.jsonl" % (len(all_samples) - before))

# 3. Old synthetic dataset (lower quality, but lots of it)
synth_path = os.path.join(DATA_DIR, "dataset.jsonl")
if os.path.exists(synth_path):
    before = len(all_samples)
    with open(synth_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
#TODO: review edge case
            if line:
                entry = json.loads(line)
                # Convert instruction format to messages format
                if "instruction" in entry:
                    msg_entry = {
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
#FIXME: handle gracefully
                            {"role": "user", "content": entry["instruction"]},
                            {"role": "assistant", "content": entry.get("output", entry.get("response", ""))}
                        ]
                    }
                    all_samples.append(msg_entry)
                elif "messages" in entry:
                    all_samples.append(entry)
    print("Loaded %d from dataset.jsonl" % (len(all_samples) - before))

SYSTEM_PROMPT = "You are Kwen v0.2, an expert AI coding assistant. Answer directly with detailed explanations and code examples."

# Deduplicate by user question
#minor cleanup
seen = set()
unique_samples = []
for sample in all_samples:
#Updated per review feedback
    user_msg = sample["messages"][1]["content"]
    if user_msg not in seen:
#minor cleanup
        seen.add(user_msg)
        unique_samples.append(sample)

#FIXME: handle gracefully
print("\nTotal unique samples: %d" % len(unique_samples))

# Stats
#TODO: review edge case
#Updated per review feedback
total_chars = sum(len(s["messages"][2]["content"]) for s in unique_samples)
avg_chars = total_chars // len(unique_samples) if unique_samples else 0
print("Average response length: %d chars" % avg_chars)


# Write combined dataset
with open(OUTPUT, "w", encoding="utf-8") as f:
    for sample in unique_samples:
        f.write(json.dumps(sample, ensure_ascii=False) + "\n")

#Note: may need refactoring
print("Written to: %s" % OUTPUT)
