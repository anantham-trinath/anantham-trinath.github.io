---
tags: [transformers, gpt, architecture, history, instruct]
date: 2026-12-20
---
# Why the Transformer Is Built This Way: From Translation to GPT

**Description:** Why a 2017 translation model has an encoder and a decoder, why GPT kept only the decoder, and what changed between GPT-3 and ChatGPT. Worked examples follow "I love India" → "मुझे भारत से प्यार है" through the original Transformer.

In Lecture 1 you saw the story: the Transformer was built for **Google Translate**, GPT started as a tool for **NLP tasks**, and chat came last. This lecture opens up the machines behind that story. Why did the 2017 design have two halves? Why do chat models use only one of them? And why does the same GPT engine first ramble, then answer politely, after a little extra training?

> **In one line:** the Transformer was a reader (encoder) plus a writer (decoder) built for translation. GPT kept only the writer, and extra training on good answers turned that writer into ChatGPT.

**By the end of this lecture you can:**
- Explain the two problems of pre-2017 RNN translators and how the Transformer fixed them.
- Draw the original 2017 Transformer (encoder + decoder + cross-attention) with its shapes.
- Say which half GPT and BERT each kept, and why.
- Describe what GPT-1, GPT-2 and GPT-3 each changed: method, size and prompt style.
- Explain why InstructGPT answers a question that GPT-3 only continues.

**You need:** Lecture 1 (the planned-vs-happened story), Lecture 4 (how GPT is trained), Lecture 5 (attention and the causal mask), Lecture 11 (encoder vs decoder, masked vs autoregressive). Lectures 5 and 6 explain the insides of attention and a block; here we stay at the level of "why was it built this way?".

---

## Why should I care?

Every LLM you will use at work carries decisions made for translation in 2017. Why does GPT only look left? Why is there an "encoder" that chat models don't use? Why does a 1.3-billion-parameter model beat a 175-billion one at answering questions? Each answer explains a piece of the models you call through an API.

Knowing the reason also makes the pieces easier to remember. "The decoder masks future words" is a rule to memorise. "The decoder is a writer, and a writer can't read words it hasn't written yet" is a reason you won't forget.

---

## Part A: The problem before 2017: computers that translate

In 2014, one of the biggest problems in language AI was **machine translation**: turn an English sentence into French, German or Hindi. Translation is a perfect test. The answer is checkable: compare with a human translator. There is lots of data, because official documents exist in many languages. And it is worth a lot of money (millions of people use Google Translate every day).

Three ideas from this period lead straight to the Transformer:

| Year | Idea | Built for |
|---|---|---|
| 2013 | **word2vec** (Google): each word becomes a list of numbers, so "king" and "queen" end up close together | Better word meanings for any language task |
| 2014 | **seq2seq** (Google, Sutskever and others): one network reads the sentence, a second network writes the translation | Translation |
| 2014 | **Attention** (Bahdanau, Cho and Bengio, Montreal): while writing each word, the writer may look back at any input word | Translation of long sentences |
| 2016 | **Google Neural Machine Translation**: seq2seq + attention goes live in Google Translate | Translation product |

Every row says "translation". Hold on to that.

### How translation worked before 2017

These systems used a **Recurrent Neural Network (RNN)**: a network that reads a sentence **one word at a time**, carrying a running memory from one word to the next. (Lecture 2 listed RNNs as "the older approach" for sequences.) The popular version was called an **LSTM** (Long Short-Term Memory), an RNN with extra gates that help it remember longer.

The seq2seq design had two RNNs:
1. The **encoder** reads the English words one by one and squeezes them into one **fixed-size summary**: a single list of numbers.
2. The **decoder** reads only that summary and writes the Hindi words one by one.

That design had two problems. Both are visible in the analogies below.

> **Analogy: the interpreter without a notepad.** At a meeting, an interpreter listens to a long English speech. They may not take notes. When the speaker stops, they must speak the whole thing in Hindi from memory.
> - **Listening to the speech** → **the encoder reading word by word**
> - **What stays in their head** → **the fixed-size summary**
> - **Speaking in Hindi** → **the decoder writing**
>
> *Where it breaks:* a human remembers the gist in a flexible way; the RNN's summary is a fixed list of numbers, the same size for 3 words or 50.

