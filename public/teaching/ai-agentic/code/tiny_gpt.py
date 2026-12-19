"""
tiny_gpt.py — a complete (but tiny) GPT you can train on a laptop in about a minute.

Same parts as GPT-2/GPT-3, just much smaller:
  token embedding + position embedding -> N transformer blocks -> final LayerNorm -> output head

Run:   python tiny_gpt.py
Makes: tiny-gpt/config.json, tiny-gpt/vocab.json, tiny-gpt/model.safetensors
"""
import json
import math
import os

import torch
import torch.nn as nn
import torch.nn.functional as F
from safetensors.torch import save_file

torch.manual_seed(42)

# ---------------------------------------------------------------- 1. data
TEXT = """the capital of india is new delhi.
the capital of france is paris.
the capital of japan is tokyo.
the capital of italy is rome.
the capital of egypt is cairo.
the capital of spain is madrid.
the capital of kenya is nairobi.
the capital of china is beijing.
"""

# ---------------------------------------------------------------- 2. tokenizer (one token per character)
chars = sorted(set(TEXT))
stoi = {ch: i for i, ch in enumerate(chars)}  # "a" -> 1
itos = {i: ch for ch, i in stoi.items()}      # 1 -> "a"


def encode(s):
    return [stoi[c] for c in s]


def decode(ids):
    return "".join(itos[i] for i in ids)


data = torch.tensor(encode(TEXT), dtype=torch.long)

# ---------------------------------------------------------------- 3. model settings
CONFIG = {
    "vocab_size": len(chars),  # how many different tokens exist
    "block_size": 32,          # context window: max tokens the model can see
    "n_embd": 64,              # numbers per token vector (12,288 in GPT-3)
    "n_head": 4,               # attention heads per layer (96 in GPT-3)
    "n_layer": 2,              # transformer blocks (96 in GPT-3)
}


# ---------------------------------------------------------------- 4. the model
class SelfAttention(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.n_head = c["n_head"]
        self.c_attn = nn.Linear(c["n_embd"], 3 * c["n_embd"])  # makes Q, K, V in one go
        self.c_proj = nn.Linear(c["n_embd"], c["n_embd"])      # mixes the heads back together

    def forward(self, x):
        B, T, C = x.shape                                       # batch, tokens, numbers per token
        q, k, v = self.c_attn(x).split(C, dim=2)
        # split each into heads: (B, heads, T, head_size)
        q, k, v = (t.view(B, T, self.n_head, C // self.n_head).transpose(1, 2) for t in (q, k, v))
        scores = q @ k.transpose(-2, -1) / math.sqrt(k.size(-1))        # how well each pair matches
        mask = torch.tril(torch.ones(T, T, dtype=torch.bool))           # causal mask: no peeking ahead
        scores = scores.masked_fill(~mask, float("-inf"))
        weights = F.softmax(scores, dim=-1)                             # each row adds up to 1
        out = (weights @ v).transpose(1, 2).reshape(B, T, C)            # weighted sum of values
        return self.c_proj(out)


class MLP(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.c_fc = nn.Linear(c["n_embd"], 4 * c["n_embd"])    # expand 4x
        self.c_proj = nn.Linear(4 * c["n_embd"], c["n_embd"])  # shrink back

    def forward(self, x):
        return self.c_proj(F.gelu(self.c_fc(x)))


class Block(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.ln_1 = nn.LayerNorm(c["n_embd"])
        self.attn = SelfAttention(c)
        self.ln_2 = nn.LayerNorm(c["n_embd"])
        self.mlp = MLP(c)

    def forward(self, x):
        x = x + self.attn(self.ln_1(x))  # tokens talk to each other
        x = x + self.mlp(self.ln_2(x))   # each token thinks on its own
        return x


class TinyGPT(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.c = c
        self.wte = nn.Embedding(c["vocab_size"], c["n_embd"])  # token embedding table
        self.wpe = nn.Embedding(c["block_size"], c["n_embd"])  # position embedding table
        self.blocks = nn.ModuleList(Block(c) for _ in range(c["n_layer"]))
        self.ln_f = nn.LayerNorm(c["n_embd"])
        self.lm_head = nn.Linear(c["n_embd"], c["vocab_size"], bias=False)  # vector -> score per token

    def forward(self, idx):
        T = idx.size(1)
        x = self.wte(idx) + self.wpe(torch.arange(T))  # table of vectors, one row per token
        for block in self.blocks:
            x = block(x)
        return self.lm_head(self.ln_f(x))              # logits: a score for every possible next token

    @torch.no_grad()
    def generate(self, idx, max_new_tokens):
        for _ in range(max_new_tokens):
            logits = self(idx[:, -self.c["block_size"]:])  # keep only the last block_size tokens
            probs = F.softmax(logits[:, -1, :], dim=-1)    # last row -> probabilities
            next_id = torch.argmax(probs, dim=-1, keepdim=True)  # greedy: pick the most likely
            idx = torch.cat([idx, next_id], dim=1)
        return idx


# ---------------------------------------------------------------- 5. training
def get_batch(batch_size=32):
    starts = torch.randint(len(data) - CONFIG["block_size"] - 1, (batch_size,))
    x = torch.stack([data[s : s + CONFIG["block_size"]] for s in starts])
    y = torch.stack([data[s + 1 : s + CONFIG["block_size"] + 1] for s in starts])  # shifted by one
    return x, y


def train(model, steps=1500):
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)
    for step in range(steps + 1):
        x, y = get_batch()
        logits = model(x)                                                   # 1. forward pass
        loss = F.cross_entropy(logits.view(-1, logits.size(-1)), y.view(-1))  # 2. loss
        optimizer.zero_grad()
        loss.backward()                                                     # 3. backward pass
        optimizer.step()                                                    # 4. update weights
        if step % 300 == 0:
            print(f"step {step:5d}   loss {loss.item():.3f}")


def complete(model, prompt, n=12):
    idx = torch.tensor([encode(prompt)])
    return decode(model.generate(idx, n)[0].tolist())


# ---------------------------------------------------------------- 6. save
def save(model, folder="tiny-gpt"):
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/config.json", "w") as f:
        json.dump(CONFIG, f, indent=2)
    with open(f"{folder}/vocab.json", "w") as f:
        json.dump(stoi, f, indent=2)
    weights = {name: p.detach().contiguous() for name, p in model.state_dict().items()}
    save_file(weights, f"{folder}/model.safetensors")


if __name__ == "__main__":
    model = TinyGPT(CONFIG)
    total = sum(p.numel() for p in model.parameters())
    print(f"vocab size: {CONFIG['vocab_size']}   parameters: {total:,}")

    print("\nbefore training:", repr(complete(model, "the capital of india is")))
    print()
    train(model)
    print("\nafter training: ", repr(complete(model, "the capital of india is")))
    print("                 ", repr(complete(model, "the capital of japan is")))

    save(model)
    size = os.path.getsize("tiny-gpt/model.safetensors")
    print(f"\nsaved tiny-gpt/model.safetensors  ({size:,} bytes)")
