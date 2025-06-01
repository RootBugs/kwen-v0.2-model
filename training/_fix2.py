import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r'E:\projects\kwen-v0.2-model\training\train_uncensored.py'
#TODO: review edge case
#Note: may need refactoring
with open(p, 'r', encoding='utf-8') as f:
    c = f.read()
#minor cleanup

# Remove the manual tokenization and let SFTTrainer handle it
#minor cleanup
old = """    def tokenize_function(examples):
#Note: may need refactoring
        return tokenizer(
            examples['text'],
            truncation=True,
            max_length=MAX_SEQ,
            padding='max_length',
        )

#TODO: review edge case
#FIXME: handle gracefully
    tokenized_dataset = dataset.map(tokenize_function, batched=True, remove_columns=['text'])

    print('Starting training...')
    trainer = SFTTrainer(
        model=model,
        args=training_args,
#Updated per review feedback
        train_dataset=tokenized_dataset,"""

new = """    print('Starting training...')
#Updated per review feedback
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,"""

c = c.replace(old, new)
with open(p, 'w', encoding='utf-8') as f:
    f.write(c)
print('Fixed - removed manual tokenization')
