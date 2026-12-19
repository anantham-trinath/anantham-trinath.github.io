---
tags: [python, pytorch, gpt, hands-on, safetensors]
date: 2026-12-19
---
# Build a Tiny GPT in Python

**Description:** Write, train, save and run a complete GPT in one Python file of under 200 lines. It learns to answer "the capital of india is" with "new delhi." in about 20 seconds on a laptop.

So far we have drawn GPT as boxes and arrows. In this lecture you **build one yourself**. It's tiny (105 thousand parameters instead of 175 billion), but it has every part we studied: tokenizer, embeddings, attention, feed-forward, residual connections, LayerNorm, training loop, sampling and a saved weights file.

By the end you will have run this yourself:

```text
before training: 'the capital of india isyora.dsbemlj'
after training:  'the capital of india is new delhi.\n'
```

---

## What you need

| Thing | Details |
|---|---|
| Python | 3.10 or newer (recent PyTorch versions need it) |
| Libraries | `torch` (PyTorch, does the maths) and `safetensors` (saves the weights file) |
| Hardware | Any laptop. No GPU needed. Training takes about **20 seconds** on a CPU. |

**Download the code:**

- [tiny_gpt.py](/teaching/ai-agentic/code/tiny_gpt.py) — builds, trains and saves the model
- [run_saved.py](/teaching/ai-agentic/code/run_saved.py) — loads the saved files and runs them
- [inspect_model.py](/teaching/ai-agentic/code/inspect_model.py) — opens the weights file with plain Python (see Lecture 8)
- [requirements.txt](/teaching/ai-agentic/code/requirements.txt)

Put all four in one folder, then:

```bash
python3 -m venv venv            # a private Python just for this project
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python tiny_gpt.py
```

> **Tip:** Always use a virtual environment (`venv`) for projects like this. It keeps PyTorch out of your system Python and makes it easy to delete everything later.

---

## The big picture: three scripts, one model folder

![Workflow: tiny_gpt.py trains and saves a tiny-gpt folder with config.json, vocab.json and model.safetensors; run_saved.py loads it and generates text; inspect_model.py reads the raw bytes](/teaching/ai-agentic/images/code-workflow.svg)

1. **`tiny_gpt.py`** builds the model, trains it, and saves three files into `tiny-gpt/`.
2. **`run_saved.py`** loads those files and writes answers. No training, just running (inference, Lecture 7).
3. **`inspect_model.py`** opens `model.safetensors` and shows what is inside. Lecture 8 explains this file in depth.

Now let's walk through `tiny_gpt.py` from top to bottom.

---

## Part 1 — The data

```python
TEXT = """the capital of india is new delhi.
the capital of france is paris.
the capital of japan is tokyo.
the capital of italy is rome.
the capital of egypt is cairo.
the capital of spain is madrid.
the capital of kenya is nairobi.
the capital of china is beijing.
"""
```

That is the **entire training set**: 8 sentences, 257 characters. GPT-3 read about 300 billion tokens. Ours fits on a sticky note. That's fine: we only want to see every part working.

> **Real-life example:** think of these 8 lines as 8 flashcards given to a child. Show them often enough and the child can finish any card you start reading. Keep that picture in mind: it explains both what this model gets right and what it gets wrong (Part 8).

## Part 2 — The tokenizer (one token per character)

```python
chars = sorted(set(TEXT))
stoi = {ch: i for i, ch in enumerate(chars)}  # "a" -> 1
itos = {i: ch for ch, i in stoi.items()}      # 1 -> "a"


def encode(s):
    return [stoi[c] for c in s]


def decode(ids):
    return "".join(itos[i] for i in ids)
```

Real GPTs use BPE tokens (Lecture 4). We use the simplest possible tokenizer: **every different character is one token**. The model reads text the way a child learning to read does: letter by letter, never whole words. The text has 24 different characters, so the vocabulary has 24 tokens. This is the real mapping saved to `vocab.json`:

| Token ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Character** | `\n` | space | `.` | `a` | `b` | `c` | `d` | `e` | `f` | `g` | `h` | `i` |

