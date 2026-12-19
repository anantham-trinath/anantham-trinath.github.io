---
tags: [training, gpt, llm, backpropagation, rlhf]
date: 2026-12-19
---
# How GPT Is Trained

**Description:** From raw internet text to a helpful assistant: data cleaning, tokenizers, next-token prediction, loss, backpropagation, gradient descent and RLHF, explained simply.

In the last lecture we saw that GPT is a stack of layers holding **billions of numbers** (parameters). When a model is first created, those numbers are **random**, and the model outputs nonsense. Training is how those random numbers slowly become a model that can write, answer and code.

The surprising part: the whole of pre-training is **one simple game played trillions of times**. The game is *guess the next token*. This lecture shows exactly how that game is played and how the model gets better at it.

> **Real-life analogy:** imagine a student who is given a giant pile of stories, with the rest of each story hidden. They read the first few words, guess the next word, uncover it to check, learn a little from the mistake, and move one word forward. Do that trillions of times and the student ends up knowing a lot about language, facts and reasoning. That student is GPT, and the "answer key" is the next word in real text.

## The big picture

| Stage | What it learns from | What comes out |
|---|---|---|
| **1. Pre-training** | Trillions of tokens of web text, books and code | A **base model**: knows a lot, but only continues text |
| **2. Supervised fine-tuning (SFT)** | Example conversations written by people | A model that **follows instructions** |
| **3. RLHF** | People ranking the model's answers | A **helpful, safer assistant** (like ChatGPT) |

Most of this lecture is about **pre-training**, because that is where the real "learning" happens and where almost all the computing cost goes. We cover stages 2 and 3 at the end.

---

## Step 1 — Collect and clean the data

A model can only learn what is in its data. So the first job is to gather a huge amount of text:

- **Web pages** (for example, the Common Crawl archive of the public web)
- **Books**
- **Wikipedia**
- **Code** (for example, public GitHub repositories)
- **Papers, forums, Q&A sites**

Raw web text is messy, so most of it is thrown away. Cleaning typically includes:

- Removing **duplicate** pages (the same text repeated thousands of times teaches nothing new)
- Removing **spam, ads and junk** (menus, cookie banners, random characters)
- Keeping only **good-quality** text, often using a small model trained to spot quality writing
- Removing **personal information** and **harmful content**

![Training data pipeline: collect text from many sources, clean it, tokenize it, and get billions to trillions of token IDs ready for training](/teaching/ai-agentic/images/train-data-pipeline.svg)

> **Quality beats quantity.** For GPT-3, about 45 TB of compressed Common Crawl text was filtered down to about 570 GB. Well over 98% of the raw web text was thrown away. Like cooking: better ingredients matter more than a bigger pile of them.

---

## Step 2 — Build the tokenizer

Before training, we must decide how text is split into **tokens** (Lecture 3). The tokenizer is not hand-written. It is **learned from the data** too, using an algorithm called **Byte Pair Encoding (BPE)**:

1. Start with every word split into **single characters**.
2. Count every pair of neighbouring tokens across the whole dataset.
3. **Merge the most frequent pair** into a new token and add it to the vocabulary.
4. Repeat until the vocabulary is big enough (tens of thousands of tokens).

![Byte Pair Encoding example: low, lower, newest and widest start as single characters, and the most frequent pairs are merged into es, est, lo and low](/teaching/ai-agentic/images/train-bpe.svg)

Why not just use whole words? Because there are too many words (names, typos, new slang, code). With BPE:

- **Common words** become a single token: `the`, `low`, ` world`
- **Rare words** are built from smaller pieces, so the model can handle **any** text, even words it has never seen

> **Analogy:** BPE works like shorthand. If you write "because" a hundred times a day, you invent a short symbol for it. Rare words you still spell out letter by letter. Frequent pieces get their own token; rare ones are built from smaller tokens.

> GPT-2 and GPT-3 use a BPE vocabulary of **50,257 tokens**. Once the tokenizer is built, it is frozen. The same one is used for training and for chatting.

---

## Step 3 — The training task: predict the next token

Here is the whole pre-training game. Take any piece of text and ask the model to predict the **next token** at **every position**.

The trick: the **target** is just the input **shifted one token to the left**. No human labelling is needed. The text labels itself. That is why this is called **self-supervised learning**.

> **Real-life example:** cover the rest of this sentence with your hand and guess the next word, then slide your hand one word to the right to check. You just created a training example from plain text, with no teacher needed. GPT does exactly this, with billions of sentences.