> **Real-life example: the single ticket counter.** At a railway station with one open counter, passenger 2 waits for passenger 1, passenger 3 waits for 2. Hiring a faster clerk helps a bit, but 50 passengers still take 50 turns.
> - **Passengers** → **words in the sentence**
> - **One counter, in order** → **the RNN processing step 1, then step 2, then step 3**
>
> *Where it breaks:* passengers are independent; words are not. The RNN waits on purpose, because step 2 needs step 1's memory.

The 2014 **attention** paper fixed the first problem (the interpreter got a notepad: the decoder could glance back at every input word). The second problem, waiting in line, remained. GPUs (graphics cards that do thousands of multiplications at the same moment) sat mostly idle, because an RNN can only do one word's step at a time.

![Side by side: an RNN translator reads I, love, India in three steps one after another and squeezes them into one fixed-size summary, while a Transformer reads all three words at once with an attention layer and keeps one 512-number vector per word](/teaching/ai-agentic/images/road-rnn-vs-transformer.svg)

*Notice the red box on the left: everything the writer knows must fit there. On the right, nothing is squeezed and nothing waits.*

### Worked example: counting the waiting

Take a 20-word English sentence.

```text
RNN encoder (1 layer):     word 1 → word 2 → … → word 20     = 20 steps, one after another
RNN encoder (4 layers):    still 20 steps in a row per layer  (each layer waits on the one below)
Transformer (6 layers):    all 20 words in one pass per layer = 6 passes, one after another
```

For a 50-word sentence the RNN needs 50 steps in a row; the Transformer still needs 6 passes. More words make each Transformer pass bigger (more work, but done in parallel on the GPU), not longer in line.

> **Key idea:** before 2017, translation models read one word at a time (slow to train) and, without attention, squeezed the whole sentence into one summary (forgetful). The goal of the next invention was **faster, better translation**.

---

## Part B: The Transformer (2017): built to translate

In June 2017, eight researchers, most at Google, published **"Attention Is All You Need"**. The title is the whole idea: keep the attention from 2014, and **throw away the RNN**. No reading in line any more. Every word looks at every other word in one parallel step.

What were they trying to do? The paper's experiments answer that. It tested the model on:
- **English → German** translation (WMT 2014 dataset, about 4.5 million sentence pairs),
- **English → French** translation (about 36 million sentence pairs),
- and, to check it was not translation-only, **English parsing** (marking the grammar structure of a sentence).

The results were the headline: the big model scored **28.4 BLEU** on English → German, more than 2 points above the best earlier systems. **BLEU** is a 0-100 score that measures how many word groups in the machine's translation match human translations. And it trained fast: the base model in about **12 hours** and the big model in **3.5 days**, on **8 GPUs**.

### The original architecture: encoder + decoder

The 2017 Transformer kept the two-part shape of seq2seq, but rebuilt each part from attention layers:

- **Encoder (the reader):** a stack of **6 layers**. Each layer has **self-attention** (every English word looks at every other English word, on **both sides**, with no mask) and a **feed-forward network** (the per-word "thinking" step from Lecture 6). Output: one vector of **512 numbers per English word**.
- **Decoder (the writer):** a stack of **6 layers**. Each layer has three parts:
  1. **Masked self-attention:** each Hindi word looks only at the Hindi words written **before** it (the causal mask from Lecture 5).
  2. **Cross-attention:** each Hindi word looks at **all the encoder's English vectors**. This is the "notepad" from 2014, now built from attention.
  3. A **feed-forward network**.
- Each attention step uses **8 heads** (Lecture 5). The base model has about **65 million parameters**; the big model about **213 million**.

![The original 2017 Transformer: on the left the encoder reads I, love, India through 6 layers of two-sided self-attention into a 3 by 512 table; on the right the decoder takes start, मुझे, भारत through 6 layers of masked self-attention, cross-attention and feed-forward, and outputs the next word से](/teaching/ai-agentic/images/road-encoder-decoder.svg)

*Notice the blue curved arrow: cross-attention is the only bridge between the two halves.*

