---
tags: [gpt, llm, transformers, tokens, attention]
date: 2026-12-19
---
# How GPT Works

**Description:** What happens between typing a question into ChatGPT and getting an answer: tokens, attention, next-word prediction and training, explained simply.

When you ask ChatGPT a question, it feels like it "knows" the answer. In reality it is doing one simple thing again and again, very well: **guessing the next word.** This lecture shows how that simple trick becomes something that can write essays, code and answers.

In Lecture 2 we saw that a neural network is layers of neurons that multiply, add and decide. GPT is a giant neural network of exactly that kind; this lecture shows what it does with your words.

> **In one line:** GPT reads your text, guesses the next small piece of text, adds it, and repeats until the answer is complete.

## What does GPT stand for?

| Letter | Meaning | In simple words |
|---|---|---|
| **G** | Generative | It *creates* new text |
| **P** | Pre-trained | It first learned by reading a huge amount of text |
| **T** | Transformer | The neural network design it uses (from 2017) |

A model like GPT is called a **Large Language Model (LLM)**. "Large" means billions of learned numbers (called **parameters**) inside the network. GPT-3, for example, has 175 billion of them. Think of parameters as billions of tiny knobs that training has turned to just the right positions.

---

## The one core idea: predict the next word

GPT is like your phone keyboard's autocomplete. Your keyboard suggests the next word based on your typing. GPT does the same thing, but it learned from a huge amount of text (books, websites, code), and it can keep going for whole pages.

```text
Input:   "The capital of India is"
GPT:     " New"        (most likely next word)
Input:   "The capital of India is New"
GPT:     " Delhi"
Input:   "The capital of India is New Delhi"
GPT:     "."
```

It writes **one piece at a time**, adds it to the text, and repeats. A full answer is just this loop running hundreds of times. (The probabilities and words in this lecture's examples are illustrative.)

> GPT does not look up answers in a database. It *generates* the most likely continuation based on patterns it learned.

---

## Step by step: from your question to an answer

```text
 Your text ──► 1. Tokens ──► 2. Embeddings ──► 3. Transformer layers ──► 4. Next-token probabilities ──► 5. Pick one ──► repeat
              (split text)   (words → numbers)   (attention: understand    (score every possible           (sampling)
                                                   the context)              next token)
```

![Inside GPT: input text is split into tokens, turned into embeddings, passed through many transformer layers, and the output layer scores every word to pick the next token](/teaching/ai-agentic/images/gpt-pipeline.svg)

### 1. Tokenization — split text into pieces

Computers can't read words, so text is split into **tokens**. A token is a word or part of a word. It is like cutting a sentence into **Lego bricks**: common words are one brick, rare words are built from smaller bricks.

```text
"ChatGPT is amazing!"  →  ["Chat", "G", "PT", " is", " amazing", "!"]
```

- The exact pieces depend on the model's tokenizer (this split is from GPT-2's tokenizer)
- Roughly **1 token ≈ ¾ of an English word**, so 100 tokens ≈ 75 words
- Each token has an ID number in the model's vocabulary (50,257 tokens in GPT-2 and GPT-3; newer models have more)

### 2. Embeddings — turn tokens into meaning

Each token ID becomes a long list of numbers called a **vector** (an *embedding*). Words with similar meanings get similar vectors.

**Analogy: a map of meaning.** On Google Maps, every place has coordinates (latitude, longitude), and nearby places have similar coordinates. An embedding is the same idea, but for meaning: every word gets coordinates, and words with similar meanings sit close together. The difference is that this map has thousands of directions instead of two (12,288 in GPT-3).

```text
"king"  → [0.21, -0.53, 0.88, ...]
"queen" → [0.19, -0.49, 0.91, ...]   ← close to "king"
"mango" → [-0.72, 0.33, -0.10, ...]  ← far away
```

The model also adds **position** information, so it knows word order ("dog bites man" ≠ "man bites dog").

**A sentence becomes a table.** Each token gets one vector, so a sentence of 6 tokens becomes **6 rows of numbers**. Stacked together, the rows make a table, called a **matrix** (an array of vectors). This whole table, not one word at a time, is what goes into the transformer layers.

![Each token of "I deposited money in the bank" becomes one row of numbers. Together the rows form a table called a matrix](/teaching/ai-agentic/images/gpt-embedding-matrix.svg)

### 3. Transformer layers — understand the context using attention

This is the heart of GPT. The table of vectors passes through many stacked **transformer layers** (dozens in big models, 96 in GPT-3). Each layer has two main parts:

- **Self-attention** — every token looks at the *earlier* tokens (and itself) and decides which ones matter to it
- **Feed-forward network** — processes each token further using what the model learned in training

**Analogy:** think of attention as how you read. When you reach the word "bank", your eyes glance back at "deposited" and "money" to understand which bank is meant. The feed-forward part is like then thinking about that word on your own, using everything you already know.

**Attention example:**

```text
"I deposited money in the bank."
                            ↑
  attention links "bank" to "deposited" and "money" → bank = financial bank, not river bank
```

**Each layer takes in the whole table and gives back a new table of the same size.** Every row is updated, every time. The next layer then works on that new table.

![The full table of vectors for "I deposited money in the bank" passing through transformer layers, with every row updated each time](/teaching/ai-agentic/images/gpt-matrix-layers.svg)

With every layer, each row carries more context. By the last layer, the **last row** "understands" the whole sentence, and it is the row used to predict the next word.

Now let's **zoom into just one row**, "bank", to see how its meaning changes. Remember: the other rows are changing too, we are only watching one.

