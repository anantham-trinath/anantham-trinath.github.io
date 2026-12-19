---
tags: [attention, transformers, query-key-value, multi-head]
date: 2026-12-19
---
# Inside Attention: Query, Key, Value

**Description:** How a word "looks at" earlier words: queries, keys and values, dot products, the causal mask, softmax and multi-head attention, with a full worked example you can check by hand.

In Lecture 3 we saw that a sentence becomes a **table of vectors** (one row per token), and that each transformer layer takes that table in and gives back an updated table. The part of the layer that lets words share information with each other is called **self-attention**. This lecture opens it up and follows every step with real (tiny) numbers.

## Where attention fits

```text
Table of vectors ──► [ Self-attention ──► Feed-forward ] ──► updated table ──► next layer
(one row per token)    ↑ this lecture       Lecture 6
```

Attention is the **only** place in a transformer where one token's row can read information from another token's row. Everything else works on each row on its own.

---

## The problem attention solves

The meaning of a word depends on the words around it:

```text
"I deposited money in the bank."   → bank = financial bank
"We sat on the grass by the bank." → bank = river bank
```

When "bank" first enters the model, its vector is the same in both sentences (apart from the position information). It is just the dictionary entry for "bank". The model needs a way for "bank" to **look back at the earlier words**, find the useful ones ("deposited", "money") and pull their meaning into its own vector.

That is exactly what attention does.

> **Real-life example: a classroom.** Imagine each word is a student. Every student has a question ("what kind of bank am I?"), and every student wears a name badge describing what they know ("I'm about money"). Each student listens to all the classmates who spoke **before** them, but listens **more** to the ones whose badges match their question. Then they update their own notes with what they heard. That is attention.

---

## The idea: Query, Key, Value

Think of a library search.

| Part | Library analogy | In attention |
|---|---|---|
| **Query (Q)** | What you type in the search box | What this word is **looking for** |
| **Key (K)** | The label on each book's spine | How each word **describes itself** to others |
| **Value (V)** | The content inside the book | The **information** a word hands over if chosen |

The search compares your **query** with every book's **key**. Books whose keys match well give you more of their **value**.

The big difference from a real library: attention never picks just one book. It takes **a bit of every value**, mixed in proportion to how well each key matched. That's why it's called *soft* attention.

![Query, Key, Value analogy: the query from "bank" is matched against the key of every earlier word, and the best match, "Money", contributes most of its value](/teaching/ai-agentic/images/attn-qkv-analogy.svg)

---

## Step 1 — Make Q, K and V for every token

