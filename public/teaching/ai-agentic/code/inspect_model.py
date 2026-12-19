"""
inspect_model.py — open model.safetensors with plain Python (no AI libraries) and look inside.

A .safetensors file is:
  [8 bytes: header length N] [N bytes: JSON header] [raw numbers, back to back]
Run:   python inspect_model.py
"""
import json
import struct

path = "tiny-gpt/model.safetensors"
with open(path, "rb") as f:
    raw = f.read()

print("first 8 bytes (hex):", raw[:8].hex(" "))
header_len = struct.unpack("<Q", raw[:8])[0]          # little-endian unsigned 64-bit number
print("header length:", header_len, "bytes\n")

header = json.loads(raw[8 : 8 + header_len])
data_start = 8 + header_len

print(f"{'tensor name':34} {'dtype':6} {'shape':12} {'params':>7}")
total = 0
for name, info in header.items():
    if name == "__metadata__":
        continue
    count = 1
    for d in info["shape"]:
        count *= d
    total += count
    print(f"{name:34} {info['dtype']:6} {str(info['shape']):12} {count:7,}")
print(f"{'TOTAL':34} {'':6} {'':12} {total:7,}")

# read the first 4 numbers of the token embedding table straight from the bytes
info = header["wte.weight"]
start = data_start + info["data_offsets"][0]
first4 = struct.unpack("<4f", raw[start : start + 16])  # 4 float32 numbers = 16 bytes
print("\nwte.weight bytes at offset", info["data_offsets"][0], "->", raw[start : start + 16].hex(" "))
print("as float32 numbers:", [round(v, 4) for v in first4])
