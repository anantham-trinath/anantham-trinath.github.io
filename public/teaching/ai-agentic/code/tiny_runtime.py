"""
tiny_runtime.py — shared helpers to load the saved tiny GPT and generate text with sampling.

Used by chat_cli.py and serve_api.py, so both behave the same way.
"""
import json

import torch
import torch.nn.functional as F
from safetensors.torch import load_file

from tiny_gpt import TinyGPT

STOP_CHAR = "\n"  # our "end token": one sentence per line in the training text


class TinyModel:
    """A loaded tiny GPT: model + tokenizer, ready to generate."""

    def __init__(self, folder="tiny-gpt"):
        self.config = json.load(open(f"{folder}/config.json"))
        self.stoi = json.load(open(f"{folder}/vocab.json"))
        self.itos = {i: ch for ch, i in self.stoi.items()}
        self.model = TinyGPT(self.config)
        self.model.load_state_dict(load_file(f"{folder}/model.safetensors"))
        self.model.eval()

    def unknown_chars(self, text):
        """Characters the tokenizer has never seen (the model cannot read them)."""
        return sorted({c for c in text if c not in self.stoi})

    @torch.no_grad()
    def stream(self, prompt, max_tokens=40, temperature=0.8, top_k=5):
        """Yield one generated character at a time; stop at the end token or max_tokens."""
        ids = [self.stoi[c] for c in prompt]
        block = self.config["block_size"]
        for _ in range(max_tokens):
            logits = self.model(torch.tensor([ids[-block:]]))[0, -1]   # last row: one score per token
            next_id = pick(logits, temperature, top_k)
            ch = self.itos[next_id]
            if ch == STOP_CHAR:
                return
            ids.append(next_id)
            yield ch


def pick(logits, temperature, top_k):
    """Turn scores into one token id: greedy when temperature is 0, otherwise sample."""
    if temperature == 0:
        return int(torch.argmax(logits))
    if top_k:
        cutoff = torch.topk(logits, min(top_k, logits.numel())).values[-1]
        logits = logits.masked_fill(logits < cutoff, float("-inf"))      # drop all but the top k
    probs = F.softmax(logits / temperature, dim=-1)
    return int(torch.multinomial(probs, 1))