> **Analogy: the two-person translation desk.** A translation office has two people. The reader studies the whole English letter, then writes one note card per English word, describing what that word means in this letter. The writer writes the Hindi version word by word, glancing at any card whenever needed.
> - **Reader** → **encoder** (sees the whole sentence, both sides)
> - **Note cards** → **encoder output, one 512-number vector per word**
> - **Writer** → **decoder** (writes left to right, never peeks at Hindi words not yet written)
> - **Glancing at cards** → **cross-attention**
>
> *Where it breaks:* the reader and writer here are trained together, from millions of sentence pairs, and their "cards" are number lists, not words.

> **Real-life example: the wedding kitchen.** One cook making 20 dishes in order takes all day. A wedding kitchen has 20 cooks working at the same time, and each cook can see every other cook's pot and adjust: "the dal is spicy, so I'll keep the raita mild".
> - **20 cooks at once** → **all words processed in one parallel pass**
> - **Looking at the other pots** → **self-attention**
>
> *Where it breaks:* real cooks talk now and then; in a Transformer every word looks at every other word in every layer, every time.

![Analogy diagram: a reader making one note card per English word and a writer glancing at the cards, matched to the Transformer's encoder, its 3 by 512 output and the decoder with cross-attention](/teaching/ai-agentic/images/road-analogy-translation-team.svg)

### Worked example: "I love India" → "मुझे भारत से प्यार है"

Assume, to keep the numbers small, that each word is one token. (The real 2017 model split words into sub-word pieces, like the BPE tokenizer in Lecture 4.)

1. **Encoder input:** 3 tokens → 3 vectors of 512 numbers. Shape: **3 × 512**.
2. **Encoder, 6 layers:** shape stays **3 × 512**. Now each row describes its word *in this sentence*. The encoder runs **once**.
3. **Decoder step 1:** input `<start>` (1 × 512). Masked self-attention sees only `<start>`. Cross-attention looks at all 3 English rows. Output: **मुझे**.
4. **Decoder step 2:** input `<start> मुझे` (2 × 512). Output: **भारत**.
5. **Decoder step 3:** input `<start> मुझे भारत` (3 × 512). Output: **से** (the step drawn in the diagram).
6. Steps 4 and 5 give **प्यार** and **है**, and step 6 gives `<end>`.

Count: **1 encoder run + 6 decoder steps** (5 Hindi words + `<end>`). The decoder still writes in order, because each word depends on the last. But during **training**, the correct Hindi sentence is already known, so all 6 decoder positions are trained in one parallel pass with the causal mask. That parallel training is what made the 12-hour training time possible.

### What the design was used for later

| They planned | What happened |
|---|---|
| A faster, better **translation** model | The design became the base of nearly every modern language model |
| Tested on text only | Later used for images (Vision Transformer, 2020), speech (Whisper, 2022), proteins and more |
| Encoder + decoder as one unit | Others split it: BERT kept the encoder, GPT kept the decoder (Part C) |

To be fair to the authors, they hoped for more. The paper's last section says they planned to try attention on other tasks and on images, audio and video. They did not predict chatbots.

> **Key idea:** the Transformer's original motive was **machine translation**: replace the slow, step-by-step RNN with attention, so training uses the GPU fully. Its shape was **encoder (reader) + decoder (writer) joined by cross-attention**.

---

## Part C: GPT-1 → GPT-3 (2018–2020): why GPT kept only the writer

Now the story moves to **OpenAI**, a research lab founded in December 2015 with the stated mission of building general AI that benefits everyone. Its language team was chasing a different question from Google's.

In April 2017, OpenAI had seen a hint (the "sentiment neuron" in Lecture 1): a model trained only to predict the next character had learned whether reviews were positive or negative. Next-word prediction teaches language without labels. GPT tested that idea with a Transformer.

### GPT-1 (June 2018): pre-train, then fine-tune

The problem OpenAI wanted to solve: many useful **Natural Language Processing (NLP)** tasks need **labelled examples**, and labelling is slow and costly. Think of "is this review positive?", "does sentence A imply sentence B?" or "which answer fits this question?".

Their plan, in the paper *"Improving Language Understanding by Generative Pre-Training"*:
1. **Pre-train** a Transformer on plain text to predict the next token (no labels needed).
2. **Fine-tune** it on each small labelled task.

They used only the **decoder** half of the Transformer, with no encoder and no cross-attention. Why? There is no English sentence to translate. The job is "continue this text", and a writer that looks left is all that job needs. (A Google paper earlier in 2018 had already used a decoder-only Transformer to write Wikipedia-style articles.)

The model: **12 layers, 768 numbers per token, 117 million parameters**, trained on about **7,000 unpublished books**. It beat the previous best results on **9 of the 12** tasks tested. This is where the name comes from: **G**enerative (it writes text) **P**re-trained (learned first on raw text) **T**ransformer (the decoder half).

> **Analogy: the graduate (from Lecture 4).** A general degree first (pre-training on books), then on-the-job training for one role (fine-tuning on one task). GPT-1's authors saw the degree as **preparation**: the real product was the fine-tuned specialist.
> - **Degree** → **pre-training on 7,000 books**
> - **On-the-job training** → **fine-tuning on each labelled task**
>
> *Where it breaks:* a graduate chooses the job; GPT-1 had to be fine-tuned separately for each one.

### The fork: BERT (October 2018)

Google answered four months later with **BERT**: it kept the **encoder** half and played the masked "fill-in-the-blank" game (Lecture 11). BERT was better at understanding tasks, and from 2019 it helped Google Search understand about 1 in 10 English queries in the US. For a while, it looked like the encoder had won. It had, for understanding. Writing was a different game.

![Family tree: the 2017 Transformer splits into three branches: encoder-only BERT leading to Google Search, decoder-only GPT-1, GPT-2, GPT-3, then Codex and InstructGPT leading to ChatGPT, and encoder-decoder T5 and Whisper](/teaching/ai-agentic/images/road-family-tree.svg)

### GPT-2 (February 2019): "maybe we don't need fine-tuning at all"

The next paper's title says the new aim: *"Language Models are Unsupervised Multitask Learners"*. The question: if the model reads enough of the internet, can it do tasks **with no task training at all**?

- Size: **1.5 billion parameters**, 48 layers.
- Data: **WebText**, about **40 GB** of text from about 8 million web pages that Reddit users had linked to (with at least 3 upvotes, a rough quality filter).
- The trick: describe the task **inside the text**. Add `TL;DR:` ("too long; didn't read", internet slang for "summary:") after an article, and the model writes a summary, because that's what follows `TL;DR:` on the web. Write `English sentence = French sentence` pairs, and it continues with a translation.

The results were rough, but the surprise was real: one model, never trained for summaries or translation, did some of both. OpenAI also worried the text was good enough to mass-produce fake news, so it released the model in stages and published the full 1.5B version only in November 2019. That debate about misuse was new for AI research.

> **Analogy: learning from novels.** You read 1,000 Hindi novels to improve your Hindi. Without planning to, you also learn how letters are written, how a recipe is laid out, how a court scene goes, and how people argue.
> - **Reading novels for language** → **pre-training to predict the next word**
> - **Recipes, letters, arguments picked up on the way** → **summarising, translating, answering**
>
> *Where it breaks:* you know you learned those things; the model shows them only when the prompt sets up the right pattern.

> **Real-life example: the boy who copies newspapers.** A boy copies the whole newspaper by hand every day for years. Ask him to write a match report, a weather update or a matrimonial ad, and he can, because he has seen thousands of each format.
> - **Copying every section** → **predicting the next token on varied web text**
> - **"Write a match report"** → **a prompt that starts the right format, like `TL;DR:`**
>
> *Where it breaks:* he copies exact words; the model learns patterns from billions of words and writes new sentences.

### GPT-3 (May 2020): "show it a few examples"

*"Language Models are Few-Shot Learners."* Same decoder design, much bigger: **175 billion parameters**, **96 layers**, trained on about **300 billion tokens**. The new skill was **few-shot learning**: put 2 or 3 examples in the prompt, and the model continues the pattern.

```text
cheese → fromage
house  → maison
water  →            (GPT-3 continues: eau)
```

No retraining, no new weights. The "training" is the prompt itself. OpenAI opened GPT-3 through an **API** in June 2020 (Lecture 10), and developers started building apps on it.

Lecture 1 has a bar chart of this growth. Here are the numbers.

### Worked example: how fast did it grow?

```text
GPT-2 / GPT-1  = 1,500 million / 117 million   ≈ 13×    (8 months)
GPT-3 / GPT-2  = 175,000 million / 1,500 million ≈ 117×  (15 months)
GPT-3 / GPT-1  = 175,000 million / 117 million  ≈ 1,496× (about 2 years)
```

> **To feel the scale:** if GPT-1's 117 million parameters were a 1-metre stick, GPT-3 would be about **1.5 kilometres** long: a 20-minute walk.

> **Key idea:** GPT kept only the **decoder**, because predicting the next token needs a writer and nothing to read from. The design stayed the same from GPT-1 to GPT-3. What changed was **size** (117M → 175B), **data** (books → web) and **how tasks were given** (fine-tuning → `TL;DR:` patterns → a few examples in the prompt).

---

## Part D: From GPT-3 to ChatGPT: same engine, different training

From 2021, OpenAI kept the GPT-3 design and changed **what it was trained on** afterwards. Two experiments show how much that matters.

### Codex (2021): training on code

GPT-3 could write a little code, because the web contains some. OpenAI fine-tuned GPT-3-style models on about **159 GB of Python code** from **54 million public GitHub repositories**. They tested the result, **Codex**, on **164** hand-written programming problems (the HumanEval set): each problem gives a function's name and description, and hidden tests check the code.

```text
GPT-3 (175B, web text only)        solved   0 of 164 problems on the first try  → 0%
Codex (12B, + 159 GB of Python)    solved ≈ 47 of 164 problems                  → 28.8%
```

A model about **15× smaller** (175 / 12 ≈ 14.6) went from 0% to 28.8%, because its last training stage matched the job. Codex became the engine of GitHub Copilot.

### InstructGPT (2022): training on answers

GPT-3 **continued** text; it did not **answer**. Give it a question, and it may write more questions, because on the web a question is often followed by similar questions.

**InstructGPT** added the two later training stages from Lecture 4. First, **supervised fine-tuning (SFT)** on example answers written by people. Then **RLHF** (Reinforcement Learning from Human Feedback): people rank several answers, and the model is trained toward the preferred ones. People preferred answers from the **1.3-billion** InstructGPT over the **175-billion** GPT-3, a model more than 100× bigger.

> **Analogy: the autocomplete friend vs the helpful friend.** You ask a friend, "What's a good name for my chai stall?" Friend 1 says, "What's a good name for my bakery? What's a good name for my salon?", repeating the pattern. Friend 2 says, "Try *Chai Point Corner* or *Kadak Cup*."
> - **Friend 1** → **GPT-3, a base model that continues text**
> - **Friend 2** → **InstructGPT, trained to treat text as a request**
>
> *Where it breaks:* friend 1 is joking; GPT-3 really can't tell a question from the start of a list unless it is trained to.

> **Real-life example: the same batter, a different coach.** A batter with years of net practice can hit almost any ball. A T20 coach then spends a few weeks teaching one thing: what to do in the last 3 overs of a match. The talent is the same; the short coaching decides how it is used.
> - **Years of net practice** → **pre-training on billions of words**
> - **Weeks of T20 coaching** → **SFT + RLHF on thousands of examples**
>
> *Where it breaks:* coaching a batter takes weeks; SFT in InstructGPT used about 13,000 example prompts (Lecture 4), tiny next to pre-training.

![Same moon-landing prompt sent to two models: GPT-3 base, 175 billion parameters, continues with more similar questions, while InstructGPT, 1.3 billion parameters and trained with SFT and RLHF, answers it in one sentence](/teaching/ai-agentic/images/road-base-vs-instruct.svg)

*Notice the sizes: the smaller model wins, because its training matches the job.*

**ChatGPT (30 November 2022)** used the same recipe on a model from the GPT-3.5 series, with one change: the example answers and rankings were for **whole conversations**, not single prompts. Lecture 3 showed what the app adds on top: it sends the whole chat history back to the model with every message.

> **Key idea:** from GPT-3 to ChatGPT, the **architecture did not change**. The last training stage did: code data made Codex, and example answers plus human rankings (SFT + RLHF) made InstructGPT and then ChatGPT.

---

## Putting it together: why chat models look the way they do

Follow the technical thread from start to finish:

1. **Translation needed a reader and a writer.** The 2017 Transformer had an encoder (reads English, both sides) and a decoder (writes Hindi, left to right), joined by cross-attention.
2. **Continuing text needs only the writer.** GPT dropped the encoder and cross-attention. What remained is a stack of masked self-attention + feed-forward layers: the block from Lecture 6.
3. **A writer trained on enough text can do many jobs**, because translating, summarising and coding are all "continue this text in the right way".
4. **A short extra training stage decides the manners.** SFT + RLHF turned "continue the text" into "answer the request".

That is why the chat models you use today are **decoder-only**, with the causal mask from Lecture 5. It is also why the same base model can become a chat assistant, a coding helper or a summariser (the foundation-model idea from Lecture 11). For the people, dates and motives behind each step, see "The road to ChatGPT" in Lecture 1.

> **Key idea:** today's chat model = the **decoder half** of a 2017 translation model, made much bigger, pre-trained on next-token prediction, then taught to answer with SFT + RLHF.

---

## Common confusions

| People think… | Actually… |
|---|---|
| GPT and the 2017 Transformer are the same design | GPT keeps only the **decoder** half: no encoder, no cross-attention. |
| The decoder's mask is a training trick for chat | It comes from **translation**: a writer can't look at words it hasn't written yet. |
| Chat models have an encoder somewhere | Almost all chat LLMs are **decoder-only**. Encoders live on in BERT-style models for search and embeddings (Lecture 11). |
| ChatGPT is a new architecture | Same decoder design as GPT-3. The difference is **SFT + RLHF** on conversations. |
| Bigger always wins | The **1.3B InstructGPT** beat the **175B GPT-3** in human preference, and **12B Codex** beat it at code. Training data matters as much as size. |

---

## Key takeaways

- Before 2017, translation used **RNNs**: one word at a time, slow to train, and without attention the whole sentence was squeezed into one summary.
- The **Transformer (2017)** replaced the RNN with attention. Its shape was **encoder (reader) + decoder (writer)** joined by **cross-attention**, 6 layers each, 512 numbers per word, about 65M parameters (base).
- The encoder runs **once**; the decoder runs **once per output word**, but trains on all positions in parallel thanks to the causal mask.
- **GPT** kept only the **decoder**; **BERT** kept only the **encoder**; **T5** kept both.
- From GPT-1 to GPT-3 the design stayed the same while **size**, **data** and **prompt style** changed: fine-tuning → zero-shot patterns like `TL;DR:` → few-shot examples.
- **Codex** (code data) and **InstructGPT** (SFT + RLHF) show that the **last training stage** can beat a model 15× to 100× bigger.
- **ChatGPT** = InstructGPT's recipe on a GPT-3.5 model, trained on conversations. Same architecture, different training.

---

## Check yourself

1. Name the two problems of RNN translators that the Transformer fixed.
2. Why did GPT-1 drop the encoder half of the Transformer?
3. The decoder translates "I love India" into 5 Hindi words. How many times does the encoder run, and how many decoder steps are there (count the `<end>` token)?
4. In the two-person translation desk, what plays the role of cross-attention?
5. Codex (12B) solved 28.8% of 164 problems. About how many problems is that? How many times smaller than GPT-3 is it?
6. Given the prompt "Explain photosynthesis to a child.", what might a base GPT-3 write, and what would InstructGPT write? Why the difference?

### Answers

1. **Waiting in line** (one word at a time, so GPUs sat idle) and the **fixed-size summary** (the whole sentence squeezed into one list of numbers; attention in 2014 fixed this part).
2. There was **no input sentence to translate**. Continuing text only needs a writer that looks left, so the decoder alone was enough.
3. Encoder **once**; decoder **6** steps (5 words + `<end>`).
4. The **writer glancing at the reader's note cards** while writing each Hindi word.
5. 0.288 × 164 ≈ **47** problems. 175 / 12 ≈ **15×** smaller.
6. Base GPT-3 might continue a list ("Explain gravity to a child. Explain rain to a child…"), because it continues text. InstructGPT would explain photosynthesis, because **SFT + RLHF** trained it to treat text as a request.

---

**Next:** that completes the basics. The next part of the course moves from *how models work* to *how to use them well*: **prompting**, then **embeddings and RAG**, and finally **agents**.
