---
tags: [model-files, safetensors, parameters, quantization, weights]
date: 2026-12-19
---
# What's Inside a Model File

**Description:** What you actually download when you get a model: config, tokenizer and a binary weights file. How the numbers are stored, what "7B parameters" means, and why the same model can be 28 GB or 3.5 GB.

People say "I downloaded Llama" or "GPT-3 has 175 billion parameters". But what is that, physically? Is it a program? A database? This lecture opens a real model file, byte by byte, and shows that a model is surprisingly simple: **a big list of numbers with names**.

> **In one line:** a parameter is like a **tiny knob**. Training spends weeks turning billions of knobs to the right positions. The model file simply records where every knob ended up.

We use two examples side by side:

- **Our tiny GPT**: the model you will build and train yourself in Lecture 9. It has 105,216 parameters and its weights file is 423,328 bytes. Every number in this lecture about it is real.
- **Real models** like GPT-2, a 7B model and GPT-3, to show the same ideas at full scale.

---

## What you actually download

On a site like Hugging Face, a model is a **folder of ordinary files**:

![A model download is a folder with config, tokenizer and weights files, shown for a 7B model and for our tiny GPT](/teaching/ai-agentic/images/file-folder.svg)

| File | What it holds | Analogy |
|---|---|---|
| `config.json` | The *shape* of the model: number of layers, heads, vector size, vocabulary size | The blueprint |
| `generation_config.json` | Default settings for writing text (temperature, max tokens, end token) | Factory settings |
| `tokenizer.json`, `tokenizer_config.json` | The token dictionary, and the chat template | The dictionary |
| `model.safetensors` | **The learned numbers (weights)** | The brain |
| `model-00001-of-00002.safetensors` … | The same weights split into parts ("shards") when the file is huge | Volumes of an encyclopedia |
| `model.safetensors.index.json` | Which tensor lives in which shard | The index page |

Our tiny GPT has the same three kinds of file, just tiny:

```text
tiny-gpt/
├── config.json         89 bytes      {"vocab_size": 24, "block_size": 32, "n_embd": 64, "n_head": 4, "n_layer": 2}  (shown on one line)
├── vocab.json         257 bytes      {"\n": 0, " ": 1, ".": 2, "a": 3, "b": 4, ... "y": 23}
└── model.safetensors  423,328 bytes  all 105,216 learned numbers
```

> More than 99% of a model's size is the weights file. The config and tokenizer are tiny.

---

## There is no .exe

A model file **does not run by itself**. It contains no instructions, only numbers. To get text out you need three things:

1. **The weights**: the numbers (`model.safetensors`)
2. **The architecture code**: the recipe that says what to do with the numbers (embedding lookup → transformer blocks → output). In our case that is the `TinyGPT` class in Python.
3. **The tokenizer**: to turn your text into token IDs and back

An **inference engine** puts them together: PyTorch with Hugging Face Transformers, llama.cpp, Ollama, vLLM and others.

![Weights file, model code and tokenizer go into an inference engine, which produces text](/teaching/ai-agentic/images/file-no-exe.svg)

> **Analogy:** think of `song.mp3`. It is just data. You need a music player to hear it. A model file is the same: data that needs an inference engine to "play" it. And just as one MP3 plays in VLC, Spotify or your phone, one model file can run in many different engines.

The numbers are the model. The program is just the player.

---

## Inside a .safetensors file, byte by byte

`.safetensors` is the most common format today. Its design is deliberately simple. It has **three parts, one after another**:

```text
[ 8 bytes: header size ] [ JSON header: the table of contents ] [ raw numbers, back to back ]
```

> **Analogy:** it is like a textbook. The first page tells you how long the contents section is. The **contents page** lists every chapter and the page it starts on. Then come the chapters themselves. To read one chapter, you check the contents and jump straight to its page, without reading the whole book.

Here is our real tiny GPT file:

![Layout of a safetensors file: 8-byte header size, JSON header, then raw float32 numbers, using real bytes from the tiny GPT](/teaching/ai-agentic/images/file-safetensors-layout.svg)

### Part 1: the header size (8 bytes)

The first 8 bytes of our file are:

```text
98 09 00 00 00 00 00 00
```

This is one number stored **little-endian**, which means the smallest byte comes first. Read it backwards: `00 … 09 98` = `0x0998` = **2,456**. So the next 2,456 bytes are the header.

(Little-endian is like writing a date as day-month-year instead of year-month-day: the same information, just with the smallest part first.)

### Part 2: the JSON header (the table of contents)

The header is plain JSON text. You could open it in any text editor. For every tensor (a named table of numbers) it gives its name and three facts:

```json
{
  "blocks.0.attn.c_attn.bias":   {"dtype": "F32", "shape": [192],     "data_offsets": [0, 768]},
  "blocks.0.attn.c_attn.weight": {"dtype": "F32", "shape": [192, 64], "data_offsets": [768, 49920]},
  ...
  "wte.weight":                  {"dtype": "F32", "shape": [24, 64],  "data_offsets": [414720, 420864]}
}
```

| Field | Meaning | Example |
|---|---|---|
| name | Which part of the model this is | `wte.weight` = token embedding table |
| `dtype` | The type of each number | `F32` = 32-bit float, 4 bytes each |
| `shape` | Rows × columns | `[24, 64]` = 24 tokens × 64 numbers |
| `data_offsets` | Where its bytes start and end, counted from the end of the header | bytes 414,720 to 420,864 |

Check the maths: `[24, 64]` is 1,536 numbers × 4 bytes = 6,144 bytes, and 420,864 − 414,720 = 6,144. ✓

### Part 3: the raw numbers

After the header come **all the numbers, back to back**, with no spaces, names or separators. The header tells you where each tensor's numbers are.

To find the first row of the token embedding table:

```text
start = 8 (size) + 2,456 (header) + 414,720 (offset) = byte 417,184
```

At that byte, every 4 bytes is one **float32** number (also little-endian):

| Bytes in the file | As a float32 number |
|---|---|
| `b2 a5 f4 3f` | 1.9113 |
| `3d 50 d5 3f` | 1.6665 |
| `c9 cc 5b 3f` | 0.8586 |
| `57 dc 01 c0` | −2.0291 |

These are the first 4 of the 64 numbers in the vector for token 0, the newline character. This is the "embedding" from Lecture 3, sitting in a file.

> You can do all of this yourself with plain Python and no AI libraries: [inspect_model.py](/teaching/ai-agentic/code/inspect_model.py) opens the file, prints the header, and decodes these exact numbers.

```python
header_len = struct.unpack("<Q", raw[:8])[0]       # "<Q" = little-endian 8-byte integer -> 2456
header = json.loads(raw[8 : 8 + header_len])       # the table of contents
first4 = struct.unpack("<4f", raw[start : start + 16])  # 4 float32 numbers = 16 bytes
```

---

## Every tensor name is a part of the architecture

The names in the header are not random. Each one points to an exact part of the model you met in Lectures 5 and 6. Our tiny GPT has **29 tensors**:

![The 29 tensors in the tiny GPT file grouped into embeddings, two transformer blocks and output, with the attention matrix split into Wq, Wk and Wv](/teaching/ai-agentic/images/file-tensor-map.svg)

### Embedding weights: where words become vectors

| Tensor | Shape | What it is |
|---|---|---|
| `wte.weight` | [24, 64] | **Token embedding table.** One row per token in the vocabulary. Row 0 is the newline, row 3 is "a", … row 23 is "y". |
| `wpe.weight` | [32, 64] | **Position embedding table.** One row per position (slot 0 to 31, our context window). |

Looking up a token is just **"go to row N"**. For the letter "a" (token 3), the model reads row 3 of `wte.weight`: 64 numbers, 256 bytes, at a known offset in the file. Then it adds the row of `wpe.weight` for that position.

### Attention weights: stored per block

| Tensor | Shape | What it is |
|---|---|---|
| `blocks.0.attn.c_attn.weight` | [192, 64] | **Wq, Wk and Wv stacked into one matrix**: rows 0–63 make Q, rows 64–127 make K, rows 128–191 make V |
| `blocks.0.attn.c_attn.bias` | [192] | A small extra number added to each of the 192 outputs |
| `blocks.0.attn.c_proj.weight` | [64, 64] | **Wo**: mixes the heads back together after attention |

Why one matrix instead of three? One big multiplication is faster on a GPU than three small ones. The model splits the result into Q, K and V right after.

Where are the **4 heads**? They are not stored separately. Each head is just a slice of 16 columns (64 ÷ 4) of Q, K and V. The split happens in the code, not the file.

### LayerNorm weights

| Tensor | Shape | What it is |
|---|---|---|
| `ln_1.weight`, `ln_1.bias` | [64] each | γ (scale) and β (shift) from Lecture 6, one pair per LayerNorm |

### Feed-forward weights

| Tensor | Shape | What it is |
|---|---|---|
| `mlp.c_fc.weight` | [256, 64] | Expand 64 → 256 (4×) |
| `mlp.c_proj.weight` | [64, 256] | Shrink 256 → 64 |

### Output weights

| Tensor | Shape | What it is |
|---|---|---|
| `ln_f.weight`, `ln_f.bias` | [64] each | The final LayerNorm |
| `lm_head.weight` | [24, 64] | Turns the last row's vector into **one score per token** (24 scores) |

Two details worth knowing:

- **Shapes are [out, in].** PyTorch's `Linear` layer stores one row per *output* number. So `mlp.c_fc.weight` is [256, 64]: 256 outputs, each made from 64 inputs.
- **Tied weights.** `lm_head.weight` has the same shape as `wte.weight`. GPT-2 actually **reuses** the token table as the output layer ("weight tying") to save numbers. We kept them separate in our tiny model to make the file easier to read.

---

## The same thing at real scale: GPT-2 small

GPT-2 small (124M) has exactly the same structure. The vectors are wider (768 numbers instead of 64), there are 12 blocks instead of 2, and the names are slightly different (`h.0` instead of `blocks.0`):

| Tensor | Shape | Numbers |
|---|---|---|
| `wte.weight` | [50257, 768] | 38,597,376 |
| `wpe.weight` | [1024, 768] | 786,432 |
| `h.0.ln_1.weight` / `.bias` | [768] | 1,536 |
| `h.0.attn.c_attn.weight` | [768, 2304] | 1,769,472 |
| `h.0.attn.c_proj.weight` | [768, 768] | 589,824 |
| `h.0.ln_2.weight` / `.bias` | [768] | 1,536 |
| `h.0.mlp.c_fc.weight` | [768, 3072] | 2,359,296 |
| `h.0.mlp.c_proj.weight` | [3072, 768] | 2,359,296 |
| … `h.1` to `h.11`: the same, 11 more times | | |
| `ln_f.weight` / `.bias` | [768] | 1,536 |

GPT-2's shapes look "flipped" ([768, 2304] instead of [2304, 768]). Its original code used a `Conv1D` layer that stores weights as **[in, out]**. Same numbers, different order. The architecture code just has to know which way round they are.

