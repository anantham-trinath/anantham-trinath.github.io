---
tags: [foundation-models, llm, slm, multimodal, diffusion, model-selection]
date: 2026-12-19
---
# Foundation Models & the Model Landscape

**Description:** Every model name a fresher hears, explained simply: language models, LLMs and SLMs, foundation models, base vs instruct vs reasoning, open vs closed, diffusion, video, speech, multimodal, and how to pick the right model for a job.

So far we have studied one kind of model in depth: a GPT-style language model. But in the news, in job descriptions and in product launches, you hear many other words: *foundation model, SLM, multimodal, diffusion, reasoning model, open-weight*. This lecture puts all of them on one map, so you always know what someone is talking about.

> **In one line:** almost every modern AI model is a big pre-trained "foundation" that has been shaped for one kind of input (text, images, audio) and one kind of job (chatting, drawing, transcribing).

![Map of model types: foundation models branching into text, image and video, and audio models, with multimodal and embedding models across them](/teaching/ai-agentic/images/models-family-map.svg)

---

## First, a quick recap: what is "a model"?

From Lecture 8: a model is **a file of learned numbers (the weights) plus the code that runs them**. A song file needs a music player; a model file needs an inference engine.

Every model in this lecture follows that rule. What changes is:

- **What goes in** (text, an image, audio, or a mix)
- **What comes out** (text, an image, a video, speech, or a list of numbers)
- **How big it is** and **how it was trained**

---

## Language model, LLM and SLM

### Language model (LM)

A **language model** is any model that learns patterns in text and predicts text. Our tiny GPT from Lecture 9 is a language model. So is your phone keyboard's next-word suggestion.

### Large Language Model (LLM)

An **LLM** is a language model that is *large* in three ways at once:

| Large in… | What it means | Example |
|---|---|---|
| **Parameters** | Billions of learned numbers | GPT-3 has 175 billion |
| **Data** | Trained on a huge share of the internet, books and code | GPT-3 saw about 300 billion tokens |
| **Compute** | Thousands of GPUs for weeks | Lecture 4 |

Being large is what gives LLMs their surprising general skills: they can write, summarise, translate and code without being trained separately for each job.

### Small Language Model (SLM)

An **SLM** is a language model small enough to run on a **phone, a laptop or one modest GPU**, usually about **1 to 10 billion parameters**. Small models are weaker at hard reasoning, but they are:

- **Cheaper and faster** to run
- **Private**, because your data never leaves the device
- **Offline**, so they work without internet

> **Real-life example:** a smart reply suggestion on your phone, or a note-taking app that summarises meetings on your laptop without uploading them, can run on an SLM.

### How big is "large"?

![Log-scale chart of model sizes: small language models around 1 to 10 billion parameters, medium tens of billions, large hundreds of billions and more, with our tiny GPT, GPT-2 and GPT-3 marked](/teaching/ai-agentic/images/models-size-bands.svg)

| Size band (rough) | Parameters | Where it usually runs |
|---|---|---|
| Tiny (learning only) | thousands to millions | anywhere (our tiny GPT: 105,216) |
| Small (SLM) | ~1–10 billion | phone, laptop, one GPU |
| Medium | ~10–100 billion | one or a few server GPUs |
| Large | ~100 billion and above | many data-centre GPUs |

These bands are **rough** and keep moving: today's "small" model is often better than a "large" model from a few years ago.

---

## Foundation models

### The idea

The term **foundation model** was popularised by researchers at **Stanford in 2021**. It describes a model that is:

1. **Pre-trained once** on very broad data (expensive: weeks of GPUs), and then
2. **Adapted to many different tasks** (cheap: a prompt, or a small amount of extra training).

It is called a *foundation* because many applications are built on top of the same base, like many floors on one foundation.

![Hub-and-spoke diagram: one foundation model pre-trained on broad data is adapted into a chat assistant, coding helper, summariser, translator, ticket sorter and medical and legal tools](/teaching/ai-agentic/images/models-foundation-hub.svg)