| Token ID | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Character** | `j` | `k` | `l` | `m` | `n` | `o` | `p` | `r` | `s` | `t` | `w` | `y` |

So `encode("india")` gives `[11, 16, 6, 11, 3]`.

> Notice what's missing: `q`, `u`, `v`, `x`, `z` and capital letters never appear in the text, so the model has no token for them. Keep that in mind for later.

## Part 3 — The settings

```python
CONFIG = {
    "vocab_size": len(chars),  # how many different tokens exist
    "block_size": 32,          # context window: max tokens the model can see
    "n_embd": 64,              # numbers per token vector (12,288 in GPT-3)
    "n_head": 4,               # attention heads per layer (96 in GPT-3)
    "n_layer": 2,              # transformer blocks (96 in GPT-3)
}
```

These five numbers decide the **shape** of the model. They are exactly the knobs from Lectures 5 and 6:

| Setting | Meaning | Tiny GPT | GPT-3 |
|---|---|---|---|
| `vocab_size` | Number of different tokens | 24 | 50,257 |
| `block_size` | Context window (tokens it can see) | 32 | 2,048 |
| `n_embd` | Numbers per token vector (row width) | 64 | 12,288 |
| `n_head` | Attention heads per layer | 4 | 96 |
| `n_layer` | Transformer blocks stacked | 2 | 96 |

---

## Part 4 — The model

Every class in the code is one box from the diagrams in earlier lectures:

![Map from tiny_gpt.py classes to the transformer diagram, with tensor shapes for a 23-character prompt](/teaching/ai-agentic/images/code-architecture-map.svg)

### Self-attention (Lecture 5 in code)

```python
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
```

Line by line, this is everything from Lecture 5:

| Code | What it does | Lecture 5 idea |
|---|---|---|
| `nn.Linear(...)` | A learned weight matrix (plus a bias): multiply a row by it | The Wq, Wk, Wv matrices |
| `self.c_attn(x).split(C, dim=2)` | One big matrix makes Q, K and V together (64 → 192), then splits into three 64-wide tables | Making Q, K, V from each row |
| `.view(B, T, self.n_head, ...)` | Cuts each 64-number row into 4 heads of 16 numbers | Multi-head attention |
| `q @ k.transpose(-2, -1)` | Dot product of every query with every key: a T × T score table | Scores = Q · K |
| `/ math.sqrt(k.size(-1))` | Divide by √16 = 4 to keep scores in a healthy range | Scaling by √d |
| `torch.tril(...)` + `masked_fill(..., -inf)` | Sets future positions to −∞ so softmax turns them into 0 | Causal mask |
| `F.softmax(scores, dim=-1)` | Each row becomes weights that add up to 1 | Softmax |
| `weights @ v` | Weighted sum of value rows | Output = weights × V |
| `self.c_proj(out)` | Mixes the 4 heads back together | Output projection Wo |

**What's `B, T, C`?** Training works on many pieces of text at once. `B` is the batch (how many pieces), `T` is the number of tokens in each, and `C` is the numbers per token (64).

### Feed-forward and the block (Lecture 6 in code)

```python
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
```

- **`MLP`** is the feed-forward network: expand 64 → 256, GELU, shrink 256 → 64. It works on each row on its own.
- **`Block.forward`** is the whole of Lecture 6 in two lines: **LayerNorm → sub-layer → add back**, twice. The `x = x + ...` is the residual connection, the "highway".

### The full model

```python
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
```

| Part | Shape of its weights | Job |
|---|---|---|
| `wte` | 24 × 64 | Token embedding table: row 11 is the vector for `i` |
| `wpe` | 32 × 64 | Position embedding table: row 0 is "first position" |
| `blocks` | 2 blocks | The transformer layers |
| `ln_f` | 64 + 64 | Final LayerNorm |
| `lm_head` | 24 × 64 | Turns each 64-number row into 24 scores, one per character |

> GPT-2 reuses `wte` as the output head ("weight tying") to save parameters. We keep them separate to make the code and the saved file easier to read.

### Generating text (Lecture 7 in code)

