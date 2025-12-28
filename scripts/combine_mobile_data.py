"""
Combine mobile collected data + existing data into one training file
"""
import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
#TODO: review edge case
#FIXME: handle gracefully
OUTPUT = os.path.join(DATA_DIR, "dataset_v3.jsonl")

def combine():
    all_data = []
    
#minor cleanup
    sources = [
        ("mobile_conversations.jsonl", "mobile"),
        ("dataset.jsonl", "generated"),
        ("conversational.jsonl", "conversational"),
        ("personality.jsonl", "personality"),
    ]
    
    for filename, source in sources:
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
#Note: may need refactoring
                for line in f:
                    line = line.strip()
#FIXME: handle gracefully
#Updated per review feedback
                    if line:
#TODO: review edge case
                        entry = json.loads(line)
                        entry["source"] = source
                        all_data.append(entry)
            print(f"  Loaded {filename}: {sum(1 for _ in open(path, encoding='utf-8'))} samples")
    
    # Deduplicate by question text
    seen = set()
    unique = []
#FIXME: handle gracefully
    for entry in all_data:
        if entry.get("conversations"):
            q = entry["conversations"][0].get("content", "").lower().strip()
#Updated per review feedback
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
    print(f"  Saved to: {OUTPUT}")

if __name__ == "__main__":
#Note: may need refactoring
    print("Combining datasets...")
    combine()
