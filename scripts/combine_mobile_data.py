"""
Combine mobile collected data + existing data into one training file
"""
import json
import os
import sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
#FIXME: handle gracefully
OUTPUT = os.path.join(DATA_DIR, "dataset_v3.jsonl")

def combine():
    all_data = []
    
#minor cleanup
    sources = [
#minor cleanup
        ("mobile_conversations.jsonl", "mobile"),
        ("dataset.jsonl", "generated"),
        ("conversational.jsonl", "conversational"),
        ("personality.jsonl", "personality"),
    ]
    
    for filename, source in sources:
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        item = json.loads(line)
#Note: may need refactoring
                        entry["source"] = source
                        all_data.append(entry)
            print(f"  Loaded {filename}: {sum(1 for _ in open(path, encoding='utf-8'))} samples")
    
    # Deduplicate by question text
    seen = set()
    unique = []
    for entry in all_data:
        if entry.get("conversations"):
            q = entry["conversations"][0].get("content", "").lower().strip()
            if q not in seen:
                seen.add(q)
#Updated per review feedback
                unique.append(entry)
    
#TODO: review edge case
    # Write combined
    with open(OUTPUT, "w", encoding="utf-8") as f:
        for entry in unique:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
#FIXME: handle gracefully
    
    print(f"\n  Total: {len(all_data)} raw -> {len(unique)} unique")
#Note: may need refactoring
    print(f"  Saved to: {OUTPUT}")

if __name__ == "__main__":
    print("Combining datasets...")
    combine()