```python
    @torch.no_grad()
    def generate(self, idx, max_new_tokens):
        for _ in range(max_new_tokens):
            logits = self(idx[:, -self.c["block_size"]:])  # keep only the last block_size tokens
            probs = F.softmax(logits[:, -1, :], dim=-1)    # last row -> probabilities
            next_id = torch.argmax(probs, dim=-1, keepdim=True)  # greedy: pick the most likely
            idx = torch.cat([idx, next_id], dim=1)
        return idx
```

The decode loop from Lecture 7: run the model, take the **last row**, turn it into probabilities, pick the top one (**greedy**), append it, repeat. `@torch.no_grad()` tells PyTorch "we're not training, don't track gradients". That makes it faster.

This is what really happens inside that loop for our prompt. These are real probabilities from the trained model:

![The tiny GPT generating new delhi character by character with real probabilities, and its spread-out guess after the capital of](/teaching/ai-agentic/images/code-generation.svg)

The model is almost 100% sure at every step of "new delhi.", because it has memorised that sentence. The bottom panel shows the one place where it **must** guess: right after "the capital of ", eight countries are possible.

---

## Part 5 — Training (Lecture 4 in code)

### Making examples: input and target, shifted by one

```python
def get_batch(batch_size=32):
    starts = torch.randint(len(data) - CONFIG["block_size"] - 1, (batch_size,))
    x = torch.stack([data[s : s + CONFIG["block_size"]] for s in starts])
    y = torch.stack([data[s + 1 : s + CONFIG["block_size"] + 1] for s in starts])  # shifted by one
    return x, y
```

Pick 32 random starting points in the text. `x` is 32 characters from there, `y` is the **same 32 characters moved one step right**. So at every position the target is "the next character". One window gives 32 training examples at once, just like the input/target shift in Lecture 4.

```text
x:  t h e   c a p i t a l ...
y:  h e   c a p i t a l   ...
```

### The training loop

```python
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
```

This is the 4-step loop from Lecture 4, nearly word for word:

| Step | Code | What happens |
|---|---|---|
| 1. Forward pass | `logits = model(x)` | Predict a score for every possible next character, at every position |
| 2. Loss | `F.cross_entropy(...)` | One number: how wrong were we? (average −ln of the probability given to the right answer) |
| 3. Backward pass | `loss.backward()` | PyTorch works out a gradient for **every one** of the 105,216 parameters |
| 4. Update | `optimizer.step()` | AdamW nudges every parameter a tiny step "downhill" (`lr=3e-3` is the learning rate) |

`optimizer.zero_grad()` clears the old gradients first. Otherwise PyTorch would add the new ones on top of the last step's.

### Saving

```python
def save(model, folder="tiny-gpt"):
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/config.json", "w") as f:
        json.dump(CONFIG, f, indent=2)
    with open(f"{folder}/vocab.json", "w") as f:
        json.dump(stoi, f, indent=2)
    weights = {name: p.detach().contiguous() for name, p in model.state_dict().items()}
    save_file(weights, f"{folder}/model.safetensors")
```

`model.state_dict()` is a dictionary of **every learned table**, by name: `wte.weight`, `blocks.0.attn.c_attn.weight` and so on. `save_file` writes them all into one `.safetensors` file. Lecture 8 opens that file byte by byte.

---

## Part 6 — Run it

```bash
python tiny_gpt.py
```

This is the real output:

```text
vocab size: 24   parameters: 105,216

before training: 'the capital of india isyora.dsbemlj'

step     0   loss 3.255
step   300   loss 0.103
step   600   loss 0.092
step   900   loss 0.088
step  1200   loss 0.090
step  1500   loss 0.093

after training:  'the capital of india is new delhi.\n'
                  'the capital of japan is tokyo.\nthe '

saved tiny-gpt/model.safetensors  (423,328 bytes)
```

> Your numbers may differ slightly on a different computer or PyTorch version, but the shape of the result will be the same.

### How to read it

