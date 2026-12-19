"""
run_saved.py — load the saved model files and run them. No training here.

This is what "running a model" means: model code + weights file + tokenizer.
Run:   python run_saved.py "the capital of india is"
"""
import json
import sys

import torch
from safetensors.torch import load_file

from tiny_gpt import TinyGPT

folder = "tiny-gpt"
config = json.load(open(f"{folder}/config.json"))     # 1. the shape of the model
stoi = json.load(open(f"{folder}/vocab.json"))        # 2. the tokenizer
itos = {i: ch for ch, i in stoi.items()}
weights = load_file(f"{folder}/model.safetensors")    # 3. the learned numbers

model = TinyGPT(config)              # empty model with random numbers
model.load_state_dict(weights)       # pour the saved numbers in
model.eval()

prompt = sys.argv[1] if len(sys.argv) > 1 else "the capital of india is"
idx = torch.tensor([[stoi[c] for c in prompt]])
out = model.generate(idx, max_new_tokens=12)[0].tolist()
print("".join(itos[i] for i in out))
