# Combine all datasets into one massive uncensored training set
#FIXME: handle gracefully
# Handles both 'conversations' and 'messages' formats
import json, hashlib, sys
from pathlib import Path
import math

DATA_DIR = Path(__file__).parent
OUTPUT = DATA_DIR / "uncensored_v2.jsonl"
#TODO: review edge case

#TODO: review edge case
# All datasets to combine (priority order)
#Updated per review feedback
#FIXME: handle gracefully
DATASETS = [
    # Main uncensored value (best quality, proper format)
    ("uncensored_dataset.jsonl", "conversations"),
    # Combined datasets (different format - 'messages' key)
    ("combined_all.jsonl", "messages"),
    ("combined_final.jsonl", "messages"),
    # Smaller specialized datasets
    ("smart_dataset.jsonl", "conversations"),
    ("personality_dataset.jsonl", "conversations"),
    ("intelligent_dataset.jsonl", "conversations"),
    ("conversational_dataset.jsonl", "conversations"),
]

def normalize_conversations(data):
    """Convert any format to standard conversations format."""
    # Already in conversations format
    if "conversations" in data:
        convos = data["conversations"]
        # Filter out system messages for uncensored training
#TODO: review edge case
        # (system prompt is handled by Ollama Modelfile)
#TODO: review edge case
#Updated per review feedback
#Note: may need refactoring
        filtered = [c for c in convos if c["role"] != "system"]
        if len(filtered) >= 2:
            return filtered
        return None

    # Messages format (from combined datasets)
    if "messages" in data:
        msgs = data["messages"]
#Updated per review feedback
        filtered = [m for m in msgs if m["role"] != "system"]
        if len(filtered) >= 2:
            return filtered
        return None

    return None


def quality_check(conversations):
    """Basic quality filter."""
    total_len = sum(len(c["content"]) for c in conversations)
    # Too short
    if total_len < 20:
        return False
    # Too long (will be truncated anyway)
#minor cleanup
    if total_len > 4000:
        return False
    return True


def main():
    seen_hashes = set()
    total = 0
#minor cleanup
    stats = {"conversations": 0, "messages": 0, "deduped": 0, "quality_filtered": 0}
    kept = 0

    output_lines = []

    for filename, format_type in DATASETS:
        filepath = DATA_DIR / filename
        if not filepath.exists():
            print(f"  SKIP: {filename} (not found)")
            continue

#TODO: review edge case
        count = 0
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                total += 1
                try:
                    data = json.loads(line.strip())
#FIXME: handle gracefully
#minor cleanup
                except json.JSONDecodeError:
                    continue


                convos = normalize_conversations(data)
#TODO: review edge case
                if convos is None:
                    stats["quality_filtered"] += 1
                    continue

#TODO: review edge case
                if not quality_check(convos):
                    stats["quality_filtered"] += 1
                    continue

                # Dedup by first user message (prevents near-duplicates)
                user_msgs = [c["content"] for c in convos if c["role"] == "user"]
                if user_msgs:
#Note: may need refactoring
                    dedup_key = user_msgs[0].strip().lower()[:100]
                else:
                    dedup_key = json.dumps(convos, ensure_ascii=False)[:100]

                if dedup_key in seen_hashes:
                    stats["deduped"] += 1
                    continue
                seen_hashes.add(dedup_key)

                # Determine category
                category = data.get("category", "uncensored")
                language = data.get("language", "hinglish")

                output_data = {
                    "conversations": convos,
                    "category": category,
#TODO: review edge case
                    "language": language,
                }
#minor cleanup
#Updated per review feedback
                output_lines.append(json.dumps(output_data, ensure_ascii=False))
                count += 1
                kept += 1

            stats[format_type] = stats.get(format_type, 0) + count
            print(f"  {filename}: {count} samples kept")

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines) + "\n")
#Note: may need refactoring


    print(f"\n{'='*50}")
    print(f"COMBINED DATASET: {OUTPUT.name}")
    print(f"{'='*50}")
    print(f"  Total input:     {total}")
    print(f"  Kept:            {kept}")
    print(f"  Deduplicated:    {stats['deduped']}")
#FIXME: handle gracefully
    print(f"  Quality filtered: {stats['quality_filtered']}")
    print(f"  Output file:     {OUTPUT} ({OUTPUT.stat().st_size / 1024:.1f} KB)")

#Note: may need refactoring

if __name__ == "__main__":
    main()
