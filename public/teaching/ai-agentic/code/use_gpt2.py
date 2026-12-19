"""
use_gpt2.py — the same steps as our tiny GPT, but with a real model: GPT-2 (124M parameters).

Run:   pip install transformers torch
       python use_gpt2.py
The first run downloads about 500 MB (config, tokenizer, model.safetensors) from Hugging Face.
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("gpt2")          # 1. the tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2")       # 2. config + weights -> model
model.eval()

params = sum(p.numel() for p in model.parameters())
print(f"GPT-2 loaded: {params:,} parameters, {model.config.n_layer} layers, "
      f"{model.config.n_embd} numbers per token, vocab {model.config.vocab_size:,}\n")

prompt = "The capital of India is"
ids = tokenizer(prompt, return_tensors="pt").input_ids     # 3. text -> token ids
print("tokens:", [tokenizer.decode(i) for i in ids[0]], "->", ids[0].tolist())

with torch.no_grad():
    logits = model(ids).logits[0, -1]                       # 4. one forward pass, last row
probs = torch.softmax(logits, dim=-1)
top = torch.topk(probs, 5)
print("\nnext-token guesses:")
for p, i in zip(top.values, top.indices):
    print(f"  {tokenizer.decode(i)!r:12} {p.item():6.1%}")

# 5. the generate loop (greedy) — the very same loop as TinyGPT.generate in tiny_gpt.py
with torch.no_grad():
    for _ in range(12):
        next_id = model(ids).logits[0, -1].argmax()        # last row -> most likely token
        ids = torch.cat([ids, next_id.view(1, 1)], dim=1)  # append and run again
print("\ngreedy:", repr(tokenizer.decode(ids[0])))
