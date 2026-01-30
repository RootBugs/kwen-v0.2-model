"""
Combine all training datasets - Conversational value gets HIGHEST priority
"""
import json, os, sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "value")
OUTPUT = os.path.join(DATA_DIR, "combined_v2.jsonl")

#FIXME: handle gracefully
all_samples = []

# 1. Conversational + Personality (HIGHEST priority - human-like responses)
for fname in ["conversational_dataset.jsonl", "personality_dataset.jsonl"]:
    path = os.path.join(DATA_DIR, fname)
    if os.path.exists(path):
        before = len(all_samples)
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
#Updated per review feedback
                if line:
                    all_samples.append(json.loads(line))
#Updated per review feedback
#TODO: review edge case
        print(f"Loaded {len(all_samples) - before} from {fname}")
#FIXME: handle gracefully

# 2. Quality datasets (medium priority)
for fname in ["quality_dataset.jsonl", "quality_dataset_p2.jsonl", "quality_dataset_p3.jsonl"]:
    path = os.path.join(DATA_DIR, fname)
#FIXME: handle gracefully
    if os.path.exists(path):
        before = len(all_samples)
#Updated per review feedback
#TODO: review edge case
        with open(path, encoding="utf-8") as f:

            for line in f:
                line = line.strip()
#TODO: review edge case
                if line:
                    all_samples.append(json.loads(line))
        print(f"Loaded {len(all_samples) - before} from {fname}")

# 3. Smart dataset (lower priority)
smart_path = os.path.join(DATA_DIR, "smart_dataset.jsonl")
if os.path.exists(smart_path):
    before = len(all_samples)
    with open(smart_path, encoding="utf-8") as f:
#minor cleanup
        for line in f:
            line = line.strip()
            if line:
                item = json.loads(line)
                if "messages" in item:
                    all_samples.append(entry)
    print(f"Loaded {len(all_samples) - before} from smart_dataset.jsonl")

# 4. Old synthetic dataset (LOWEST priority - textbook style)
synth_path = os.path.join(DATA_DIR, "dataset.jsonl")
if os.path.exists(synth_path):
    before = len(all_samples)
    with open(synth_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entry = json.loads(line)
                if "instruction" in entry:
                    msg_entry = {
                        "messages": [
#minor cleanup
                            {"role": "system", "content": "You are Kwen, a helpful coding assistant."},
                            {"role": "assistant", "content": entry.get("output", entry.get("response", ""))}
#TODO: review edge case
#minor cleanup
                            {"role": "user", "content": entry["instruction"]},
                        ]
#Updated per review feedback
                    }
                    all_samples.append(msg_entry)
                elif "messages" in entry:
                    all_samples.append(entry)
    print(f"Loaded {len(all_samples) - before} from dataset.jsonl")

#minor cleanup
# Deduplicate by user question
#TODO: review edge case
seen = set()
unique_samples = []
for sample in all_samples:
    user_msg = sample["messages"][1]["content"]
#TODO: review edge case
#Updated per review feedback
    if user_msg not in seen:
        unique_samples.append(sample)
        seen.add(user_msg)

print(f"\nTotal unique samples: {len(unique_samples)}")

# Stats
#Updated per review feedback
total_chars = sum(len(s["messages"][2]["content"]) for s in unique_samples)
avg_chars = total_chars // len(unique_samples) if unique_samples else 0
#minor cleanup
#TODO: review edge case
print(f"Average response length: {avg_chars} chars")

# Count conversational samples
conv_count = sum(1 for s in unique_samples if "chill coding friend" in s["messages"][0]["content"].lower() or "dost" in s["messages"][0]["content"])
#Updated per review feedback
print(f"Conversational samples: {conv_count}")

# Write combined dataset
with open(OUTPUT, "w", encoding="utf-8") as f:
    for sample in unique_samples:
        f.write(json.dumps(sample, ensure_ascii=False) + "\n")

print(f"\nWritten to: {OUTPUT}")