![The vector for the word "bank" being updated layer by layer until it clearly means a financial bank](/teaching/ai-agentic/images/gpt-vector-updates.svg)

> GPT can only look **backwards**, at the tokens before the current one, never at future tokens. This matches how it writes: one token at a time, left to right.

### 4. Probabilities — score every possible next token

The final vector (the **last row** of the final table) is turned into a score for **every token in the vocabulary**, then converted into probabilities.

```text
"The capital of India is New ___"
   Delhi   → 97%
   York    → 1%
   Zealand → 0.5%
   ...       (all the other tokens share the rest; everything adds up to 100%)
```

### 5. Sampling — pick the next token

The model picks one token from these probabilities. A setting called **temperature** controls how adventurous it is:

| Temperature | Behaviour | Good for |
|---|---|---|
| 0 | Always picks the top choice: focused, repeatable | Facts, code, maths |
| Around 1 | Picks in proportion to the probabilities: natural, varied | Normal chat |
| Above 1 | Gives unlikely words more chances: creative, but can go off track | Stories, brainstorming |

**Analogy:** ordering at your favourite restaurant. At low temperature you always order your usual dish. At high temperature you sometimes try something new, which can be a great discovery or a bad meal.

That is why asking the same question twice can give slightly different answers.

---

## How GPT learns: three stages of training

### Stage 1 — Pre-training (reading the internet)

- The model reads a huge amount of text: books, websites, Wikipedia, code
- Task: hide the next word, guess it, check the answer, adjust the parameters slightly
- Repeated for **hundreds of billions to trillions** of tokens (about 300 billion for GPT-3), on thousands of GPUs, for weeks or months
- Result: a model that knows language, facts and patterns, but just *continues text*. It doesn't follow instructions well yet.

```text
Training text:  "Water boils at 100 degrees ___"
Model guesses:  "Fahrenheit"   ✗  → adjust weights
Correct:        "Celsius"
```

### Stage 2 — Fine-tuning, or SFT (learning to be an assistant)

Humans write example conversations: *question → good answer*. The model trains on them and learns to **follow instructions** and reply like a helpful assistant. This is called **supervised fine-tuning (SFT)**.

**Analogy:** pre-training is like a student reading the entire library. Fine-tuning is like a teacher then showing the student how to answer exam questions properly.

### Stage 3 — RLHF (learning what humans prefer)

**Reinforcement Learning from Human Feedback:**

1. The model writes several answers to the same question
2. Humans rank them from best to worst
3. The model is trained to produce answers humans rank higher

This step makes the model more **helpful, polite and safer**. Fine-tuning and RLHF together turned a GPT-3.5 base model into ChatGPT.

| Stage | Data | What the model gains |
|---|---|---|
| Pre-training | Huge internet text | Language + world knowledge |
| Fine-tuning | Human-written Q&A examples | Follows instructions |
| RLHF | Human rankings of answers | Helpful, safe, good tone |

---

## Important things every beginner should know

### Context window — the model's short-term memory

GPT can only "see" a limited number of tokens at once: your conversation plus its reply. This is the **context window**. GPT-3 could see 2,048 tokens; modern models fit from tens of thousands to over a million tokens. Anything outside it is forgotten.

**Analogy:** a whiteboard of fixed size. When it fills up, the oldest writing has to be wiped off to make room. In a very long chat, the model may "forget" what you said at the start.

> ChatGPT "remembers" your chat because the app sends the **whole conversation** back to the model every time you send a message.

### Knowledge cutoff

The model only knows what was in its training data, up to a certain date. Without a tool like web search, it doesn't know today's news. It is like a friend who has been on a long trip with no internet: they know everything up to the day they left, but nothing after.

### Hallucinations

Because GPT predicts *likely* text, not *true* text, it can confidently make things up: fake facts, fake references, wrong numbers. **Always verify important information.**

**Analogy:** a student who didn't study but still writes a confident, well-formatted answer in the exam. It *sounds* right, but nobody checked the facts. For example, ask about a book that does not exist, and a model may invent a plot and an author.

### It doesn't "think" like a human

GPT has no feelings or opinions of its own. It is a very powerful **pattern-matching and prediction machine**, trained so well that its answers often look like understanding.

---

## Quick recap with one example

GPT writes the answer **one token per round**. Each round runs the full stack of layers, picks one token and adds it to the input for the next round:

![GPT generating "New", then "Delhi", then a full stop, adding each picked token back to the input](/teaching/ai-agentic/images/gpt-generation-loop.svg)

The same flow, step by step for one round:

```text
You type:  "Explain gravity in one line"

1. Tokens:      ["Expl", "ain", " gravity", " in", " one", " line"]   (GPT-2 splits "Explain" into 2 pieces)
2. Embeddings:  each token → a vector of numbers
3. Attention:   "gravity" + "one line" → short physics explanation needed
4. Probabilities: next token "Gravity" = 62%, "It" = 20%, ...   (illustrative)
5. Sample:      "Gravity"  → append → repeat...

Output:   "Gravity is the force that pulls objects with mass toward each other."
```

## Key takeaways

- **GPT = Generative Pre-trained Transformer.** It generates text one token at a time.
- Its only core skill is **predicting the next token**. Everything else builds on that.
- **Tokens → embeddings → attention layers → probabilities → sampling** is the pipeline.
- **Attention** lets each word use the context of earlier words.
- Training happens in three stages: **pre-training → fine-tuning → RLHF**.
- Know its limits: **context window, knowledge cutoff and hallucinations.**
- Next up: we open the black box, one lecture each: **how GPT is trained**, **attention**, the **transformer block**, **inference** and **the model file**. Then you **build and use a tiny GPT** yourself.
