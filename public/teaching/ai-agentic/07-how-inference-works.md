---
tags: [inference, kv-cache, sampling, latency, llm]
date: 2026-12-19
---
# How Inference Works

**Description:** What happens when a trained model answers you: prefill and decode, the KV cache, temperature and top-p sampling, stop rules, streaming and latency, explained simply.

Training is how a model **learns**. Inference is how a model is **used**. Every time you send a message to ChatGPT, the model is doing inference: it reads your prompt and produces an answer, one token at a time. This lecture follows one request from the moment you press Enter to the moment the last word appears.

> **In one line:** training is like a chef spending years learning to cook. Inference is the chef cooking your order tonight, using only what they already know.

---

## Training vs inference

| | Training | Inference |
|---|---|---|
| **Goal** | Learn: adjust the weights | Use: produce an answer |
| **Weights** | Change millions of times | **Frozen**, never change |
| **Work done** | Forward pass + loss + backward pass + update | **Forward passes only** |
| **How often** | Once (weeks/months on thousands of GPUs) | Every single message, for every user |
| **Analogy** | A student studying for years | The student answering exam questions |

> During inference the model **does not learn anything** from your chat. It "remembers" the conversation only because the app sends the whole conversation back to it with every new message.

---

## The life of one request

![One ChatGPT request: you type, the app builds the prompt, the tokenizer makes token IDs, the model on a GPU produces probabilities, the sampler picks a token, the detokenizer turns it back into text, and it is streamed to your screen](/teaching/ai-agentic/images/infer-request-lifecycle.svg)

1. **You type** — "What is the capital of India?"
2. **The app builds the prompt** — it puts together a hidden **system prompt** (instructions like "You are a helpful assistant"), the **whole chat history**, and your new message, using a fixed **chat template** that marks who said what:

   ```text
   [system]    You are a helpful assistant.
   [user]      What is the capital of India?
   [assistant]                                  ← the model continues from here
   ```

3. **Tokenizer** — turns that text into token IDs (numbers).
4. **The model on a GPU** — runs all its transformer layers and outputs probabilities for the next token.
5. **Sampler** — picks one token from those probabilities.
6. **Detokenizer** — turns the token ID back into text.
7. **Streaming** — that piece of text is sent to your screen immediately.

Steps 4 → 6 repeat for every new token until a **stop rule** is hit. The answer "The capital of India is New Delhi." is about 8 tokens, plus one special "end" token, so it takes about 9 trips round the loop.

---

## Two phases: prefill and decode

Generating an answer is split into two very different phases.

> **Real-life example:** in an exam, you first **read the whole question** in one go (prefill). Then you **write your answer word by word**, and each word depends on what you have already written (decode).

![Prefill reads all five prompt tokens in one parallel pass and produces New; decode then adds one token per step: Delhi, a full stop, then the end token](/teaching/ai-agentic/images/infer-prefill-decode.svg)

### Prefill — read the whole prompt at once

- The model already **knows** every prompt token, so it can process all of them **in parallel** in a single pass.
- GPUs are very good at parallel work, so this is fast per token, even for thousands of tokens.
- At the end of prefill, the model produces the **first** output token ("New").

### Decode — write the answer one token at a time

- To produce token 2, the model needs token 1. To produce token 3, it needs token 2.
- So decode is **sequential**: one forward pass per new token, each one waiting for the previous one.
- Each step only feeds in **one new token** (plus a memory of the past, the KV cache, below).

> **Rule of thumb:** prefill decides **how long you wait for the first word**. Decode decides **how fast the rest of the answer types out**.

---

## The KV cache — don't redo work you already did

Remember from Lecture 5 (attention): every token produces a **Key** (K) and a **Value** (V) in every layer, and new tokens look back at the keys and values of all earlier tokens.

**The problem:** in decode step 3, the model needs K and V for "The", "capital", "of", "India", "is", "New" and "Delhi". Those were already computed in earlier steps. Computing them again at every step is pure waste.

**The fix:** store them. The **KV cache** is a memory on the GPU that keeps the keys and values of every token seen so far. Each decode step:

1. computes K and V **only for the new token**,
2. adds them to the cache,
3. lets the new token attend to everything in the cache.

> **Analogy:** while reading a long book, you keep **short notes** of each chapter. When you reach a new chapter, you read only that chapter and glance at your notes. Without notes, you would have to re-read the whole book from page 1 every time you turned a page. The KV cache is the model's notes.

![Without a KV cache every decode step recomputes all earlier tokens (21 squares for 3 steps); with a KV cache only the new token is computed (3 squares)](/teaching/ai-agentic/images/infer-kv-cache.svg)

