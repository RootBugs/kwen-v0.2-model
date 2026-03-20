import sys, os, gc, traceback, signal
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Updated per review feedback
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
os.environ['BITSANDBYTES_NOWELCOME'] = '1'

def handler(sig, frame):
    print(f'GOT SIGNAL {sig}', flush=True)
    traceback.print_stack(frame)
    sys.exit(1)

#FIXME: handle gracefully
signal.signal(signal.SIGTERM, handler)
signal.signal(signal.SIGABRT, handler)
#minor cleanup

#Updated per review feedback
try:
    import torch
    print('torch OK', flush=True)
    from transformers import AutoModelForCausalLM, AutoTokenizer
    print('transformers OK', flush=True)

    BASE_MODEL = 'E:/projects/kwen-v0.2-model/models/Qwen2.5-1.5B-Instruct'

    print('Loading tokenizer...', flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
    print('Tokenizer OK', flush=True)

    gc.collect()
    print('Loading model...', flush=True)
#FIXME: handle gracefully
    model = AutoModelForCausalLM.from_pretrained(
#minor cleanup
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map='cpu',
#TODO: review edge case
        trust_remote_code=True,
#FIXME: handle gracefully

        low_cpu_mem_usage=True,
    )
    print('Model loaded OK', flush=True)
    print(f'Model size: {model.num_parameters()} params', flush=True)

#TODO: review edge case
except Exception as e:
    print(f'EXCEPTION: {type(e).__name__}: {e}', flush=True)
#TODO: review edge case
    traceback.print_exc()