> **Real-life example:** think of a graduate with a strong general degree. Their college years are the expensive pre-training. After that, a few months of extra training can turn them into a tax consultant, a teacher or a software tester. Nobody goes back to class 1 for each new job.

GPT-3, Llama, Claude and Gemini are all foundation models. So are big image and speech models: the idea is not limited to text.

### Ways to adapt a foundation model

| Method | What you do | Cost | Example |
|---|---|---|---|
| **Prompting** | Just describe the task in the input | Almost free | "Summarise this email in 3 bullet points" |
| **Fine-tuning** | Train a little more on your own examples | Low to medium | Train on 5,000 labelled support tickets |
| **Instruction tuning + RLHF** | Fine-tune on conversations and human preferences | Done by the model maker | Turns a base model into a chat assistant (Lecture 4) |

Prompting is the topic of the next part of the course.

### Base vs instruct vs reasoning models

When a company releases a model, it often comes in more than one flavour:

| Flavour | How it was made | How it behaves | Use it for |
|---|---|---|---|
| **Base model** | Pre-training only | Continues text. It does not "answer" you | Research, further fine-tuning |
| **Instruct / chat model** | Base + instruction tuning + RLHF | Follows instructions, answers politely | Everyday chat and tasks |
| **Reasoning ("thinking") model** | Instruct + extra training to work step by step | Writes out its working before the final answer | Maths, code, planning, tricky logic |

![A base model continues the text with more questions, an instruct model answers 114 rupees directly, and a reasoning model writes its working before answering 114 rupees](/teaching/ai-agentic/images/models-base-instruct-reasoning.svg)

You saw a base model in Lecture 10: GPT-2 answered "The capital of India is…" with "…the capital of the world", because it only continues text.

**Reasoning models** spend extra tokens "thinking" before they answer. The thinking is real output (Lecture 7: every token costs time and money), so they are **slower and more expensive**, but much better at multi-step problems. Many providers now offer a reasoning or "thinking" mode alongside their normal model.

> **Real-life example:** an instruct model is a friend who answers instantly from memory. A reasoning model is the friend who says "wait, let me work it out on paper" and is right more often on hard questions.

### Specialised (fine-tuned) models

Some models are fine-tuned for one field: **code models** for programming, and models adapted for **medical**, **legal** or **finance** text. In fields where mistakes are costly, their answers should still be checked by a human expert.

---

## Open vs closed models

This decides **who can download the model** and **where your data goes**.

| | Closed (API-only) | Open-weight | Fully open-source |
|---|---|---|---|
| **Can you download the weights?** | No | Yes | Yes |
| **Training data and code published?** | No | Usually not | Yes |
| **How you use it** | Send requests to the company's API | Run it on your own machine or cloud | Run it, study it, retrain it |
| **Examples (late 2026)** | e.g. OpenAI GPT, Anthropic Claude, Google Gemini | e.g. Meta Llama, Mistral, Alibaba Qwen, DeepSeek, Google Gemma, Microsoft Phi | e.g. AI2's OLMo |
| **Good for** | Top quality with no setup | Privacy, control, offline use, lower cost at scale | Research and learning |
| **Watch out for** | Data leaves your company, usage fees | You need GPUs and engineers; licences differ | Usually behind the best closed models |

Two important details:

- **"Open-weight" is not always "open-source".** You get the weights (the `.safetensors` files from Lecture 8), but often not the training data. Some licences also limit commercial use, so always read the licence.
- **The landscape changes every few months.** New model families appear and rankings change often. Learn the categories; don't memorise today's winner.

> **Real-life example:** a closed model is like eating at a restaurant: great food, no kitchen needed, but you can't take the recipe home. An open-weight model is like getting the recipe and cooking at home: more work, but full control over the ingredients.

---

## Three transformer shapes

All the language models in this course use the transformer blocks from Lectures 5 and 6. But they can be arranged in three ways:

![Comparison of encoder-only models like BERT for understanding, decoder-only models like GPT for generating text, and encoder-decoder models like T5 for translation](/teaching/ai-agentic/images/models-architectures.svg)

| Shape | How it reads | Best at | Example |
|---|---|---|---|
| **Encoder-only** | Sees the whole text, words before *and* after | Understanding: classifying, tagging, embeddings | BERT (2018) |
| **Decoder-only** | Left to right, with the causal mask (Lecture 5) | Generating text, chat | GPT and most chat LLMs |
| **Encoder-decoder** | Encoder reads the input, decoder writes the output | Turning one text into another: translation, summaries | T5 (2019), Whisper for speech |

Most chat LLMs today are **decoder-only**. Many large ones also use **Mixture of Experts (MoE)** layers (Lecture 8): the model has many expert feed-forward networks, but each token only uses a few of them, so a huge model runs at the cost of a smaller one.

### Masked vs autoregressive language models

The shape of a model decides which **guessing game** it is trained with. Lecture 4 showed the two games briefly. Here we compare them properly.

- An **autoregressive language model** predicts the **next token**, using only the tokens to its **left**. Then it adds that token and repeats. GPT and almost every chat LLM work this way. They are decoder-only, with the causal mask from Lecture 5.
- A **masked language model (MLM)** hides some tokens in the **middle** of the text, using a special `[MASK]` token, and predicts each hidden token from the words on **both sides**. BERT works this way. It is encoder-only, with no causal mask.

Both games are **self-supervised** (Lecture 4): the right answers are words cut out of real text, so no person has to label anything.

> **Analogy: the proofreader and the storyteller.** A proofreader gets a printed page with a few smudged words. To restore one, they read the whole line, before *and* after the smudge. A grandmother telling a bedtime story says one word at a time, and each word builds only on what she has already said.
> - **Proofreader restoring a smudge** → **masked LM** filling a `[MASK]`
> - **Storyteller adding the next word** → **autoregressive LM** generating the next token
>
> *Where it breaks:* the storyteller already has the whole plot in mind. A model only has the text so far and its training, and it decides one token at a time.

> **Real-life example: the third umpire and the live commentator.** In cricket, the third umpire replays the footage before and after the moment, then decides whether it was out. The live commentator must describe each ball as it happens, without knowing what comes next.
> - **Third umpire (sees both sides)** → **masked LM**
> - **Live commentator (left to right only)** → **autoregressive LM**

![Analogy diagram: a proofreader restoring a smudged word from both sides maps to a masked LM; a storyteller adding one word at a time maps to an autoregressive LM](/teaching/ai-agentic/images/models-masked-analogy.svg)

#### Worked example: one sentence, two games

Take the course's training sentence, "The cat sat on the mat" (6 tokens).

- **Masked game.** BERT hides about **15%** of the tokens. With 6 tokens that is about 1 token, say "sat". The model sees `The cat [MASK] on the mat` and must output "sat". The words on both sides help: "cat" says an animal acts, "on the mat" says where. **1 prediction** to learn from.
- **Autoregressive game.** GPT predicts at every position: "The" → "cat", "The cat" → "sat", and so on up to "The cat sat on the" → "mat". **5 predictions** to learn from, and none of them can see a later word.

![Masked LM sees The cat MASK on the mat and predicts sat from words on both sides, giving 1 prediction; autoregressive LM predicts the next word at each of 5 positions from the left only](/teaching/ai-agentic/images/models-masked-vs-autoregressive.svg)

*Notice the arrows: the masked model looks both ways at one gap, the autoregressive model only ever looks left, but learns at every position.*

> **To feel the scale:** in a 1,000-token document, the masked game hides about 150 tokens, so it gives about **150** predictions to learn from. The autoregressive game gives **999**, one at every position after the first. The same data teaches GPT-style models more per pass.

#### Why each one is good at its own job

