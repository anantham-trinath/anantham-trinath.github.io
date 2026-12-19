---
tags: [transformer, layernorm, feed-forward, residual, gpt]
date: 2026-12-19
---
# Inside a Transformer Block

**Description:** Open up GPT and look at every part: embeddings, position, LayerNorm, attention, residual connections, the feed-forward network and the output layer, with shapes and small worked examples.

In Lecture 3 we saw that a sentence becomes a **table of numbers** that passes through many layers. In Lecture 5 we opened up **attention**. Now we open up everything else, so you can follow a sentence through the **whole GPT model**, step by step, and know exactly what each part does.

We will use GPT-3's real sizes and the same example sentence all the way through: **"The capital of India is"**.

---

## The map: the whole GPT model

![The whole GPT model: tokenizer, token and position embeddings, 96 transformer blocks, final LayerNorm, unembedding and softmax, with the shape of the data at each step](/teaching/ai-agentic/images/block-gpt-architecture.svg)

| Part | Its job | Simple picture |
|---|---|---|
| Token embeddings | Turn each token ID into a row of numbers | A dictionary: word → meaning numbers |
| Position embeddings | Tell the model the order of the tokens | Seat numbers in a row |
| Transformer blocks (×96) | Mix in context and refine meaning | 96 rounds of "talk, then think" |
| Final LayerNorm | Tidy the numbers one last time | A final clean-up |
| Unembedding | Turn the last row into a score for every token | Rate every word in the dictionary |
| Softmax | Turn scores into probabilities | Scores → percentages |

> **Shape** means "how many rows × how many numbers per row". For our 5-token sentence, almost everything inside GPT-3 is **5 × 12,288**.

---

## Step 1 — Token embeddings: a giant lookup table

The tokenizer gives each token an ID number. GPT then looks up that ID in the **token embedding table**:

- GPT-3's table has **50,257 rows** (one per token in its vocabulary) and **12,288 numbers per row**
- That is 50,257 × 12,288 ≈ **617 million** numbers, all learned during training
- "Looking up" just means: *go to row number ID and copy it*. No maths yet.

```text
Token " India"  → ID 3,794 (its real ID in the GPT-2/GPT-3 tokenizer)
                 → copy row 3,794 of the table
                → [0.12, -0.48, 0.91, ... 12,288 numbers]
```

Do this for all 5 tokens and you get a table of **5 rows × 12,288 numbers**.

---

## Step 2 — Position: telling GPT the word order

Attention by itself has no idea which word came first. "Dog bites man" and "man bites dog" would look the same. So GPT adds **position information** to each row.

- **GPT-2 and GPT-3** use a second learned table: **position embeddings**. Row 1 is for the 1st token, row 2 for the 2nd, and so on (GPT-3 has 2,048 rows, its maximum context).
- Each token's row gets its position's row **added** to it, number by number.

```text
token row for "India"     [ 0.12, -0.48,  0.91, ...]
+ position row #4         [ 0.03,  0.10, -0.05, ...]
= input row for "India"   [ 0.15, -0.38,  0.86, ...]
```

> Newer models (like Llama) use **RoPE** (rotary position embedding) instead. Rather than adding a position row at the start, it *rotates* pairs of numbers inside each **query and key** vector (in every attention layer) by an angle that depends on the position, a bit like turning a clock hand. Same goal: the model knows the order.

The result is still a **5 × 12,288** table. This is what enters Block 1.

---

## Step 3 — Inside one transformer block

GPT-3 has 96 blocks, and every one has exactly the same design.

> **Real-life example: a study group.** First everyone discusses the topic together (attention). Then each person quietly works through their own notes (feed-forward). After each step, they **add** what they learned to their notebook instead of starting a new one (residual connection). One block = one round of this.

Here is one block:

![One transformer block: LayerNorm then multi-head attention, added back to the residual stream, then LayerNorm then the feed-forward network, added back again](/teaching/ai-agentic/images/block-anatomy.svg)

