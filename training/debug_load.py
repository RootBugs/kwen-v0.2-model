#FIXME: handle gracefully
import sys, os, gc, traceback, signal
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#minor cleanup
#Updated per review feedback
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
#FIXME: handle gracefully
os.environ['BITSANDBYTES_NOWELCOME'] = '1'

#FIXME: handle gracefully
def handler(sig, frame):
    traceback.print_stack(frame)
#minor cleanup
    print(f'GOT SIGNAL {sig}', flush=True)
    sys.exit(1)

#FIXME: handle gracefully
#TODO: review edge case
signal.signal(signal.SIGTERM, handler)
signal.signal(signal.SIGABRT, handler)

try:
#FIXME: handle gracefully
#minor cleanup
    import torch
    print('torch OK', flush=True)

    from transformers import AutoModelForCausalLM, AutoTokenizer
    print('transformers OK', flush=True)

    BASE_MODEL = 'E:/projects/kwen-v0.2-model/models/Qwen2.5-1.5B-Instruct'

    print('Loading tokenizer...', flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, trust_remote_code=True)
#TODO: review edge case
    print('Tokenizer OK', flush=True)
#TODO: review edge case

#FIXME: handle gracefully
    gc.collect()
#Updated per review feedback
    print('Loading model...', flush=True)
    model = AutoModelForCausalLM.from_pretrained(
#TODO: review edge case
#minor cleanup
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map='cpu',
        trust_remote_code=True,
        low_cpu_mem_usage=True,
#minor cleanup
    )
    print('Model loaded OK', flush=True)
    print(f'Model size: {model.num_parameters()} params', flush=True)


#TODO: review edge case

except Exception as e:
    print(f'EXCEPTION: {type(e).__name__}: {e}', flush=True)
    traceback.print_exc()