| | Masked LM (BERT) | Autoregressive LM (GPT) |
|---|---|---|
| Training question | Fill the hidden word | Write the next word |
| Can each word see later words? | Yes, both sides | No, left side only |
| Learning signal per sentence | About 15% of tokens | Every token |
| Can write long new text? | Not well: it was never trained to write left to right | Yes: writing *is* its training game |
| Best at | Classifying, tagging, search and embeddings | Chat, writing, code, answering questions |
| Examples | BERT (2018), RoBERTa | GPT family and most chat LLMs |

Two "why" questions freshers usually ask:

- **Why can't BERT chat?** Chatting means writing new text from left to right. When BERT writes, there are no words on the right side yet, and it was trained to rely on them. It can fill one gap well, but it was never trained to write a long answer one word at a time.
- **Why is "both sides" useful at all?** Take "I went to the bank to fish." The word "bank" means a riverbank only because of "fish", which comes **after** it. A masked model can use "fish" when it builds the meaning of "bank". A GPT-style model cannot, at the position of "bank". It only sees "I went to the bank".

The third shape, **encoder-decoder** (T5), plays a mix of the two games: the encoder reads text with some spans hidden, and the decoder writes the missing spans left to right.

> **Common mistake:** thinking that "masked" in BERT and the "causal mask" in GPT are the same thing. The **causal mask** (Lecture 5) is a rule inside attention that **hides future words**. **Masked language modelling** is a **training game** that hides words in the **input** and asks the model to guess them. GPT uses a mask, but it is *not* a masked language model.

Today almost all chat LLMs are autoregressive, because writing is the job people want and the autoregressive game trains it directly. Masked models are still widely used behind the scenes: many embedding models that power search are built on BERT-style encoders (more on embeddings below).

> **Key idea:** masked models fill gaps using both sides, so they understand text well. Autoregressive models predict the next word from the left, so they write text well. Chat LLMs are autoregressive.

---

## Models for images, video and audio

### Image understanding (vision models)

These models **look at** an image and say what is in it: "cat", "a broken screen", "a cricket match".

- Older vision models used **CNNs** (convolutional neural networks), which slide small filters over the picture to find edges, then shapes, then objects.
- Newer ones often use a **Vision Transformer (ViT)**: cut the image into small square **patches**, treat each patch like a word, and run a transformer over them. A 224 × 224 pixel image cut into 16 × 16 patches gives 14 × 14 = **196 patches**.

> **Real-life example:** face unlock on your phone, quality checks on a factory line, and reading number plates at a toll gate all use vision models.

### Image generation: diffusion models