![Input and target shifted by one: the sentence The cat sat on the mat gives five training examples, one per position](/teaching/ai-agentic/images/train-shift.svg)

Two important details:

- **All positions are trained at once.** One sentence of 6 tokens gives 5 predictions in a single pass. A real training sequence for GPT-3 is 2,048 tokens long, so one sequence gives **2,047 predictions**.
- **No cheating.** A **causal mask** inside attention stops each position from looking at the words after it. Position 3 ("sat") can see "The cat sat", but not "on the mat". (Lecture 5 shows how the mask works.)

### Supervised vs self-supervised learning

Lecture 2 introduced **supervised learning**: every training example comes with a right answer (a **label**) that a **person** wrote. Next-token prediction also has a right answer for every example. The difference is **who writes it**. Here nobody does. The answer is already in the text. Learning where the labels come from the data itself is called **self-supervised learning**.

![Supervised learning: a person reads an email and labels it spam. Self-supervised learning: the sentence The cat sat on the mat hides its last word, giving input The cat sat on the and label mat with no person needed](/teaching/ai-agentic/images/train-supervised-vs-self.svg)

> **Analogy: the cricket coach and the match video.** A batter can learn from a coach who watches every shot and says "good" or "bad". Or the batter can watch old match videos, pause before each ball, predict the shot, then play the video to check.
> - **Coach's verdict on each shot** → **a human-written label** (supervised)
> - **Paused video** → **the input**
> - **The next few seconds of video** → **a label taken from the data** (self-supervised)
>
> *Where it breaks:* watching videos gives knowledge, not good habits. The batter still needs a coach for that. LLMs are the same: pre-training gives knowledge, and fine-tuning teaches behaviour.

> **Real-life example: singing the next line.** A friend who knows the song can tell you if you sang the next line right (supervised). Or you can pause the recording, sing the next line, then play it to check (self-supervised). The song is its own answer key.
> - **Friend's correction** → **human label**
> - **The recording itself** → **raw text that labels itself**

Worked example, with the numbers:

- **Supervised (spam filter).** To get 10,000 labelled emails, a person reads each one and marks it "spam" or "not spam". At about 5 seconds per email, that is 50,000 seconds, about **14 hours** of human work.
- **Self-supervised (GPT).** The sentence "The cat sat on the mat" gives **5** labelled examples (the shift picture above) in zero seconds of human work. GPT-3 was trained on about **300 billion tokens**, so about 300 billion examples, all labelled for free.

> **To feel the scale:** labelling 300 billion examples by hand at 5 seconds each would take one person about **47,000 years** (300 billion × 5 s = 1.5 trillion seconds). Self-supervised learning is the reason LLMs can learn from the whole internet.

| | Supervised | Self-supervised |
|---|---|---|
| Is there a right answer per example? | Yes | Yes |
| Who writes it? | A person | Nobody: it is cut out of the data |
| Cost of labels | High: people, time, money | Free |
| How much data it can use | Thousands to millions of examples | Billions to trillions of tokens |
| Where GPT uses it | Stage 2: fine-tuning (SFT) | Stage 1: pre-training |

The three training stages in this lecture use three different kinds of learning from Lecture 2:

| Stage | Kind of learning | Where the "right answer" comes from |
|---|---|---|
| 1. Pre-training | **Self-supervised** | The next word in real text |
| 2. Supervised fine-tuning (SFT) | **Supervised** | Answers written by people |
| 3. RLHF | **Reinforcement** | A reward score learned from people's rankings |

> **Common mistake:** calling self-supervised learning "unsupervised" because no human labels are involved. Unsupervised learning has **no right answer at all**; it only finds groups. Self-supervised learning has an **exact right answer** for every example. It trains like supervised learning; only the labels are made automatically.

### Two ways to play the guessing game

GPT's game, "guess the next word, left to right", is called **autoregressive** language modelling. *Auto* means "self" and *regressive* means "using earlier values": each new word is predicted from the words the model has already seen.

There is a second popular game, called **masked** language modelling. It is also self-supervised. It hides a few words in the **middle** of a sentence and asks the model to fill them in, using the words on **both sides** of each gap.

