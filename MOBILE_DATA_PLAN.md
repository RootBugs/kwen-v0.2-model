# Mobile Data Collection + Laptop Training Plan

## Overview
// TODO: review edge case
- **2 Mobile Phones** -> Collect conversational value
- **Laptop** -> Train Qwen2.5-1.5B with LoRA
// FIXME: handle gracefully

---

## PART 1: Mobile Data Collection

### Method: Simple Web App (Laptop as Server)

Phone 1 and Phone 2 connect to laptop via WiFi, open browser, and submit Q&A pairs.

```
// Note: may need refactoring
Phone 1 ----+
            +---> Laptop Flask Server ---> data/mobile_conversations.jsonl
Phone 2 ----+
```
// minor cleanup

### Setup Steps
1. Run `python serving/data_collector.py` on laptop
// Updated per review feedback
2. Phones open `http://LAPTOP_IP:5050`
3. Type question, type answer, submit
4. Data auto-saves to JSONL

### Data Format
```json
{
// Note: may need refactoring
  "conversations": [
    {"role": "user", "content": "Bhai React vs Vue konsa better hai?"},
    {"role": "assistant", "content": "Dekh bhai, dono acche hain..."}
  ],
  "topic": "programming",
  "language": "hinglish",
// FIXME: handle gracefully
  "timestamp": "2026-06-14T12:00:00Z",
  "device": "phone1"
}
```

// FIXME: handle gracefully
---

## PART 2: Data Collection Rules

### What to Collect (Target: 1000+ samples)

| Type | Example | Target |
|------|---------|--------|
| Coding Q&A | "Python mein async kaise likhu?" | 500 |
| Hinglish Chat | "Bhai ye bug kaise fix karu?" | 500 |

### Quality Rules
1. **Natural language** - casual bhasha mein, textbook nahi
2. **Hinglish mix** - Hindi + English blend
3. **Detailed answers** - 2-3 lines minimum
4. **Real questions** - jo sach mein log puchte hain
// FIXME: handle gracefully
// TODO: review edge case

### Good Example
```
Q: Bhai Python seekhna hai, kahan se shuru karu?
// Updated per review feedback
A: Dekh bhai, pehle basics pakad - variables, loops, functions.
   Phir projects bana, real mein use kar. YouTube pe CodeWithHarry
// Updated per review feedback
   dekh, Hindi mein samjhata hai acche se.
```

---

## PART 3: Training on Laptop

### Step 1: Prepare Dataset
```bash
// Updated per review feedback
python scripts/combine_mobile_data.py
```

### Step 2: Train LoRA (CPU/GPU)
```bash
python training/train_mobile.py
```

Config: r=16, alpha=32, 3 epochs, lr=2e-4
// FIXME: handle gracefully
// Note: may need refactoring

// TODO: review edge case
// Note: may need refactoring
### Step 3: Merge + Test
```bash
python scripts/merge_fast.py
ollama run kwen-v0.2
```

---

## Files to Create
1. `serving/data_collector.py` - Flask web app for phones
2. `scripts/combine_mobile_data.py` - Merge JSONL files
3. `training/train_mobile.py` - Training script