The prompt's keys and values go into the cache during **prefill**, which is why decode step 1 already finds 5 tokens waiting there.

### The price: memory

The cache grows with every token in the conversation. Take a 7-billion-parameter model shaped like Llama 2 7B (32 layers, 4,096 numbers per token, 16-bit numbers = 2 bytes each):

```text
per token     = 2 (K and V) × 32 layers × 4,096 numbers × 2 bytes ≈ 0.5 MB
1,000 tokens  ≈ 0.5 GB
8,000 tokens  ≈ 4 GB
32,000 tokens ≈ 16 GB        ← more than the model weights themselves (≈ 14 GB)
```

(Llama 2 itself reads at most 4,096 tokens. Newer models of the same size read 32,000 tokens or more, which is exactly when the cache gets this big.)

That is why very long conversations are slower and more expensive to serve, and why newer models use tricks to shrink the cache.

---

## Sampling — how the next token is picked

After each forward pass, the model gives a **score (logit)** for every token in its vocabulary. These are turned into probabilities. For our running example, the next token after "The capital of India is":

| Token | Probability |
|---|---|
| New | 84.1% |
| Delhi | 7.6% |
| the | 3.8% |
| a | 2.3% |
| located | 1.5% |
| Mumbai | 0.7% |

(A real model scores all ~50,000 tokens in its vocabulary. To keep things simple, we show only the top 6 and pretend the rest are zero. Numbers are illustrative.)

Now the **sampler** has to choose. There are a few standard strategies, and apps usually combine them.

### 1. Temperature — sharpen or flatten

Before turning scores into probabilities, the scores are **divided by the temperature T**.

> **Analogy:** temperature is a **creativity dial**. Turned low, the chef follows the recipe exactly, every time. Turned high, the chef improvises: sometimes brilliant, sometimes strange.

![The same next-token probabilities at temperature 0.5, 1.0 and 1.5: low temperature makes New almost certain, high temperature spreads probability to other words](/teaching/ai-agentic/images/infer-temperature.svg)

| Temperature | "New" gets | Feels like |
|---|---|---|
| 0.5 | 98.9% | focused, predictable |
| 1.0 | 84.1% | the model's natural guess |
| 1.5 | 65.4% | creative, surprising, sometimes wrong |

**T = 0** is a special case: always take the top token. This is called **greedy**.

### 2. Greedy, top-k and top-p

![Greedy keeps only New; top-k with k equals 3 keeps New, Delhi and the; top-p with p equals 0.9 keeps New and Delhi because together they reach 91.7 percent](/teaching/ai-agentic/images/infer-sampling.svg)

- **Greedy** — always pick the most likely token. Same input gives the same output. Great for facts, maths and code, but long texts can become repetitive.
- **Top-k** — keep only the **k** most likely tokens, re-scale them to 100%, then pick randomly by those odds. With k = 3: New 88%, Delhi 8%, the 4%.
- **Top-p (nucleus)** — keep the **smallest set of tokens whose probabilities add up to at least p**. With p = 0.9: New (84.1%) + Delhi (7.6%) = 91.7% ≥ 90%, so only those two survive (re-scaled: New 91.7%, Delhi 8.3%). When the model is sure, top-p keeps few words. When it is unsure, it keeps many. That flexibility is why it is so widely used.

> **Analogy:** top-k and top-p are like **shortlisting job candidates**. Top-k says "always interview exactly 3 people". Top-p says "interview the best candidates until you have covered 90% of the strength", which might be 1 person or 10. Only then does the sampler pick one.

```text
Typical settings
  Code / facts / data extraction :  temperature 0 – 0.3
  Normal chat                    :  temperature ≈ 0.7, top-p ≈ 0.9
  Brainstorming / stories        :  temperature ≈ 1.0 or higher
```

> This is why asking the same question twice can give different answers: with temperature above 0, the sampler **rolls weighted dice** for every token.

---

## When does it stop?

The decode loop keeps going until **any** of three stop rules fires.

![Decode loop: the model runs a step, produces probabilities, the sampler picks a token, then it checks the stop rules: end token, max tokens or stop string. If not stopping, the token is appended and streamed and the loop repeats](/teaching/ai-agentic/images/infer-decode-loop.svg)

1. **End token** — during training the model learned a special "end of answer" token. When it picks that token, the answer is complete. This is the normal way to stop.
2. **Max tokens** — the app sets a limit (e.g. 1,000 output tokens). If the answer reaches it, the text is **cut off, even mid-sentence**. That is why long answers sometimes end abruptly.
3. **Stop strings** — the app can say "stop if you write `User:`", so the model does not start inventing the user's next message.

---

## Streaming — why the answer "types" itself