**Diffusion models** create images from a text prompt. They power most popular text-to-image tools (e.g. Stable Diffusion and Google's Imagen).

The idea is surprisingly simple:

1. **Training:** take millions of real images with captions. Add random noise to each one, and train the model to **guess the noise** that was added. (The model learns this with the same loss → backprop loop from Lecture 4.)
2. **Generating:** start from **pure random noise**. Ask the model "what noise is in here, given the prompt *a sun over snowy mountains*?" Remove a little of that noise. Repeat for dozens of steps until a clean image appears.

![Five images going from random noise to a picture of a sun over snowy mountains, and the four training steps: take an image, add noise, guess the noise, adjust](/teaching/ai-agentic/images/models-diffusion.svg)

> **Real-life example:** it's like a sculptor who sees a rough block of stone and removes a little at a time until a statue appears. The prompt tells the sculptor what statue to carve.

Many modern image models do the denoising in a smaller, compressed version of the image (called *latent diffusion*) to save compute. Before diffusion became popular, the main approach was **GANs** (Generative Adversarial Networks, 2014), where one network draws and another judges. GANs are still used, but diffusion models are now more common for text-to-image.

### Video generation

Video models create short clips from a prompt or an image (e.g. OpenAI's Sora and Google's Veo). Most use diffusion over **many frames at once**.

The hard part is **consistency over time**: the same person must keep the same face and clothes from frame to frame, and objects must move in physically sensible ways. That is why video models need much more compute than image models, and why clips are usually short.

### Audio models

| Type | Input → output | Real-life example |
|---|---|---|
| **Speech-to-text (STT)** | Audio → text | Meeting captions, voice typing (e.g. OpenAI's Whisper) |
| **Text-to-speech (TTS)** | Text → audio | Screen readers, announcements, voice bots |
| **Music and sound** | Text → music or sound effects | Background music for a video |
| **Voice cloning** | A short voice sample → new speech in that voice | Dubbing (and, sadly, scam calls; always verify) |

---

## Multimodal models

A **multimodal** model works with **more than one kind of data**: for example text **and** images, or text, images **and** audio.

How can one model read both a photo and a sentence? The trick is the same "table of vectors" from Lecture 3:

1. Cut the image into **patches** and turn each patch into a vector (like a word embedding).
2. Turn the question into word tokens and vectors as usual.
3. Put **all the rows in one table** and run the transformer. Attention lets a word like "total" look directly at the patch that shows ₹340.

![A photo of a receipt is cut into patches that become vectors, joined with the question's word tokens in one table, and a multimodal LLM answers that the total is 340 rupees](/teaching/ai-agentic/images/models-multimodal.svg)

> **Real-life examples:** take a photo of a restaurant bill and ask "how much should each of 4 friends pay?"; upload a chart and ask "what is the trend?"; show a screenshot of an error and ask "how do I fix this?"; or have a voice conversation with an assistant.

Many newer models are moving towards **any-to-any**: text, images and audio in, and text, images and audio out, all from one model.

### Embedding models (a short preview)

An **embedding model** turns a whole sentence, document or image into **one vector** of numbers. Texts with similar meaning get similar vectors, so you can search by meaning instead of exact words: searching for "laptop won't turn on" can find a help article titled "computer not starting". These models are the heart of search and of RAG, which we cover in the next part of the course.

---

## Which model is best?

There is **no single best model**. The right question is: *best for which job, at what cost, under which limits?*

![Table matching jobs to model types, for example chat to an instruct LLM, posters to an image diffusion model, meeting transcription to speech-to-text, and offline use to a small language model](/teaching/ai-agentic/images/models-which-job.svg)

| Job | Model type | What to look for |
|---|---|---|
| Chatbot, emails, answering questions | Instruct LLM | Quality, cost, tone |
| Coding help | LLM that is strong at code | Does the code run and pass tests? |
| Hard maths, planning, tricky logic | Reasoning model | Accuracy vs extra time and cost |
| Summarising a long PDF | LLM with a large context window | Context window size, price per token |
| Reading bills, charts, screenshots | Multimodal LLM | Image input support, accuracy |
| Posters, product images | Image diffusion model | Style, text inside images, licence |
| Short video clips | Video generation model | Consistency, clip length, cost |
| Transcribing a meeting | Speech-to-text model | Accents and Indian languages |
| Translating | LLM or translation model | Quality in *your* language pair |
| Running on a phone or offline | Small language model (quantized) | Size, speed on the device |
| Private company data | Open-weight model you host yourself | Licence, your own GPUs |
| Sorting 1 lakh support tickets cheaply | Small model or embedding model | Cost per item, speed |

### The trade-offs to compare

| Dimension | The question to ask |
|---|---|
| **Quality** | Does it give correct, useful answers for *my* task? |
| **Cost** | Price per million input and output tokens, or GPU cost if self-hosted |
| **Speed (latency)** | Time to first token and tokens per second (Lecture 7) |
| **Context window** | Can it read my whole document at once? |
| **Modalities** | Does it accept images, audio, files? |
| **Privacy** | Where does my data go? Is that allowed for my company or country? |
| **Licence** | Can I use it commercially? |
| **Size** | Will it fit on the device or GPU I have? |

### How to compare models honestly

1. Use public **leaderboards and benchmarks** only as a starting point to shortlist 2–3 models.
2. Collect **20–50 real examples** from your own task (real emails, real tickets, real questions).
3. Run every shortlisted model on them and compare: quality, cost and speed.
4. Pick the **cheapest model that is good enough**, not the most famous one.

> **Real-life example:** you don't buy the most expensive phone because it tops a review chart. You check the camera, battery and price against how *you* use a phone. Choosing a model works the same way.

---

## Glossary: every term in one place

| Term | Meaning in one line |
|---|---|
| **Parameters** | The learned numbers inside a model (weights). More parameters, more capacity |
| **Token** | A small piece of text (or an image patch) the model reads and writes |
| **Context window** | The maximum number of tokens the model can see at once |
| **Inference** | Running a trained model to get an answer (no learning) |
| **Latency** | How long you wait for the answer |
| **Language model (LM)** | A model that predicts text |
| **LLM** | A language model with billions of parameters trained on huge data |
| **SLM** | A small language model (~1–10B) that runs on a phone, laptop or one GPU |
| **Foundation model** | A large model pre-trained once on broad data, then adapted to many tasks |
| **Base model** | A pre-trained model that only continues text |
| **Instruct / chat model** | A base model tuned to follow instructions and chat |
| **Reasoning model** | A model trained to work step by step before answering |
| **Fine-tuning** | Training an existing model a little more on your own examples |
| **Open-weight** | You can download the weights; training data is usually not shared |
| **Closed model** | Only available through the maker's API |
| **Quantized** | Weights stored with fewer bits to save memory (Lecture 8) |
| **MoE (Mixture of Experts)** | Many expert sub-networks; each token uses only a few |
| **Encoder / decoder** | Transformer parts for understanding (encoder) and generating (decoder) |
| **Autoregressive LM** | Predicts the next token from the tokens to its left, then repeats (GPT) |
| **Masked LM (MLM)** | Hides some tokens with `[MASK]` and predicts them from both sides (BERT) |
| **Multimodal** | Works with more than one kind of data: text, images, audio |
| **Vision Transformer (ViT)** | A transformer that reads an image as a grid of patches |
| **Diffusion model** | Creates images or video by removing noise step by step |
| **GAN** | An older image generator: one network draws, another judges |
| **Embedding model** | Turns a text or image into one vector, used for search |
| **STT / TTS** | Speech-to-text and text-to-speech |

---

## Key takeaways

- A **language model** predicts text. An **LLM** is large in parameters, data and compute. An **SLM** is small enough for a phone or laptop.
- A **foundation model** is pre-trained once on broad data and adapted to many jobs, by prompting or fine-tuning.
- Models come as **base** (continues text), **instruct** (follows instructions) and **reasoning** (thinks step by step: slower, better on hard problems).
- **Closed** models are used through an API. **Open-weight** models can be downloaded and run privately; always check the licence.
- Transformers come in three shapes: **encoder-only** (understand), **decoder-only** (generate, most chat LLMs) and **encoder-decoder** (translate).
- **Masked LMs** (BERT) fill hidden words using both sides and are good at understanding. **Autoregressive LMs** (GPT) predict the next word from the left and are good at writing. Chat LLMs are autoregressive.
- **Diffusion models** make images and video by removing noise step by step. **Multimodal** models turn images and audio into tokens and read them alongside text.
- There is **no single best model**. Start from the job, compare quality, cost, speed, context, privacy and licence, and test on your own examples.
- That completes the **basics**. In the next part of the course we learn to **talk to models well (prompting)**, give them **our own knowledge (embeddings and RAG)**, and finally build **agents**: a model plus **tools** plus a **loop** that keeps going until the job is done.

---

**Next:** before moving on, **Lecture 12** explains why the Transformer is built the way it is: a 2017 translation model with a reader and a writer, why GPT kept only the writer, and what training turned GPT-3 into ChatGPT.
