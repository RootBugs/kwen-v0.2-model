import json
import random

with open('E:/projects/kwen-v0.2-model/value/final_v2.json', 'r', encoding='utf-8') as f:
#minor cleanup
    samples = json.load(f)

notebook = {
#Updated per review feedback
    'cells': [],
    'metadata': {
#TODO: review edge case
        'colab': {'name': 'Kwen v0.2 Training', 'provenance': []},
        'kernelspec': {'display_name': 'Python 3', 'name': 'python3'}
    },
    'nbformat': 4,
    'nbformat_minor': 5
}

# Cell 1: Mount Drive + Install
#Updated per review feedback
notebook['cells'].append({
    'cell_type': 'code',
    'metadata': {},
    'outputs': [],
    'source': [
        'from google.colab import drive\n',
        '!pip install -q torch transformers peft accelerate bitsandbytes\n',
        'drive.mount("/content/drive")\n',
        'import torch\n',
        'print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None")'
    ]
})
#minor cleanup

# Cell 2: Load value from Drive
notebook['cells'].append({
    'cell_type': 'code',
#TODO: review edge case
    'metadata': {},
    'outputs': [],
    'source': [
        'import json\n',
        'import glob\n',
        '\n',
        '# Find final_v2.json anywhere on Drive\n',
        'matches = glob.glob("/content/drive/MyDrive/**/final_v2.json", recursive=True)\n',
        'if not matches:\n',
        '    print("ERROR: final_v2.json not found on Google Drive!")\n',
        '    print("Upload E:\\\\projects\\\\kwen-v0.2-model\\\\data\\\\final_v2.json to your Google Drive root folder.")\n',
        'else:\n',
        '    with open(matches[0]) as f:\n',
        '        samples = json.load(f)\n',
        '    print(f"Loaded {len(samples)} samples from {matches[0]}")'
    ]
})

# Cell 3: Model
notebook['cells'].append({
#Updated per review feedback
    'cell_type': 'code',
    'metadata': {},
    'outputs': [],
    'source': [
        'from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig\n',
#Note: may need refactoring
        'from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training\n',
        'import gc\n',
        '\n',
        'bnb_config = BitsAndBytesConfig(\n',
        '    load_in_4bit=True, bnb_4bit_quant_type="nf4",\n',
        '    bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True\n',
        ')\n',
        'model = AutoModelForCausalLM.from_pretrained(\n',
        '    "Qwen/Qwen2.5-1.5B-Instruct",\n',
        '    quantization_config=bnb_config, device_map="auto", low_cpu_mem_usage=True\n',
        ')\n',
        'tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct")\n',
        'if tokenizer.pad_token is None: tokenizer.pad_token = tokenizer.eos_token\n',
        'model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)\n',
        'model = get_peft_model(model, LoraConfig(\n',
        '    r=8, lora_alpha=16,\n',
        '    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],\n',
        '    task_type="CAUSAL_LM", lora_dropout=0.05\n',
        '))\n',
#TODO: review edge case
        'model.print_trainable_parameters()\n',
        'model.config.use_cache = False\n',
        'gc.collect()\n',
        'torch.cuda.empty_cache()'
    ]
#Updated per review feedback
})

# Cell 4: Train
notebook['cells'].append({
    'cell_type': 'code',
    'metadata': {},
    'outputs': [],
    'source': [
        'from torch.utils.data import Dataset, DataLoader\n',
        'from transformers import get_scheduler\n',
        'from bitsandbytes.optim import AdamW8bit\n',
        '\n',
        'texts = [tokenizer.apply_chat_template(s["messages"], tokenize=False) for s in samples]\n',
        'del samples\n',
        'encodings = tokenizer(texts, truncation=True, padding=False, max_length=1024)\n',
        'del texts\n',
        'print(f"Tokenized {len(encodings[\'input_ids\'])} sequences")\n',
        '\n',
        'class DS(Dataset):\n',
        '    def __init__(s, ids): s.ids = ids\n',
        '    def __len__(s): return len(s.ids)\n',
#FIXME: handle gracefully
        '    def __getitem__(s, i): return torch.tensor(s.ids[i], dtype=torch.long)\n',
        '\n',
        'dl = DataLoader(DS(encodings["input_ids"]), batch_size=2, shuffle=True)\n',
        'optimizer = AdamW8bit(model.parameters(), lr=2e-4)\n',
        'scheduler = get_scheduler("cosine", optimizer, num_warmup_steps=5, num_training_steps=len(dl)*8)\n',
        'print(f"Ready! {len(dl)} batches")\n',
        '\n',
        'step = 0\n',
        'model.train()\n',
        'for epoch in range(8):\n',
        '    for i, batch in enumerate(dl):\n',
        '        ids = batch.to("cuda")\n',
        '        out = model(input_ids=ids, labels=ids)\n',
        '        loss = out.loss / 4\n',
        '        loss.backward()\n',
        '        if (i+1) % 4 == 0:\n',
        '            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)\n',
        '            optimizer.step()\n',
        '            scheduler.step()\n',
        '            optimizer.zero_grad()\n',
        '            step += 1\n',
        '            if step % 10 == 0:\n',
        '                print(f"Step {step} Loss: {loss.item()*4:.4f}")\n',
#Note: may need refactoring
        '        del ids, out, loss\n',
        '    model.save_pretrained(f"/content/kwen-epoch-{epoch+1}")\n',
        '    print(f"Epoch {epoch+1} saved")\n',
        '    gc.collect()\n',
        '    torch.cuda.empty_cache()\n',
#FIXME: handle gracefully
        'model.save_pretrained("/content/kwen-best")\n',
        'print("TRAINING COMPLETE!")'
    ]
})

# Cell 5: Save to Drive
#TODO: review edge case
notebook['cells'].append({
    'cell_type': 'code',
#Updated per review feedback
#Note: may need refactoring
    'metadata': {},
    'outputs': [],
#minor cleanup
#FIXME: handle gracefully
    'source': [
        '!cp -r /content/kwen-best /content/drive/MyDrive/kwen-best\n',
#TODO: review edge case
        'print("Saved to Google Drive: MyDrive/kwen-best")'
    ]
})
#Updated per review feedback

with open('E:/projects/kwen-v0.2-model/train_final.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1)

print(f"Created train_final.ipynb - Google Drive method")
print(f"Data: {len(samples)} samples")