![GPT-2 small's 124 million parameters split into embeddings, attention, feed-forward and LayerNorm, and a log-scale size comparison from the tiny GPT to a trillion-parameter model](/teaching/ai-agentic/images/file-gpt2-params.svg)

Add everything up (including biases) and you get **124,439,808** numbers. That is the "124M" in GPT-2 small's name. There is no separate `lm_head` because it reuses `wte`.

At 4 bytes each, that is about 498 MB. The real GPT-2 `model.safetensors` (which you download in Lecture 10) is 548 MB, a little bigger. The extra 50 MB is 12 fixed tables named `h.0.attn.bias` to `h.11.attn.bias`, shape [1, 1, 1024, 1024]: the **causal mask** from Lecture 5, saved once per layer. They are stored in the file but never learned, so they are not counted as parameters.

---

## Why "7B", "70B", "1 trillion parameters"?

A **parameter** is simply **one learned number**. The parameter count is the total of all numbers in all tensors in the file:

```text
our tiny GPT:  3,584 (embeddings) + 2 × 49,984 (blocks) + 1,664 (output) = 105,216
```

There is a handy rule of thumb for GPT-style models:

```text
parameters ≈ 12 × d² × n_layer  +  vocab × d
             (all the blocks)       (embedding table)
```

where `d` is the vector size. Each block has about 4·d² numbers in attention and 8·d² in the feed-forward network.

| Model | d | Layers | Parameters |
|---|---|---|---|
| Our tiny GPT | 64 | 2 | 105 thousand |
| GPT-2 small | 768 | 12 | 124 million |
| GPT-3 | 12,288 | 96 | 175 billion |

So "a 7B model" means its files hold about **7,000,000,000 numbers**. More parameters means more room to store patterns and knowledge. It also means more memory and more maths for every token.

> **To feel the scale:** if you wrote one parameter per second, our tiny GPT would take about 29 hours. GPT-2 small would take about 4 years. A 7B model would take about 222 years.

**What about "trillion-parameter" models?** Many very large models use **Mixture of Experts (MoE)**. Instead of one feed-forward network per block, they have many "expert" feed-forward networks, and a small router picks just a few of them for each token. The file holds *all* the experts, so the total can reach a trillion. But each token only uses a fraction of them. For example, Mixtral 8x7B has about 47B parameters in total but uses only about 13B per token. So always ask: **total parameters, or active parameters?**

> **Analogy:** a hospital with 100 specialist doctors. The hospital *employs* all 100 (total parameters), but each patient sees only the 2 specialists the receptionist sends them to (active parameters).

---

## Precision: why the same model can be 28 GB or 3.5 GB

Every number is stored in some number of bytes. File size is simple multiplication:

```text
file size ≈ number of parameters × bytes per number
```

![File size of a 7 billion parameter model at fp32, fp16, int8 and 4-bit precision](/teaching/ai-agentic/images/file-precision.svg)

| Format | Bytes per number | 7B model | Our tiny GPT | Typical use |
|---|---|---|---|---|
| fp32 (32-bit float) | 4 | 28 GB | 411 KB | Training, our file |
| fp16 / bf16 (16-bit float) | 2 | 14 GB | 206 KB | The usual download, GPU inference |
| int8 | 1 | 7 GB | 103 KB | Quantized, small quality loss |
| 4-bit | 0.5 | ~3.5–4 GB | 51 KB | Quantized, runs on laptops and phones |

(The "Our tiny GPT" column uses 1 KB = 1,024 bytes.)

**bf16** ("brain float") uses 2 bytes like fp16, but keeps the same *range* as fp32 with less precision. Many modern models are trained and shipped in bf16.

### Quantization: store small integers plus a scale

How do you squeeze a 4-byte number into 1 byte? Take a group of numbers, find the biggest one, and store every number as a **small integer** plus **one shared scale**.

> **Analogy:** prices like ₹199.87, ₹149.20 and ₹99.60 are easier to note down as ₹200, ₹149 and ₹100. You lose a few paise, but the bill is almost the same. Quantization does this to the weights. It is also like saving a photo as a smaller JPEG: it looks nearly identical but takes far less space.

![Int8 quantization of four real weights: divide by a scale and round, then multiply back, with small errors](/teaching/ai-agentic/images/file-quantization.svg)

Using the real first 4 numbers of our `wte.weight` row:

```text
scale  = biggest absolute value ÷ 127 = 2.0291 ÷ 127 ≈ 0.015977

store:   1.9113 → 120    1.6665 → 104    0.8586 → 54    −2.0291 → −127     (number ÷ scale, rounded; 1 byte each)
restore: 120 × 0.015977 ≈ 1.9173    104 × 0.015977 ≈ 1.6616    54 × 0.015977 ≈ 0.8628
```

Each restored number is off by less than 0.01, and the model still behaves almost the same. That is why 4-bit versions of big models (often in the GGUF format) can run on a laptop.

### How much memory does running a model need?

Roughly:

```text
memory needed ≈ size of the weights + KV cache (Lecture 7) + a little working space
```

A 7B model in fp16 needs about 14 GB for the weights alone, plus more for long conversations. GPT-3 in fp16 would be 350 GB, which is more than any single GPU holds, so it is split across several GPUs.

---

## Other model file formats

| Format | Extension | What it is | Notes |
|---|---|---|---|
| **safetensors** | `.safetensors` | JSON header + raw numbers | Safe, fast, the modern standard |
| **PyTorch pickle** | `.bin`, `.pt`, `.pth` | Python's `pickle` format | Older. **Loading a pickle can run hidden code.** |
| **GGUF** | `.gguf` | One file: metadata + tokenizer + (usually quantized) weights | Used by llama.cpp and Ollama for laptops |
| **ONNX** | `.onnx` | Weights + the computation graph | Runs in many engines and on many devices |

> **Security warning:** a `.bin` or `.pt` file made with Python's `pickle` can contain instructions that run when you load it. A malicious model file could run code on your computer. This is the main reason **safetensors** was created: it can only hold a header and numbers, nothing that runs. Prefer `.safetensors` files from sources you trust.

---

## How loading actually works

When you load a model, the engine does roughly this:

1. **Read `config.json`** and build an *empty* model of the right shape (all numbers random).
2. **Read the 8-byte size and the JSON header** of the `.safetensors` file.
3. **Memory-map the bytes.** The operating system makes the file look like memory, so huge files do not need to be copied first. Parts of the file are read from disk only when they are needed.
4. **Pour the numbers in.** For each tensor name, copy its bytes into the matching part of the model (`load_state_dict` in PyTorch).
5. **Load the tokenizer.**
6. **Run.** Prompt → tokens → forward passes → sampled tokens → text (Lecture 7).

In our tiny GPT this is literally a few lines (you will run them in Lecture 9):

```python
config  = json.load(open("tiny-gpt/config.json"))     # 1. the shape
weights = load_file("tiny-gpt/model.safetensors")     # 2-3. header + numbers
model = TinyGPT(config)                               #    empty model, random numbers
model.load_state_dict(weights)                        # 4. pour the saved numbers in
```

---

## Key takeaways

- A model download is a **folder**: config (shape), tokenizer (dictionary) and **weights** (over 99% of the size).
- There is **no .exe**. Weights + architecture code + tokenizer are run by an **inference engine**.
- A `.safetensors` file is **8 bytes of size + a JSON table of contents + raw numbers back to back**.
- Every **tensor name maps to a part of the architecture**: `wte` = token embeddings, `c_attn` = Wq/Wk/Wv stacked, `c_proj` = Wo, `mlp` = feed-forward, `ln` = LayerNorm, `lm_head` = output scores.
- **Parameters = learned numbers.** "7B" means about 7 billion of them. MoE models have a large total but use only some per token.
- **File size = parameters × bytes per number.** Quantization (int8, 4-bit) stores small integers plus a scale to make models 2–8× smaller.
- Prefer **safetensors** over pickle files: pickles can run code when loaded.
- Next lecture: you **build, train, save and run** this exact tiny GPT yourself, in one short Python file.