- **Before training** the weights are random, so the output is random characters: `yora.dsbemlj`.
- **Loss starts at 3.255.** With 24 possible characters, pure guessing gives ln(24) ≈ 3.18. So at step 0 the model knows nothing, exactly as expected.
- **Loss drops fast**, to about 0.20 by step 100, then flattens.
- **After training** it completes both prompts correctly. `generate()` has no stop rule and always writes 12 characters, so for the Japan prompt it keeps going past the full stop (`\nthe `): in its training text, a new sentence always follows.

![Real training loss curve of the tiny GPT falling from 3.25 to about 0.09 over 1,500 steps](/teaching/ai-agentic/images/code-loss-curve.svg)

**Why doesn't the loss reach 0?** Look at the moment after "the capital of ". Eight different countries can come next, and nothing in the text says which. Even a perfect model has to spread its bet (see the bottom panel of the generation diagram). That unavoidable uncertainty keeps the average loss around 0.09. It's not a bug: the model has learned everything that **can** be learned from this text.

### The three saved files

```text
tiny-gpt/
├── config.json          89 bytes   the model's shape (the 5 settings)
├── vocab.json          257 bytes   the tokenizer (character → ID)
└── model.safetensors   423,328 bytes   all 105,216 learned numbers
```

Quick check: 105,216 numbers × 4 bytes each (32-bit floats) = 420,864 bytes. The other 2,464 bytes are the header: an 8-byte length, then 2,456 bytes of text listing every table's name, shape and position. Lecture 8 shows that header.

---

## Part 7 — Running the saved model (no training)

```python
folder = "tiny-gpt"
config = json.load(open(f"{folder}/config.json"))     # 1. the shape of the model
stoi = json.load(open(f"{folder}/vocab.json"))        # 2. the tokenizer
itos = {i: ch for ch, i in stoi.items()}
weights = load_file(f"{folder}/model.safetensors")    # 3. the learned numbers

model = TinyGPT(config)              # empty model with random numbers
model.load_state_dict(weights)       # pour the saved numbers in
model.eval()
```

This is what **running a model** means, for our tiny GPT and for Llama or Mistral alike:

| Piece | Our file | What it gives |
|---|---|---|
| Model code | `TinyGPT` class | The recipe: which boxes, in which order |
| Config | `config.json` | The sizes: how many layers, how wide |
| Tokenizer | `vocab.json` | Text ↔ token IDs |
| Weights | `model.safetensors` | The learned numbers that make it smart |

Without the weights, the code is an empty brain. Without the code, the weights are just a big list of numbers. You need both.

> **Real-life example:** `config.json` is the **blueprint** of a house (how many floors, how big each room). The model code is the **builder** who knows how to build any house from a blueprint. The weights file is all the **furniture**, placed exactly where training put it. And the tokenizer is the **dictionary** that turns your words into the numbers the house understands.

```bash
python run_saved.py "the capital of kenya is"
```

```text
the capital of kenya is nairobi.
th
```

It works, and it starts in under a second, because no training happens.

---

## Part 8 — Be honest about what it learned

Try a country it has never seen:

```bash
python run_saved.py "the capital of germany is"
```

```text
the capital of germany is paris.
the 
```

Wrong, but very confident. The model **memorised** 8 sentences. It never learned what a "capital" is. It saw "the capital of …" followed by one of 8 city names, and "paris." is the closest pattern it knows. This is a tiny version of a **hallucination**: fluent, confident and false.

Remember the child with 8 flashcards? Ask that child "what is the capital of Germany?" and they won't say "I don't know". They will confidently say an answer from one of the cards, because finishing a card is the only thing they ever practised. The child learned the cards, not geography.

And a country whose name uses a letter it has never seen:

```bash
python run_saved.py "the capital of usa is"
```

```text
KeyError: 'u'
```

There is no token for `u`, so the tokenizer can't even read the prompt. Real tokenizers avoid this by falling back to single bytes, so any text can be encoded.

> Real models don't just memorise. Trained on trillions of tokens from millions of documents, they are pushed to learn **general patterns** (grammar, facts, reasoning steps) because memorising everything is impossible. Same code idea, vastly more data and parameters.

---

## Try it yourself