In code, a whole block is just two lines:

```python
x = x + attention(layer_norm_1(x))     # tokens talk to each other
x = x + feed_forward(layer_norm_2(x))  # each token thinks on its own
```

Four ingredients, each explained below:

1. **LayerNorm**: tidy the numbers before each sub-layer
2. **Multi-head attention**: tokens share information (Lecture 5)
3. **Residual connection** (the `x +` part): add an edit, don't overwrite
4. **Feed-forward network**: each token processes its own row

> This order, with LayerNorm *before* each sub-layer, is called **pre-norm**. The original 2017 Transformer put LayerNorm *after* each sub-layer instead. GPT-2 and GPT-3 switched to pre-norm because it trains more reliably in very deep stacks.

### 3a. LayerNorm — keep the numbers in a healthy range

As a row passes through many blocks, its numbers can drift: some get huge, some get tiny. That makes training unstable. **LayerNorm** fixes this for **each row on its own**:

1. Find the row's **mean** (average)
2. Subtract it, so the row is centred on 0
3. Divide by the row's **spread** (standard deviation), so the numbers are a similar size
4. Multiply by a learned **γ** (gamma) and add a learned **β** (beta), so the model can still choose the final scale

> **Real-life example:** a sound engineer at a concert adjusts every microphone so no singer is painfully loud or too quiet. The song stays the same; only the volume levels are evened out.

![LayerNorm example: the row 10, 20, 30, 40 has its mean of 25 subtracted and is divided by its spread of 11.18, giving -1.34, -0.45, 0.45, 1.34](/teaching/ai-agentic/images/block-layernorm.svg)

**Worked example:** row = [10, 20, 30, 40]

| Step | Calculation | Result |
|---|---|---|
| Mean | (10 + 20 + 30 + 40) ÷ 4 | 25 |
| Subtract mean | each number − 25 | [−15, −5, 5, 15] |
| Variance | (15² + 5² + 5² + 15²) ÷ 4 = (225 + 25 + 25 + 225) ÷ 4 | 125 |
| Spread | √125 | ≈ 11.18 |
| Divide by spread | [−15, −5, 5, 15] ÷ 11.18 | ≈ [−1.34, −0.45, 0.45, 1.34] |

Different sizes in, similar sizes out. The pattern (which number is biggest) stays the same. (Real LayerNorm also adds a tiny number before the square root, so it never divides by zero.)

### 3b. Multi-head attention — tokens talk (recap)

You already met this in **Lecture 5**. Quick recap: every row makes a **query**, a **key** and a **value**. Each token compares its query with the keys of the tokens **before it**, decides who matters, and collects a weighted mix of their values. GPT-3 does this with **96 heads** in parallel, each using 128 numbers (96 × 128 = 12,288). The output is one **edit per row**: still a **5 × 12,288** table.

### 3c. Residual connections — add an edit, don't overwrite

Look at the `x = x + ...` in the code. The sub-layer does **not** replace the row. It produces a small **edit**, and the edit is **added** to the row. The row that flows through all 96 blocks, collecting edits, is called the **residual stream**.