| | Autoregressive (GPT) | Masked (BERT) |
|---|---|---|
| The question | "The cat sat on the ___" | "The cat ___ on the mat" |
| The model can see | Only the words to the left | Words on both sides of the gap |
| Answers per sentence | One at every position | Only at the hidden words (about 15%) |
| Good at | **Writing** new text | **Understanding** text that already exists |

> **Real-life example:** a newspaper fill-in-the-blank puzzle is the masked game: you read the whole line around the gap before you answer. Dictation is the autoregressive game: you write each word as it comes, without knowing what the next word will be.

This course follows GPT, so the rest of this lecture is about the **autoregressive** game. Lecture 11 compares the two games side by side and explains why chat models use the autoregressive one.

---

## The training loop at a glance

Training repeats the same four steps, over and over:

![The training loop: forward pass, measure the loss, backward pass to compute gradients, update the weights, repeat](/teaching/ai-agentic/images/train-loop.svg)

| Step | Name | In one line |
|---|---|---|
| 1 | **Forward pass** | Run a batch of text through the model and get predictions |
| 2 | **Loss** | Measure how wrong the predictions were, as one number |
| 3 | **Backward pass** | Work out how each weight should change to reduce the loss |
| 4 | **Update** | Nudge every weight a tiny bit in that direction |

Let's open each step up.

---

## Step 4 — Forward pass: from text to predictions

This is exactly what you learned in Lecture 3:

```text
tokens → embeddings → transformer layers → final vectors → scores (logits) → softmax → probabilities
```

- The last layer gives a **score** for every token in the vocabulary. These raw scores are called **logits**.
- **Softmax** turns the logits into **probabilities** that add up to 100%.

```text
"The cat sat on the" →   mat: 60%   floor: 20%   sofa: 10%   roof: 9%   moon: 1%
```

During training this happens at **every position** in every sequence of the batch.

---

## Step 5 — The loss: how wrong was the model?

We know the correct next token (from the shifted target). The **loss** measures how much probability the model gave to it. Think of it as a **"wrongness score"**: 0 means perfect, bigger means more wrong. GPT uses **cross-entropy loss**:

```text
loss = −ln(probability the model gave to the correct token)
```

![Cross-entropy loss: the model gave mat 60 percent, so the loss is 0.51. If it had given only 1 percent, the loss would be 4.61](/teaching/ai-agentic/images/train-loss.svg)

| Probability given to the correct token | Loss | Meaning |
|---|---|---|
| 99% | 0.01 | Almost perfect, tiny correction |
| 60% | 0.51 | Pretty good |
| 10% | 2.30 | Not great |
| 1% | 4.61 | Very surprised, big correction |

- A **confident and correct** model gets a loss near **0**.
- A model that was **confident and wrong** gets a **large** loss, so it is pushed hard to change.
- The loss for a whole batch is the **average** over every position in it.

> A brand-new model with random weights gives every token roughly equal probability, about 1 in 50,257. Its loss is about −ln(1/50,257) ≈ **10.8**. Training pushes this number down.

---

## Step 6 — Backpropagation and gradient descent: learning from mistakes

Now we know *how wrong* the model was. But which of the **175 billion** numbers should change, and by how much?

### Backpropagation: who is to blame?

**Backpropagation** starts at the loss and works **backwards** through every layer, using the chain rule from calculus. For every single weight it computes a **gradient**:

> **Gradient** = if I increase this weight a tiny bit, does the loss go up or down, and how fast?

So after one backward pass we have **one gradient for every weight**. That is 175 billion gradients for GPT-3, all computed together on GPUs.

> **Analogy:** picture a giant music mixing desk with 175 billion knobs, and the song sounds slightly wrong. Backpropagation works out, for **every knob**, whether turning it left or right would make the song sound better, and how much that knob matters. It doesn't fix anything yet. It only writes down the advice.

### Gradient descent: walk downhill

Imagine the loss as a landscape of hills and valleys, and you are standing on a hillside in fog. You can't see the bottom, but you can feel which way the ground slopes. So you take a small step **downhill**, then feel again, then step again.

![Gradient descent: steps go down a loss valley and get smaller near the bottom. Panels show a learning rate that is too small, just right and too big](/teaching/ai-agentic/images/train-descent.svg)

The gradient points **uphill**, so we step the opposite way:

```text
new weight = old weight − learning rate × gradient
```

### The learning rate

The **learning rate** decides how big each step is:

| Learning rate | What happens |
|---|---|
| Too small | Learning is painfully slow |
| Just right | Loss goes down steadily |
| Too big | Steps overshoot the valley. Loss jumps around or explodes. |