Each row of the table (each token's vector `x`) is multiplied by three **weight matrices**:

```text
q = x × Wq      (the query)
k = x × Wk      (the key)
v = x × Wv      (the value)
```

- `Wq`, `Wk`, `Wv` are just grids of numbers.
- They are **learned during training** (Lecture 4). Nobody writes them by hand.
- The **same three matrices** are used for every token (in one attention head). So every row gets its own q, k and v.

Multiplying a row by a matrix is simple: each output number is "row × one column", multiplied and added up.

![Making Q, K and V: the "bank" row (1, 0, 1) multiplied by Wq, Wk and Wv gives q = (2.0, 1.0), k = (1.0, 1.0) and v = (0.5, 0.5)](/teaching/ai-agentic/images/attn-make-qkv.svg)

After this step we have three tables, each with one row per token: a **Q table**, a **K table** and a **V table**.

---

## Step 2 — Score: compare each query with each key (dot product)

How do we measure whether a query "matches" a key? With a **dot product**: multiply the numbers pair by pair and add them up.

```text
[1, 2] · [3, 1]  = 1×3 + 2×1 =  5    ← pointing the same way  → big score (good match)
[1, 2] · [-2, 1] = 1×(-2) + 2×1 = 0  ← unrelated directions   → zero score
[1, 2] · [-1,-2] = -1 + -4     = -5  ← opposite directions    → negative score
```

So the dot product is a **similarity score**: the bigger it is, the better the query and key match.

> **In one line:** picture each vector as an arrow. Two arrows pointing the same way give a big score, arrows at right angles give zero, and arrows pointing in opposite directions give a negative score.

Every token's query is compared with every token's key. For 4 tokens that gives a **4 × 4 table of scores**.

## Step 3 — Scale: divide by √d

Real query and key vectors are long (128 numbers per head in GPT-3). Adding up 128 products can give large numbers. Large scores make the next step (softmax) too extreme, close to "100% on one word, 0% on everything else", and training becomes unstable.

The fix is simple: **divide every score by √d**, where `d` is the length of the key vector.

- In GPT-3, d = 128, so scores are divided by √128 ≈ 11.3.
- In our tiny example, d = 2, so we divide by √2 ≈ 1.41.

Think of it like turning down the volume before a vote, so one loud voice does not drown out everyone else.

## Step 4 — Mask: no peeking at the future

GPT writes text left to right. When it writes, the future words don't exist yet. During training, though, the whole sentence is already there, so the model must be stopped from cheating by looking ahead.

> **Real-life example:** it's like reading a mystery novel with a rule: you may only use the pages you have already read to guess what happens next. No flipping to the last page.

The **causal mask** hides every word that comes *after* the current one. It sets those scores to **−∞** (minus infinity), which becomes exactly **0%** after softmax.

```text
              looks at →  Money   in    the   bank
"Money" can see:            ✓      ✗     ✗     ✗
"in"    can see:            ✓      ✓     ✗     ✗
"the"   can see:            ✓      ✓     ✓     ✗
"bank"  can see:            ✓      ✓     ✓     ✓
```

That's why it's a triangle: each word sees itself and everything before it.

## Step 5 — Softmax: scores → percentages

Scores can be any number. We want **weights that are positive and add up to 100%**. **Softmax** does this in two moves:

1. Take `e^score` for each score (e ≈ 2.718). This makes every number positive and makes big scores much bigger than small ones.
2. Divide each by the total of the row.

The result is the **attention weights**: how much each word listens to each earlier word.

> **In one line:** each word has exactly 100% of its attention to share. Softmax decides how to split that 100% across the words it can see.

## Step 6 — Weighted sum of values

Finally, each word's new vector is a **mix of the value vectors**, using its attention weights:

```text
new vector for "bank" = w₁ × v(Money) + w₂ × v(in) + w₃ × v(the) + w₄ × v(bank)
```

That's the output of attention for that word.

---

## A complete worked example

Let's run all six steps on a 4-token sentence: **"Money in the bank"**. To keep the maths small, every Q, K and V vector has only **2 numbers** (real models use 128 per head). The numbers are made up, but every calculation below is exact, so you can check it with a calculator.

For the values, think of the 2 numbers as **[ money-meaning, river-meaning ]**.

### The Q, K and V tables (after Step 1)

| Token | Query q | Key k | Value v |
|---|---|---|---|
| Money | [1.0, 0.0] | [2.0, 1.0] | [1.00, 0.00] |
| in | [0.0, 1.0] | [0.0, 1.0] | [0.10, 0.10] |
| the | [0.5, 0.5] | [0.0, 0.5] | [0.10, 0.00] |
| bank | [2.0, 1.0] | [1.0, 1.0] | [0.50, 0.50] |

Notice that "bank"'s own value is **[0.50, 0.50]**: half money, half river. On its own, it doesn't know which bank it is.

### Steps 2 and 3 for "bank": dot products, then ÷ √2

| bank's query · key of… | Dot product | ÷ √2 (score) |
|---|---|---|
| Money | 2×2 + 1×1 = **5** | 3.54 |
| in | 2×0 + 1×1 = **1** | 0.71 |
| the | 2×0 + 1×0.5 = **0.5** | 0.35 |
| bank | 2×1 + 1×1 = **3** | 2.12 |

"Money" gets the highest score. Its key points the same way as bank's query.

Doing the same for every row and applying the mask (Step 4) gives the full score matrix. Softmax (Step 5) turns each row into weights:

![The attention matrix for "Money in the bank": scores on the left with future cells hidden, and the softmax weights on the right where each row adds up to 100 percent](/teaching/ai-agentic/images/attn-scores-weights.svg)

### Step 5 for "bank": softmax

| Word | Score | e^score | Weight |
|---|---|---|---|
| Money | 3.54 | 34.31 | 34.31 / 46.11 = **74.4%** |
| in | 0.71 | 2.03 | **4.4%** |
| the | 0.35 | 1.42 | **3.1%** |
| bank | 2.12 | 8.34 | **18.1%** |
| | | total = 46.11 | sum = 100% |

![Softmax for the "bank" row: scores 3.54, 0.71, 0.35 and 2.12 become weights of 74.4, 4.4, 3.1 and 18.1 percent](/teaching/ai-agentic/images/attn-softmax.svg)

### Step 6 for "bank": mix the values

```text
  74.4% × [1.00, 0.00] = [0.7440, 0.0000]   ← Money
   4.4% × [0.10, 0.10] = [0.0044, 0.0044]   ← in
   3.1% × [0.10, 0.00] = [0.0031, 0.0000]   ← the
  18.1% × [0.50, 0.50] = [0.0905, 0.0905]   ← bank
  ─────────────────────────────────────
  new "bank" vector    = [0.8420, 0.0949]  ≈ [0.84, 0.09]
```

![The new "bank" vector is a weighted mix of the value vectors, changing bank from 0.50, 0.50 to 0.84, 0.09](/teaching/ai-agentic/images/attn-weighted-sum.svg)

**Before attention:** "bank" = [0.50, 0.50]: "money bank or river bank?"
**After attention:** "bank" = [0.84, 0.09]: clearly a **financial bank**.

That's the whole trick. "bank" asked a question (its query), "Money" had the best matching label (its key), so "bank" pulled in mostly Money's information (its value).

### Reading the attention matrix

The weight matrix is often drawn as a **heatmap** (darker = more attention). Read it **one row at a time**:

- **Row "Money"**: it is the first word, so it can only look at itself → 100% on itself.
- **Row "in"**: 50% Money, 50% itself.
- **Row "the"**: 52.5% Money, 25.9% in, 21.7% itself.
- **Row "bank"**: 74.4% Money, the strongest link in the sentence.
- **Grey triangle**: future words, always 0% because of the mask.

Every row adds up to 100% (a row may show 100.1% only because of rounding).

---

## The whole head in one picture

Put the six steps together and you get one **attention head**. In maths it is often written as one line:

```text
Attention(Q, K, V) = softmax( mask( Q·Kᵀ / √d ) ) · V
```

`Kᵀ` ("K transposed") just means the K table flipped on its side, so every query can be multiplied with every key in one go.

![One attention head start to finish: input table, make Q K V, scores, scale, mask, softmax, weighted sum and output, with the table shape at each step](/teaching/ai-agentic/images/attn-pipeline.svg)

The output has **one row per token**, the same as the input. That is what lets us stack layer after layer.

---

## Multi-head attention: several searches at once

One head can only learn one kind of "search". But words relate to each other in many ways at the same time:

- **Meaning**: "bank" ↔ "money"
- **Grammar**: a verb ↔ its subject
- **Position**: a word ↔ the word right before it
- **References**: "it" ↔ the noun it refers to

So each layer runs **many heads in parallel**. Each head has its **own** Wq, Wk and Wv, so it learns to look for something different.

> **Real-life example: a panel of specialists.** One expert reads a sentence for meaning, another for grammar, another tracks who "it" refers to. Each writes a short report, and the reports are combined into one decision. That is multi-head attention.

1. Every head runs the six steps on its own and produces its own output table.
2. The outputs are **concatenated**, placed side by side.
3. The result is multiplied by one more learned matrix, **Wo** (the output projection). This mixes the heads together and brings the table back to the original width.

![Multi-head attention: three heads with different patterns (meaning, previous word, itself) are concatenated and multiplied by Wo](/teaching/ai-agentic/images/attn-multihead.svg)

**GPT-3 numbers:** each layer has **96 heads**, each working with **128 numbers**. 96 × 128 = 12,288, which is exactly the width of each row in the table. With 96 layers, that's 9,216 heads in total.

> We don't tell heads what to look for. Researchers who study trained models find heads that track grammar, previous words, quotes and more, but those roles are **learned**, not programmed.

---

## What comes out of attention

- **Input:** a table with one row per token.
- **Output:** a table of the **same shape**, where every row has now mixed in information from the earlier rows it found relevant.

This output is then **added back** to each row (a **residual connection**), and the rows go on to the **feed-forward network**, with **layer normalisation** keeping the numbers tidy along the way. That's Lecture 6.

---

## Why long context is expensive

Every token compares itself with every earlier token. For `n` tokens, that's roughly **n × n** comparisons, per head, per layer.

| Tokens in context | Comparisons (n × n) |
|---|---|
| 1,000 | 1 million |
| 10,000 | 100 million |
| 100,000 | 10 billion |

10× more text means about **100× more attention work**. That's why long context windows need so much memory and compute. Making attention cheaper for long inputs is an active research area.

---

## Key takeaways

- **Attention** is how words share information. It is the only step where one token's row reads from other rows.
- Every token gets a **Query** (what I'm looking for), a **Key** (how I describe myself) and a **Value** (what I hand over), made with learned matrices **Wq, Wk, Wv**.
- **Score = q · k** (dot product = similarity), **divided by √d** to keep numbers calm.
- The **causal mask** hides future words, so GPT can't peek ahead.
- **Softmax** turns scores into weights that add up to 100%.
- The output is a **weighted mix of value vectors**. In our example, "bank" went from [0.50, 0.50] to [0.84, 0.09], a financial bank.
- **Multi-head attention** runs many searches in parallel (96 heads per layer in GPT-3), then concatenates them and mixes them with **Wo**.
- Cost grows with **n × n**, which is why long context is expensive.
- Next: attention is only half of a transformer layer. In **Lecture 6** we open up the whole **transformer block**: residual connections, layer norm and the feed-forward network.
