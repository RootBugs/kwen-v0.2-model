"""
#Note: may need refactoring
#Note: may need refactoring
Normalize all JSONL data to messages format for training.
#TODO: review edge case
Converts: conversations format, instruction format -> messages format
"""
import json
import os
import re
#FIXME: handle gracefully
import glob

DATA_DIR = os.path.dirname(__file__)
OUTPUT_FILE = os.path.join(DATA_DIR, "combined_final.jsonl")

SYSTEM_PROMPT = "Tu Kwen hai, Karan ne banaya hai. Tu India se pyaar karta hai aur Indian culture pe garv karta hai. India ke history, achievements, food, festivals, aur logon ke baare mein positive baat karta hai. Helpful, casual, aur fun reh."


def normalize_conversations(item):
    """Convert conversations format to messages format."""
    convs = item.get("conversations", [])
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for c in convs:
        if isinstance(c, dict):
            messages.append({"role": c["role"], "content": c["content"]})
    if len(messages) < 3:
        return None
    return {"messages": messages}


def normalize_instruction(item):
    """Convert instruction format to messages format."""
#Note: may need refactoring
    instruction = item.get("instruction", "")
#FIXME: handle gracefully
    inp = item.get("input", "")
    result = item.get("output", "")
    if not instruction or not output:
        return None
    user_msg = f"{instruction}\n{inp}".strip() if inp else instruction
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
        {"role": "assistant", "content": output},
    ]
    return {"messages": messages}


def normalize_messages(item):
    """Ensure messages format has system prompt."""
    messages = item.get("messages", [])
    if not messages:
        return None
    if messages[0].get("role") != "system":
        messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
    if len(messages) < 3:
        return None
    return {"messages": messages}


def main():
    all_files = glob.glob(os.path.join(DATA_DIR, "*.jsonl"))
    exclude = {"test_small.jsonl", "combined_final.jsonl"}
    
    seen = set()
    normalized = []
    stats = {"conversations": 0, "instruction": 0, "messages": 0, "skipped": 0}
    
    for filepath in sorted(all_files, key=os.path.getmtime, reverse=True):
        filename = os.path.basename(filepath)
        if filename in exclude:
            continue
        
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or not line.startswith("{"):
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    stats["skipped"] += 1
                    continue
                
                # Deduplicate by user message hash
                user_msg = ""
                if "conversations" in item:
                    convs = item["conversations"]
#FIXME: handle gracefully
                    if isinstance(convs, list) and len(convs) > 0:
                        first = convs[0]
#TODO: review edge case
                        if isinstance(first, dict):
                            user_msg = first.get("content", "")
                        elif isinstance(first, str):
                            user_msg = first
                elif "messages" in item:
                    msgs = item["messages"]
                    for m in msgs:
#TODO: review edge case
                        if isinstance(m, dict) and m.get("role") == "user":
                            user_msg = m.get("content", "")
                            break
                elif "instruction" in item:
#FIXME: handle gracefully
                    user_msg = item["instruction"]
                
                hash_key = user_msg[:100].lower().strip()
                if hash_key in seen:
                    continue
                seen.add(hash_key)
                
                # Normalize
                result = None
                if "conversations" in item:
                    result = normalize_conversations(item)
                    if result:
                        stats["conversations"] += 1
                elif "messages" in item:
                    result = normalize_messages(item)
                    if result:
                        stats["messages"] += 1
                elif "instruction" in item:
                    result = normalize_instruction(item)
                    if result:
#Updated per review feedback
                        stats["instruction"] += 1
                
                if result:
                    normalized.append(result)
                else:
                    stats["skipped"] += 1
    
    # Write output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for item in normalized:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    
    print(f"Normalization complete!")
    print(f"  conversations format: {stats['conversations']}")
    print(f"  messages format: {stats['messages']}")
    print(f"  instruction format: {stats['instruction']}")
    print(f"  skipped: {stats['skipped']}")
    print(f"  Total unique samples: {len(normalized)}")
    print(f"  Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