In practice the learning rate **warms up** from almost zero at the start, then slowly **decays** towards the end of training.

### Adam: a smarter way to step

Real models use an improved version of gradient descent called **Adam** (usually **AdamW**). In simple terms it:

- **Remembers recent gradients** (momentum), like a ball rolling downhill that keeps its speed instead of stopping at every small bump, so it doesn't zig-zag on noisy steps
- **Gives each weight its own step size**: bigger steps where the gradients are small and steady, smaller steps where they are large and jumpy

**AdamW** is Adam plus **weight decay**, which gently pulls weights towards zero so none of them grow too large.

---

## Batches, steps and epochs

Running the whole dataset through the model at once is impossible, so it is fed in **batches**.

> **Analogy:** a student doesn't read the whole library before checking any answers. They study a few pages, check, adjust, then move to the next few pages. One batch is "a few pages", and one step is "study, check, adjust".

| Term | Meaning | GPT-3 example |
|---|---|---|
| **Batch** | A group of sequences processed together in one step | About 3.2 million tokens per batch |
| **Step** | One full loop: forward → loss → backward → update | About 94,000 steps in total |
| **Tokens seen** | Total tokens processed during training | About 300 billion |
| **Epoch** | One full pass over the whole dataset | Most web data was seen less than once; small high-quality sources (like Wikipedia) 2–3 times |

> Big language models usually see most of their data only **about once**. Seeing the same text many times makes them start to **memorise** instead of learning general patterns.

---

## Watching training: the loss curve

Engineers watch the loss during training to check it is working. They track two curves:

- **Training loss**: on the text the model is learning from
- **Validation loss**: on held-out text the model **never** trains on. This shows whether it is really learning or just memorising.

![Loss curve: training and validation loss drop quickly from about 10.8, then slowly level off](/teaching/ai-agentic/images/train-loss-curve.svg)

A typical story:

1. **Start:** random guessing, loss ≈ 10.8
2. **Quick drop:** learns common words, spelling and grammar
3. **Slower gains:** learns facts, reasoning patterns, code structure
4. **Long, slow tail:** small improvements that still matter a lot

> If validation loss starts **rising** while training loss keeps **falling**, the model is **overfitting**: memorising the training text instead of learning from it. It is like a student who memorises last year's exam papers word for word: perfect on old papers, lost on new questions. The validation set is the "new question paper".

You will see a real loss curve yourself in Lecture 9: our tiny GPT trains for 1,500 steps and its loss falls from about 3.25 to about 0.09.

---

## What exactly is being learned? The parameters

"175 billion parameters" sounds abstract. They are just numbers stored in a few kinds of tables (matrices):

| Part of the model | What the numbers do | GPT-3 size (approx.) |
|---|---|---|
| **Embedding table** | One vector per token in the vocabulary (Lecture 3) | 50,257 × 12,288 ≈ 0.6 billion |
| **Attention weights** (each layer) | Decide which earlier tokens each token looks at (Lecture 5) | ≈ 0.6 billion per layer |
| **Feed-forward weights** (each layer) | Store and apply learned patterns and facts (Lecture 6) | ≈ 1.2 billion per layer |
| **All 96 layers** | Attention + feed-forward, repeated 96 times | ≈ 174 billion |
| **Total** | Layers + embeddings (plus tiny extras such as LayerNorm) | ≈ **175 billion** |

All of these start as **small random numbers**. Every training step nudges **every one** of them slightly. After about 94,000 steps, the patterns of language, facts and reasoning are spread across these numbers. No single number "stores" a fact, in the same way that no single brain cell stores your memory of your first day at school.

---

## Training at scale

A model with billions of parameters doesn't fit on one GPU, and training it on one GPU would take centuries. So the work is split across **thousands of GPUs** working together for **weeks or months**.

| Technique | How work is split | Simple analogy |
|---|---|---|
| **Data parallelism** | Each GPU holds a copy of the model and gets different data. Their gradients are averaged. | Many students solve different practice questions, then share what they learned |
| **Tensor parallelism** | Each layer's big matrices are cut into pieces across GPUs | Several people each write one part of the same page |
| **Pipeline parallelism** | Different layers live on different GPUs, and data flows through like an assembly line | Car factory: each station does one job, then passes the car on |

Other practical details:

- **Checkpoints:** the model is saved regularly. If a GPU fails (which happens often at this scale), training restarts from the last checkpoint, not from zero.
- **Mixed precision:** many numbers use 16-bit instead of 32-bit to save memory and run faster.
- **Cost:** training a frontier model costs millions of dollars in compute. That is why pre-training happens rarely, while fine-tuning happens often.

---

## After pre-training: SFT and RLHF

A base model only **continues text**. Ask it "What is the capital of France?" and it may reply with more questions, because quiz pages on the web look like that. Post-training turns it into an assistant.

![Three training stages: pre-training makes a base model, supervised fine-tuning teaches it to follow instructions, and RLHF uses human rankings and a reward model to make it a helpful assistant](/teaching/ai-agentic/images/train-stages.svg)

### Stage 2 — Supervised fine-tuning (SFT)

- People write **example conversations**: a prompt and an ideal answer (InstructGPT, the model behind the first ChatGPT, used about 13,000 training prompts).
- The model is trained on them with the **same next-token loss**, usually only counting the loss on the **answer** part.
- Result: the model learns the **format and style** of a helpful assistant.

> **Analogy:** a graduate (the base model) who knows a lot joins a company. On-the-job training shows them sample replies to real customer emails. They already have the knowledge; now they learn how to answer properly.

### Stage 3 — RLHF (Reinforcement Learning from Human Feedback)

Writing perfect answers is slow, but **comparing** answers is easy. Like a manager who can't write the perfect report themselves, but can easily say "draft A is better than draft B". RLHF uses that:

1. The model writes **several answers** to the same prompt.
2. People **rank** them: "A is better than B".
3. A separate **reward model** is trained on these rankings to predict which answers people prefer. It gives a score to any answer.
4. The main model is trained with reinforcement learning (an algorithm called **PPO**) to produce answers that get **higher reward scores**, while staying close to its SFT version so it doesn't drift into nonsense.

> **DPO (Direct Preference Optimization)** is a newer, simpler alternative. It learns directly from the "A is better than B" pairs, without training a separate reward model or using PPO. Many open models use it.

---

## How do we know the model is good?

- **Validation loss:** lower loss on unseen text usually means a better model.
- **Benchmarks:** standard test sets, for example **MMLU** (general knowledge exams), **GSM8K** (school maths word problems) and **HumanEval** (writing code that passes tests).
- **Human evaluation:** people compare answers from different models side by side.
- **Safety testing (red-teaming):** experts try to make the model behave badly, to find and fix problems.

---

## Common problems

| Problem | Why it happens | What helps |
|---|---|---|
| **Overfitting** | The model memorises repeated text | More varied data, seeing data about once, watching validation loss |
| **Bad data → bad model** | The model copies whatever is in its data: errors, bias, toxic text | Careful filtering and cleaning |
| **Hallucinations** | Training rewards *likely-sounding* text, not *true* text. When unsure, the model still produces fluent guesses. | Better post-training, retrieval (RAG), letting the model say "I don't know" |
| **Knowledge cutoff** | The model only knows data collected before training | Tools like web search |
| **Training instability** | Loss suddenly spikes, often because the learning rate is too high or a batch has bad data | Warm-up, tuned learning rates, restarting from a checkpoint |

---

## Key takeaways

- Training starts from **random numbers** and turns them into a capable model.
- Data is **collected, heavily cleaned** and **tokenized** with a learned BPE tokenizer.
- Pre-training plays one game: **predict the next token at every position**. The target is the input shifted by one, so no human labels are needed.
- Learning where **the data makes its own labels** is **self-supervised**. Supervised learning needs a person to write each label; that is what SFT uses. RLHF is reinforcement learning.
- This is the **autoregressive** game (left to right). BERT-style models play the **masked** game instead: fill hidden words using both sides (Lecture 11).
- Each step: **forward pass → cross-entropy loss → backpropagation → update (gradient descent with Adam)**.
- **Loss = −ln(probability of the correct token)**: confident and right is near 0, confident and wrong is large.
- The **learning rate** controls step size: too small is slow, too big is unstable.
- Training runs on **thousands of GPUs** using data, tensor and pipeline parallelism, saving **checkpoints** along the way.
- **SFT** teaches the assistant format. **RLHF** (or **DPO**) teaches what people prefer.
- Next lecture: we open up the most important part of a transformer layer, **self-attention**, and see exactly how a token decides which other tokens to look at using **Query, Key and Value**.