The model produces tokens one by one anyway, so the server sends each token to your browser **the moment it is ready** instead of waiting for the full answer. The answer is not finished any sooner, but it **feels** much faster, because you can start reading after a fraction of a second.

> **Real-life example:** it is like watching a friend's "typing…" message appear word by word in WhatsApp, instead of staring at a blank screen until the whole paragraph arrives at once.

---

## Latency — what "fast" means for an LLM

![Latency timeline: send, queue and prefill make up the time to first token, then output tokens stream at a steady tokens-per-second rate](/teaching/ai-agentic/images/infer-latency.svg)

Two numbers describe how fast a model feels:

| Metric | What it measures | Mainly decided by |
|---|---|---|
| **Time to first token (TTFT)** | Press Enter → first word appears | Network, waiting in queue, **prefill** (prompt length) |
| **Tokens per second** | How fast the rest streams | **Decode** speed: model size, GPU, how busy it is |

> **Analogy:** at a restaurant, TTFT is how long you wait for the **first dish** to arrive. Tokens per second is how quickly the **rest of the dishes** keep coming after that.

Total time ≈ TTFT + (number of output tokens ÷ tokens per second).

```text
TTFT 0.4 s, 50 tokens/s, 300-token answer
total ≈ 0.4 + 300 / 50 = 6.4 seconds
```

---

## The context window limit

Everything the model reads in one request (system prompt + chat history + your message + its own answer so far) must fit in its **context window**, for example 128,000 tokens.

When a conversation grows too long, the app must make room. Common options:

- **Drop the oldest messages** (simple, but the model "forgets" the start of the chat)
- **Summarise** old messages into a short note
- **Retrieve** only the relevant parts (called RAG, more on this later in the course)

A longer context also means a bigger KV cache, slower prefill, and a higher bill.

---

## Serving millions of users

One GPU does not serve just one user. Inference servers use a few tricks to keep costs down:

- **Batching** — many users' requests run on the GPU **together**. Each decode step computes the next token for dozens of users in the same pass. More users per GPU means cheaper answers, but each person may get slightly slower tokens. *Analogy: a bus carrying 50 people instead of 50 separate taxis. Cheaper per person, but the bus stops a little more often.*
- **Quantization** — store the weights with fewer bits (e.g. 16-bit → 8-bit or 4-bit). A 7B model shrinks from ~14 GB to ~4 GB and usually runs faster, with a small loss in quality. This is how models run on laptops and phones. *Analogy: like saving a photo as a smaller JPEG. It looks almost the same, but takes far less space.* (Lecture 8 shows how it works.)
- **Speculative decoding** — a small, fast model guesses several tokens ahead, and the big model checks them all in one pass, keeping the ones it agrees with. *Analogy: a junior writes a draft and the senior approves most of it in one quick read.*

---

## What it costs

API providers charge **per token**, usually with separate prices:

| Token type | Price | Why |
|---|---|---|
| **Input tokens** (your prompt, history, documents) | Cheaper | Processed in parallel during prefill |
| **Output tokens** (the answer) | More expensive, often several times higher | Generated one by one in slower, sequential decode |

So a long prompt with a short answer is cheaper than a short prompt with a very long answer. And because the whole chat history is re-sent each turn, **long conversations cost more with every message**.

---

## Quick recap with one example

```text
You:  "What is the capital of India?"

1. App builds prompt     system prompt + history + your message (chat template)
2. Tokenizer             text → about 20 token IDs
3. Prefill               all ~20 tokens in one parallel pass, KV cache filled
                         → first token "The"                         (TTFT ≈ 0.3 s)
4. Decode loop           "capital" → "of" → "India" → "is" → "New" → "Delhi" → "."
                         each step: 1 new token + KV cache → probabilities
                         → sampler (temperature / top-p) → stream to screen
5. Stop                  model picks the end token → done

You see: "The capital of India is New Delhi."
```

## Key takeaways

- **Inference = using a frozen model.** No learning happens, only forward passes.
- A request is **prefill** (whole prompt, in parallel, once) then **decode** (one token per step, sequential).
- The **KV cache** stores past keys and values so each decode step only computes the new token. It makes decode fast but costs GPU memory.
- The **sampler** picks each token: **temperature** sharpens or flattens the odds; **greedy, top-k and top-p** decide which tokens are allowed.
- Generation stops at the **end token**, the **max-token limit**, or a **stop string**.
- Speed is **time to first token** + **tokens per second**. Output tokens cost more than input tokens.
- Next: we look at the model as an actual **file on disk**: what's inside it, how the weights are stored, and what "7 billion parameters" really means. Then we **build and run a tiny GPT** ourselves in Python.
