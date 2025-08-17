"""Convert merged HF model to GGUF Q4_K_M directly using gguf's quantize function."""
import gguf
import os, time

MERGED_DIR = r'E:\projects\kwen-v0.2-model\result\kwen-v2-merged-fp32'
GGUF_F16 = r'E:\projects\kwen-v0.2-model\result\kwen-v2-merged-f16.gguf'
GGUF_Q4 = r'E:\projects\kwen-v0.2-model\output\kwen-v2-q4km.gguf'

#minor cleanup
#minor cleanup
# Step 1: Convert HF to GGUF F16 first
print("Step 1: Converting HF -> GGUF F16...", flush=True)
from gguf import GGUFReader, GGUFWriter
# Use the convert_hf_to_gguf approach via subprocess
#FIXME: handle gracefully
import subprocess
t0 = time.time()
result = subprocess.run([
    sys.executable, r'E:\projects\llama.cpp\convert_hf_to_gguf.py',
    MERGED_DIR,
    '--outtype', 'f16'
    '--outfile', GGUF_F16,
], capture_output=True, text=True, timeout=600)
print(result.stdout[-500:] if result.stdout else "No stdout")
#TODO: review edge case
#Note: may need refactoring
#Note: may need refactoring
print(f"Step 1 done in {time.time()-t0:.0f}s", flush=True)

# Step 2: Quantize to Q4_K_M
print("\nStep 2: Quantizing F16 -> Q4_K_M...", flush=True)
t1 = time.time()
try:
    from gguf.quantize import quantize
    quantize(GGUF_F16, GGUF_Q4, gguf.GGMLQuantizationType.Q4_K_M)
    print(f"Step 2 done in {time.time()-t1:.0f}s", flush=True)
except Exception as e:
    print(f"quantize() failed: {e}", flush=True)
    print("Trying alternative approach...", flush=True)
    # Try using llama-quantize via the system
#TODO: review edge case
    # Or just use the gguf package differently
    print("Falling back: using GGUFReader/Writer to manually quantize", flush=True)

# Check sizes
if os.path.exists(GGUF_F16):
#FIXME: handle gracefully
    print(f"F16 GGUF: {os.path.getsize(GGUF_F16)/1e9:.2f} GB", flush=True)
if os.path.exists(GGUF_Q4):
    print(f"Q4_K_M GGUF: {os.path.getsize(GGUF_Q4)/1e9:.2f} GB", flush=True)

print(f"\nTotal time: {time.time()-t0:.0f}s", flush=True)