![The residual stream: one token's row travels along a highway and each attention and feed-forward sub-layer adds a small edit to it](/teaching/ai-agentic/images/block-residual-stream.svg)

```text
row before        [ 0.20, -0.50,  0.80]
+ attention edit  [ 0.10,  0.05, -0.10]
= row after       [ 0.30, -0.45,  0.70]
```

Why this matters:

- **Nothing is lost.** If a sub-layer has nothing useful to add, its edit can be close to zero and the row passes through unchanged.
- **Deep stacks can be trained.** During training, the learning signal travels backwards through the model. The `+` shortcut gives it a direct highway back to the early blocks. Without it, a 96-block stack would be very hard to train.

Think of the residual stream as a **shared notebook** for each token. Every sub-layer reads it and writes a short note in it. Nobody tears out pages.

### 3d. Feed-forward network — each token thinks on its own

After attention has mixed in context, the **feed-forward network (FFN)** processes **each row separately**, using the same weights for every token. It has three steps:

1. **Expand**: a linear layer turns 12,288 numbers into **49,152** (4× wider)
2. **Activate**: the **GELU** function keeps positive values and squeezes negative values towards 0
3. **Shrink**: a second linear layer turns 49,152 numbers back into **12,288**: the edit

![Feed-forward network: a row expands from 12,288 to 49,152 numbers, passes through GELU and shrinks back, with a tiny worked example](/teaching/ai-agentic/images/block-ffn.svg)

**Tiny worked example** (2 → 4 → 2 numbers instead of 12,288 → 49,152 → 12,288):

| Step | What happens | Numbers |
|---|---|---|
| Row in | | [1.00, 2.00] |
| Expand | each of 4 neurons = its own weighted sum of the 2 inputs | [1.50, −1.00, 1.50, −2.00] |
| GELU | positives kept, negatives pushed near 0 | [1.40, −0.16, 1.40, −0.05] |
| Shrink | 2 weighted sums of the 4 values | edit = [0.42, −0.27] |
| Residual add | row + edit | [1.42, 1.73] |

You can check two of these by hand. With example weights, neuron 1 = 0.5 × 1.00 + 0.5 × 2.00 = **1.50**. The first edit number = 0.15 × 1.40 + 0.15 × 1.40 = **0.42** (the other weights in that sum are 0).

Why is it 4× wider in the middle? The wide layer gives the model **room to detect many patterns**. Each of the 49,152 neurons can learn to "light up" for something specific, like a topic, a fact or a grammar pattern. Researchers often describe the FFN layers as where much of the model's **stored knowledge** lives. It's a helpful picture, though not the full story.

> **In one line:** attention is asking your classmates; the feed-forward network is checking your own memory.

### Talk, then think

![Attention lets tokens exchange information between rows, while the feed-forward network processes each token's row on its own](/teaching/ai-agentic/images/block-talk-vs-think.svg)

| | Attention | Feed-forward |
|---|---|---|
| Works on | All rows together | One row at a time |
| Information moves between tokens? | **Yes** | **No** |
| Job | Gather context ("which earlier words matter?") | Process and refine using learned knowledge |
| Analogy | A group discussion | Each person thinking quietly afterwards |

---

## Step 4 — Stack 96 blocks

GPT-3 repeats the block **96 times**. Every block has the same design but its **own learned numbers**, so each one learns to do something a little different.

- Input to every block: **5 × 12,288**. Output: **5 × 12,288**. The shape never changes.
- Each block adds two more edits to every row in the residual stream.
- **Real-life example:** think of an essay passed through 96 editors in a row. Each editor reads the latest draft and adds a few improvements. Nobody rewrites it from scratch, and the final draft carries all 96 rounds of edits.
- Researchers who study these models have seen a rough pattern: earlier blocks handle word-level and grammar patterns, middle blocks build up meaning and facts, and later blocks focus on preparing the next-word prediction. It's a tendency, not a strict rule.

---

## Step 5 — From the last row to the next word

After block 96:

1. **Final LayerNorm**: one last tidy-up of every row. Still 5 × 12,288.
2. **Unembedding (output layer)**: each row is compared against every token in the vocabulary to get one **score (logit)** per token. Result: **5 × 50,257**. GPT-2 saves memory by reusing the token embedding table from Step 1 here, run "in reverse" (this is called **weight tying**), and GPT-3 follows the same design. Our tiny GPT in Lecture 9 keeps a separate output table (`lm_head`) so you can see it on its own.
3. **Softmax on the last row**: only the last row (the one for "is") is used to predict what comes next. Softmax turns its 50,257 scores into probabilities that add up to 100%.

**How softmax works**, with 3 tokens instead of 50,257:

| Token | Score (logit) | e^score | Probability |
|---|---|---|---|
| New | 2.0 | 7.39 | 7.39 ÷ 11.21 ≈ **66%** |
| Delhi | 1.0 | 2.72 | 2.72 ÷ 11.21 ≈ **24%** |
| the | 0.1 | 1.11 | 1.11 ÷ 11.21 ≈ **10%** |
| | | sum = 11.21 | 100% |

Bigger score → much bigger probability, and everything adds up to 100%.

---

## Where do the 175 billion numbers live?

GPT-3 is famous for having **175 billion parameters** (learned numbers). Now that you know every part, you can count them yourself. Let **d = 12,288**.

![Parameter count of GPT-3: about 116 billion in feed-forward layers, 58 billion in attention and under 1 billion in embeddings, about 175 billion in total](/teaching/ai-agentic/images/block-parameters.svg)

| Part | Formula | Count |
|---|---|---|
| Attention, one block | Q, K, V and output matrices: 4 × d² | ≈ 0.60 billion |
| Feed-forward, one block | expand d × 4d + shrink 4d × d = 8 × d² | ≈ 1.21 billion |
| **One block** | 12 × d² | **≈ 1.81 billion** |
| **96 blocks** | 96 × 1.81 billion | **≈ 173.9 billion** |
| Token embeddings | 50,257 × 12,288 | ≈ 0.62 billion |
| Position embeddings | 2,048 × 12,288 | ≈ 0.03 billion |
| **Total** | | **≈ 174.6 billion ≈ 175 billion** |

(LayerNorm and bias numbers add only a tiny bit more.) **Two-thirds of GPT-3 is feed-forward layers.**

---

## Full walk-through: "The capital of India is"

| # | Step | What happens | Shape |
|---|---|---|---|
| 1 | Tokenize | Split into 5 tokens, get 5 IDs | 5 |
| 2 | Token embeddings | Copy one row per ID from the 50,257-row table | 5 × 12,288 |
| 3 | Position | Add position rows 1–5 | 5 × 12,288 |
| 4 | Block 1: LayerNorm 1 | Tidy each row | 5 × 12,288 |
| 5 | Block 1: attention | 96 heads; each token looks at earlier tokens (5 × 5 scores per head) | 5 × 12,288 edit |
| 6 | Block 1: residual add | Row + attention edit | 5 × 12,288 |
| 7 | Block 1: LayerNorm 2 | Tidy each row | 5 × 12,288 |
| 8 | Block 1: feed-forward | Expand → GELU → shrink, per row | 5 × 49,152 inside, 5 × 12,288 out |
| 9 | Block 1: residual add | Row + FFN edit | 5 × 12,288 |
| 10 | Blocks 2 … 96 | Same steps, 95 more times | 5 × 12,288 |
| 11 | Final LayerNorm | Last tidy-up | 5 × 12,288 |
| 12 | Unembedding | A score for every vocabulary token | 5 × 50,257 |
| 13 | Softmax (last row) | Scores → probabilities | 50,257 |
| 14 | Pick | "New" has the highest probability (in our example) | 1 token |

Then "New" is added to the input and the whole thing runs again. That loop, and how to make it fast, is the topic of the next lecture.

---

## Key takeaways

- GPT = **embeddings + position → 96 identical blocks → final LayerNorm → unembedding → softmax**.
- The data is a table, **one row per token**, and its shape stays **5 × 12,288** through every block.
- Each block is **LayerNorm → attention → add**, then **LayerNorm → feed-forward → add**.
- **LayerNorm** keeps each row's numbers in a healthy range. **Residual connections** add edits instead of overwriting, which makes deep stacks trainable.
- **Attention = tokens talk** (between rows). **Feed-forward = each token thinks** (within its own row, 12,288 → 49,152 → 12,288).
- About **two-thirds of GPT-3's 175 billion numbers** live in the feed-forward layers.
- Only the **last row** is used to pick the next token. Next lecture: how GPT runs this again and again to write a full answer quickly. That is **inference**.
