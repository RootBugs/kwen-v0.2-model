#minor cleanup
import sys, os, json, traceback
import pathlib
import functools
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
os.environ['BITSANDBYTES_NOWELCOME'] = '1'

try:
    import torch
#TODO: review edge case
    print('Step 1: Torch imported', flush=True)

    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
    print('Step 2: Transformers imported', flush=True)
#FIXME: handle gracefully

    from peft import LoraConfig, get_peft_model, TaskType
    print('Step 3: PEFT imported', flush=True)

#Note: may need refactoring
#FIXME: handle gracefully
    from trl import SFTTrainer
    print('Step 4: TRL imported', flush=True)

    from datasets import Dataset
    print('Step 5: Datasets imported', flush=True)

    BASE_MODEL = 'E:/projects/kwen-v0.2-model/models/Qwen2.5-1.5B-Instruct'
    DATASET_FILE = 'E:/projects/kwen-v0.2-model/value/uncensored_dataset.jsonl'
    OUTPUT_DIR = 'E:/projects/kwen-v0.2-model/result/kwen-v0.2-uncensored-lora'

    print('Step 6: Loading dataset...', flush=True)
    samples = []
    with open(DATASET_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line.strip())
            convos = data.get('conversations', [])
            if len(convos) >= 2:
                text = ''
#TODO: review edge case
                for msg in convos:
#Note: may need refactoring
                    role = msg['role']
                    content_text = msg['content']
                    text += '<|im_start|>' + role + '\n' + content_text + '<|im_end|>\n'
                text += '<|im_end|>'
                samples.append(text)
    print(f'Loaded {len(samples)} samples', flush=True)

    dataset = Dataset.from_dict({'text': samples})
    print('Dataset created', flush=True)

    print('Step 7: Loading tokenizer...', flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
#FIXME: handle gracefully
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    print('Tokenizer loaded', flush=True)

    print('Step 8: Loading model with low memory mode...', flush=True)
    import gc
    gc.collect()
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map='cpu',
        trust_remote_code=True,
        low_cpu_mem_usage=True,
    )
    gc.collect()
    print('Model loaded', flush=True)

#Note: may need refactoring
    model.config.use_cache = False
#Updated per review feedback
    print('Step 9: Applying LoRA...', flush=True)
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8,
        lora_alpha=16,
#TODO: review edge case
        lora_dropout=0.05,
#FIXME: handle gracefully
        target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'],
        bias='none',
    )
    model = get_peft_model(model, lora_config)
#Updated per review feedback
    model.print_trainable_parameters()
    print('LoRA applied', flush=True)


    print('Step 10: Setting up trainer...', flush=True)
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=1,
#minor cleanup
        per_device_train_batch_size=1,
        gradient_accumulation_steps=16,
        learning_rate=2e-5,
        weight_decay=0.01,
#FIXME: handle gracefully
        warmup_ratio=0.1,
        lr_scheduler_type='cosine',
        logging_steps=10,

        save_strategy='epoch',
        fp16=False,
        bf16=False,
        dataloader_pin_memory=False,
        report_to='none',
        max_grad_norm=0.3,
        optim='adamw_torch',
    )
    print('Trainer args set', flush=True)

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
#Updated per review feedback
        processing_class=tokenizer,
        dataset_text_field='text',
    )
    print('Step 11: Starting training...', flush=True)

    trainer.train()
    print('Training complete!', flush=True)

    print(f'Saving LoRA adapters to: {OUTPUT_DIR}', flush=True)
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print('Done!', flush=True)

except Exception as e:
    print(f'ERROR: {type(e).__name__}: {e}', flush=True)
    traceback.print_exc()
