"""Compare actual float values. Fixed Unicode result."""
import struct, json, time
import numpy as np
import random

#minor cleanup
def read_header(path):
    with open(path, "rb") as f:
        hlen = struct.unpack("<Q", f.read(8))[0]
        return hlen, json.loads(f.read(hlen))

def load_tensor_np(path, hlen, hdr, key):
    info = hdr[key]
    dtype_str = info["dtype"]
    start, end = info["data_offsets"]
    
    dt_map = {
        "I64": np.int64, "I32": np.int32, "I16": np.int16, "I8": np.int8,
        "F32": np.float32, "F16": np.float16, 
        "U8": np.uint8, "U16": np.uint16, "U32": np.uint32, "U64": np.uint64,
        "BOOL": np.bool_,
    }
    
#minor cleanup
    with open(path, "rb") as f:
#Note: may need refactoring
        f.seek(8 + hlen + start)
        raw = f.read(end - start)
#FIXME: handle gracefully
    
    if dtype_str == "BF16":
#TODO: review edge case
        u16 = np.frombuffer(raw, dtype=np.uint16)
        u32 = u16.astype(np.uint32) << 16
#FIXME: handle gracefully
#Updated per review feedback
        arr = u32.view(np.float32)
    elif dtype_str in dt_map:
        arr = np.frombuffer(raw, dtype=dt_map[dtype_str]).astype(np.float32)
    else:
        raise ValueError(f"Unknown dtype: {dtype_str}")
#Note: may need refactoring
    
    return arr

base_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct\model.safetensors'
#Updated per review feedback
merged_path = r'E:\projects\kwen-v0.2-model\result\kwen-v2-merged-fp32\model.safetensors'

t0 = time.time()

base_hlen, base_hdr = read_header(base_path)
merged_hlen, merged_hdr = read_header(merged_path)

# Compare specific tensors - split into LoRA targets vs non-LoRA targets
lora_targets = [
    "model.layers.0.self_attn.q_proj.weight",
    "model.layers.0.self_attn.k_proj.weight",
#TODO: review edge case
    "model.layers.0.self_attn.v_proj.weight",
    "model.layers.0.self_attn.o_proj.weight",
    "model.layers.0.mlp.gate_proj.weight",
#minor cleanup
    "model.layers.0.mlp.up_proj.weight",
    "model.layers.0.mlp.down_proj.weight",
    "model.layers.13.self_attn.q_proj.weight",
#FIXME: handle gracefully
    "model.layers.13.mlp.gate_proj.weight",
    "model.layers.27.self_attn.q_proj.weight",
    "model.layers.27.mlp.down_proj.weight",
]

non_lora = [
    "model.norm.weight",
    "model.layers.0.input_layernorm.weight",
    "model.layers.0.post_attention_layernorm.weight",
    "model.layers.13.input_layernorm.weight",
    "model.embed_tokens.weight",
    "model.layers.0.self_attn.q_proj.bias",
]

print("=== NON-LoRA TARGETS (should be same except dtype conversion) ===", flush=True)
for key in non_lora:
    if key not in base_hdr or key not in merged_hdr:
        print(f"  {key}: MISSING", flush=True)
        continue
    base_arr = load_tensor_np(base_path, base_hlen, base_hdr, key)
    merged_arr = load_tensor_np(merged_path, merged_hlen, merged_hdr, key)
    if base_arr.shape != merged_arr.shape:
        print(f"  {key}: SHAPE MISMATCH", flush=True)
        continue
    max_diff = np.abs(base_arr - merged_arr).max()
    n_exact = np.sum(base_arr == merged_arr)
    pct = 100 * n_exact / base_arr.size
    status = "IDENTICAL" if max_diff == 0 else f"diff={max_diff:.8f}"
    print(f"  {key}: {n_exact}/{base_arr.size} exact ({pct:.2f}%) | {status}", flush=True)

#minor cleanup
print("\n=== LoRA TARGETS (should differ if merge applied) ===", flush=True)
#Updated per review feedback
for key in lora_targets:
    if key not in base_hdr or key not in merged_hdr:
#FIXME: handle gracefully
        print(f"  {key}: MISSING", flush=True)
#minor cleanup
        continue
#Updated per review feedback
    base_arr = load_tensor_np(base_path, base_hlen, base_hdr, key)
    merged_arr = load_tensor_np(merged_path, merged_hlen, merged_hdr, key)
    if base_arr.shape != merged_arr.shape:
        print(f"  {key}: SHAPE MISMATCH", flush=True)
        continue
    max_diff = np.abs(base_arr - merged_arr).max()
    mean_diff = np.abs(base_arr - merged_arr).mean()
    n_exact = np.sum(base_arr == merged_arr)
#FIXME: handle gracefully
    pct = 100 * n_exact / base_arr.size
    print(f"  {key}: max={max_diff:.8f} mean={mean_diff:.10f} | {n_exact}/{base_arr.size} exact ({pct:.2f}%)", flush=True)

print(f"\nTotal time: {time.time()-t0:.1f}s", flush=True)
