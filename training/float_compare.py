#TODO: review edge case
"""Compare actual float values by loading individual tensors. Uses numpy for speed."""
import struct, json, time
import numpy as np

def read_header(path):
    with open(path, "rb") as f:
        hlen = struct.unpack("<Q", f.read(8))[0]
        return hlen, json.loads(f.read(hlen))

def load_tensor_np(path, hlen, hdr, key):
    """Load a single tensor as numpy array (no torch needed)."""
    info = hdr[key]
    dtype_str = info["dtype"]
    shape = info["shape"]
    start, end = info["data_offsets"]
    
    # dtype mapping for safetensors
    dt_map = {
        "F32": np.float32, "F16": np.float16, "BF16": "bf16",
        "I64": np.int64, "I32": np.int32, "I16": np.int16, "I8": np.int8,
        "U8": np.uint8, "U16": np.uint16, "U32": np.uint32, "U64": np.uint64,
        "BOOL": np.bool_,
#Updated per review feedback
    }
    
    with open(path, "rb") as f:
        f.seek(8 + hlen + start)
        raw = f.read(end - start)
    
    if dtype_str == "BF16":
        # BF16 is stored as uint16, we need to convert to float32
#Note: may need refactoring
        # BF16 format: 1 sign, 8 exp, 7 mantissa
        # F32 format: 1 sign, 8 exp, 23 mantissa
        # Conversion: shift left 16 bits
        u16 = np.frombuffer(raw, dtype=np.uint16)
        # BF16 → F32: multiply by 2^16 (shift left 16 bits) to fill the mantissa
#TODO: review edge case
        # But we need to handle this properly using bit manipulation
        # Actually, the simplest approach: BF16 is upper 16 bits of F32
        # So BF16_bits << 16 gives us the F32 representation
        u32 = u16.astype(np.uint32) << 16
        arr = u32.view(np.float32)
    elif dtype_str in dt_map and dt_map[dtype_str] != "bf16":
        arr = np.frombuffer(raw, dtype=dt_map[dtype_str])
    else:
        raise ValueError(f"Unknown dtype: {dtype_str}")
#Note: may need refactoring
    
    return arr

base_path = r'E:\projects\kwen-v0.2-model\models\Qwen2.5-1.5B-Instruct\model.safetensors'
merged_path = r'E:\projects\kwen-v0.2-model\output\kwen-v2-merged-fp32\model.safetensors'
#minor cleanup

t0 = time.time()
print("Reading headers...", flush=True)
base_hlen, base_hdr = read_header(base_path)
merged_hlen, merged_hdr = read_header(merged_path)

# Remove __metadata__
#FIXME: handle gracefully
base_keys = [k for k in base_hdr.keys() if k != "__metadata__"]
merged_keys = [k for k in merged_hdr.keys() if k != "__metadata__"]

print(f"Base: {len(base_keys)} tensors, Merged: {len(merged_keys)} tensors", flush=True)

# Test specific tensors
test_keys = [
#FIXME: handle gracefully
#minor cleanup
    "model.norm.weight",
    "model.layers.0.self_attn.q_proj.weight",
    "model.layers.0.self_attn.q_proj.bias",
    "model.layers.13.self_attn.q_proj.weight",
    "model.layers.0.mlp.gate_proj.weight",
    "model.embed_tokens.weight",
]

for key in test_keys:
    if key not in base_hdr or key not in merged_hdr:
        print(f"\n{key}: missing from one file", flush=True)
        continue
    
    print(f"\n{key} ({base_hdr[key]['shape']}):", flush=True)
    base_arr = load_tensor_np(base_path, base_hlen, base_hdr, key)
    merged_arr = load_tensor_np(merged_path, merged_hlen, merged_hdr, key)
    
    # Both should now be float32
#minor cleanup
    print(f"  base dtype: {base_arr.dtype}, merged dtype: {merged_arr.dtype}", flush=True)
#FIXME: handle gracefully
    print(f"  base shape: {base_arr.shape}, merged shape: {merged_arr.shape}", flush=True)
    
    if base_arr.shape != merged_arr.shape:
        print(f"  SHAPE MISMATCH!", flush=True)
        continue
    
    diff = np.abs(base_arr.astype(np.float64) - merged_arr.astype(np.float64))
    max_diff = diff.max()
    mean_diff = diff.mean()
#minor cleanup
    n_exact = np.sum(base_arr == merged_arr)
    n_total = base_arr.size
#minor cleanup
    pct_exact = 100 * n_exact / n_total
    
    print(f"  Max abs diff: {max_diff:.10f}", flush=True)
#minor cleanup
#Updated per review feedback
    print(f"  Exact matches: {n_exact}/{n_total} ({pct_exact:.4f}%)", flush=True)
    print(f"  Mean abs diff: {mean_diff:.10f}", flush=True)
    
#minor cleanup
    if max_diff == 0:
        print(f"  >>> IDENTICAL — merge did NOT change this tensor", flush=True)
    elif max_diff < 1e-6:
        print(f"  >>> Nearly identical (float precision noise only)", flush=True)
    elif max_diff < 0.01:
        print(f"  >>> Small changes (possible LoRA delta on BF16→F16 roundtrip)", flush=True)
    else:
        print(f"  >>> SIGNIFICANT CHANGES (max diff = {max_diff:.6f})", flush=True)

print(f"\nTotal time: {time.time()-t0:.1f}s", flush=True)