**1. Make it bigger, and watch the parameters and file size.** Change `n_layer` or `n_embd` in `CONFIG` and rerun. These numbers come from the real code:

| n_layer | n_embd | Parameters | File size (32-bit) |
|---|---|---|---|
| 2 | 64 | 105,216 | 0.42 MB (ours) |
| 4 | 64 | 205,184 | 0.82 MB |
| 2 | 128 | 407,040 | 1.6 MB |
| 6 | 256 | 4,759,552 | 19 MB |

Doubling the layers roughly doubles the size. Doubling the width roughly **quadruples** it, because the weight matrices are width × width.

**2. Add your own sentences** to `TEXT`, for example `the capital of peru is lima.` If you add a new letter (like `u` in "peru"), `vocab_size` changes, so the old `model.safetensors` no longer fits the model's shape. Retrain from scratch.

**3. Sample with temperature instead of greedy.** In `generate()`, replace the four lines inside the `for` loop with these (keep the indentation). This is temperature sampling from Lecture 7, and the snippet was tested on the trained model:

```python
temperature = 0.8
logits = self(idx[:, -self.c["block_size"]:])[:, -1, :]
probs = F.softmax(logits / temperature, dim=-1)
next_id = torch.multinomial(probs, num_samples=1)   # random pick, weighted by probability
idx = torch.cat([idx, next_id], dim=1)
```

Starting from `"the capital of "` it no longer always picks the same country. One run gave `the capital of italy is rome.`, another `the capital of egypt is cairo.` Raise the temperature to 2 and watch the spelling fall apart: real runs at 2.0 gave `kenya is ndelhi.` and `egypis is cairo.`

**4. Hit the context limit.** `block_size` is 32, so the model only ever sees the **last 32 characters** (`idx[:, -self.c["block_size"]:]` cuts the rest). Give it a long prompt (using only letters from the vocabulary) and notice that the start is ignored. This is the same "context window" limit that real models have, just 32 instead of 128,000.

---

## Same recipe, very different size

![Size comparison of the tiny GPT, GPT-2 small and GPT-3: parameters on a log scale and a table of layers, width, heads, context, data and file size](/teaching/ai-agentic/images/code-scale.svg)

| | Tiny GPT (ours) | GPT-2 small | GPT-3 |
|---|---|---|---|
| Parameters | 105 thousand | 124 million | 175 billion |
| Layers | 2 | 12 | 96 |
| Numbers per token | 64 | 768 | 12,288 |
| Attention heads | 4 | 12 | 96 |
| Context window | 32 | 1,024 | 2,048 |
| Vocabulary | 24 characters | 50,257 BPE tokens | 50,257 BPE tokens |
| Training text | 257 characters | ~40 GB of web text | ~300 billion tokens |
| Training time | ~20 s on a laptop | days on many GPUs | weeks on thousands of GPUs |
| Weights file (32-bit) | 0.42 MB | ≈ 0.5 GB | ≈ 700 GB |

The **code structure is the same**. GPT-2's real code has the same pieces with the same names: `wte`, `wpe`, `ln_1`, `attn.c_attn`, `mlp.c_fc`, `ln_f`. What changes is the size of the tables, the amount of data, and the engineering needed to train across thousands of GPUs.

---

## Key takeaways

- A complete GPT fits in **one Python file of under 200 lines**. Every class matches a box from Lectures 4–7.
- **`SelfAttention`** = Q, K, V, scores, causal mask, softmax, weighted sum. **`MLP`** = expand, GELU, shrink. **`Block`** = two residual adds with LayerNorm.
- **Training** is the 4-step loop: forward → loss → `loss.backward()` → `optimizer.step()`.
- Loss starts near **ln(vocab size)** (pure guessing) and falls as the model learns. It can't go below the text's real uncertainty.
- A trained model is **code + config + tokenizer + weights file**. Running it needs all four, and no training.
- Our model **memorised**. It confidently answers "paris" for Germany. Real models generalise because they learn from vastly more data.
- Next: we **use** this model like a real product. A chat program in the terminal, a web API that other apps can call, and the same steps with the real GPT-2.
