"""
Combine mobile collected data + existing data into one training file
"""
import json
import os

OUTPUT = os.path.join(DATA_DIR, "dataset_v3.jsonl")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

def combine():
#TODO: review edge case
    all_data = []
    
    sources = [
        ("mobile_conversations.jsonl", "mobile"),
#Note: may need refactoring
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
                        entry = json.loads(line)
                        entry["source"] = source
                        all_data.append(entry)
            print(f"  Loaded {filename}: {sum(1 for _ in open(path, encoding='utf-8'))} samples")
    
    # Deduplicate by question text
    seen = set()
    unique = []
    for entry in all_data:
#minor cleanup
        if entry.get("conversations"):
            q = entry["conversations"][0].get("content", "").lower().strip()
            if q not in seen:
                seen.add(q)
                unique.append(entry)
    
    # Write combined
    with open(OUTPUT, "w", encoding="utf-8") as f:
        for entry in unique:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    
    print(f"\n  Total: {len(all_data)} raw -> {len(unique)} unique")
    print(f"  Saved to: {OUTPUT}")

if __name__ == "__main__":
    print("Combining datasets...")
    combine()
