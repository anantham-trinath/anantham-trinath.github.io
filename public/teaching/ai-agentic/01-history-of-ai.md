---
tags: [history, ai, machine-learning, transformers, agents]
date: 2026-12-19
---
# History of AI

**Description:** How AI grew from a 1943 idea about neurons to today's AI agents, told in four simple eras.

AI did not appear overnight with ChatGPT. It has been growing for over 80 years. The easiest way to understand it is in **four eras**. In each era, people found a new answer to one question: *"How do we make a machine smart?"*

| Era | Years | How machines became "smart" |
|---|---|---|
| 1. Symbolic | 1943 – 1970s | Humans wrote logic step by step |
| 2. Rule-based | 1970s – 1990s | Humans wrote IF–THEN rules from experts |
| 3. Machine Learning | 1990s – 2011 | Machines learned patterns from data |
| 4. Deep Learning & Agents | 2012 – today | Machines learn from huge data, understand language and take actions |

**One analogy for all four eras:** imagine teaching a child to recognise a **cat**.

| Era | How you teach |
|---|---|
| 1. Symbolic | You write a logical definition of "cat" and hope it covers every cat |
| 2. Rule-based | You give a rulebook: *IF it has whiskers AND pointy ears AND says "meow" THEN cat* |
| 3. Machine Learning | You show 1,000 labelled photos, but **you** point out what to look at (ears, whiskers, fur) |
| 4. Deep Learning | You show millions of photos and the child works out **by itself** what makes a cat a cat |

---

## Era 1 — The Symbolic Era (1943 – 1970s)

**Big idea:** Thinking is just logic. If we write the right logic, a machine can think.

### Major milestones

| Year | Milestone |
|---|---|
| 1943 | **Artificial neuron** — Warren McCulloch and Walter Pitts describe a simple maths model of a brain cell. Every neural network today grew from this idea. |
| 1950 | **Turing Test** — Alan Turing asks *"Can machines think?"* and suggests a test: if you chat with a machine and can't tell it from a human, call it intelligent. |
| 1956 | **Birth of AI** — the Dartmouth workshop makes AI a field of study. John McCarthy coined the name *Artificial Intelligence* for it. |
| 1958 | **Perceptron** — Frank Rosenblatt builds one of the first machines that could *learn* from examples. |
| 1966 | **ELIZA** — the first famous chatbot. It only matched patterns, but many people felt it understood them. |

**Contribution to AI:** The basic ideas: the artificial neuron, learning from examples, and AI as a field of study.

**Contribution to society:** Very little in daily life yet. It mostly stayed in research labs. Big promises were not met, so funding was cut in the mid-1970s (the first **"AI Winter"**).

---

## Era 2 — The Rule-Based Era (1970s – 1990s)

**Big idea:** Don't try to make a machine smart at everything. Make it an expert in **one** job by writing down an expert's knowledge as rules.

```text
IF   patient has fever
AND  blood test shows bacteria
THEN suggest antibiotic X
```

These programs were called **Expert Systems**.

### Major milestones

| Year | Milestone |
|---|---|
| 1970s | **MYCIN** (Stanford) — suggested antibiotics for blood infections, about as well as specialist doctors in tests. It was never used on real patients. |
| 1980 | **XCON** — checked and configured computer orders for the company DEC, saving it millions of dollars a year. |
| 1997 | **Deep Blue beats Garry Kasparov** — IBM's computer defeats the world chess champion, by checking about 200 million chess positions per second with expert-written scoring rules, not by learning like today's AI. |

**Contribution to AI:** Showed AI can be useful in business. It also taught a key lesson: rules **break** when a situation comes up that nobody wrote a rule for, and thousands of rules become too costly to maintain. That disappointment led to a second **AI Winter** in the late 1980s.

**Contribution to society:** First real use in companies (banking, medicine, manufacturing). Deep Blue made the whole world talk about AI.

> **Real-life example:** a rule-based spam filter says *IF the email contains "lottery" THEN spam*. Spammers simply write "l0ttery" and the rule fails. Era 3 fixed this by learning from examples instead.

---

## Era 3 — The Machine Learning Era (1990s – 2011)

**Big idea:** Stop writing rules. **Give the machine lots of examples and let it learn the rules itself.** The internet gave us the data to do this.

### Real-life problems it solved

| Problem | What ML does |
|---|---|
| **Spam filter** | Learns which emails are spam from millions of examples marked "spam" or "not spam" |
| **Fraud detection** | Flags unusual credit-card transactions |
| **Recommendations** | "Customers who bought this also bought…" (Amazon, Netflix) |
| **Handwriting reading** | Banks read the amounts on cheques automatically |
| **Search engines** | Rank the best pages first |

### Famous algorithms (just know the names for now)

- **Linear & Logistic Regression** — predict a number or a yes/no
- **Decision Trees & Random Forest** — learn a flowchart of questions
- **Naive Bayes** — classic spam filter
- **Support Vector Machine (SVM)** — draws the best line between two groups
- **k-Means** — groups similar things together

### Major milestones

| Year | Milestone |
|---|---|
| 2006 | **Netflix Prize** — $1 million to whoever could improve Netflix's movie recommendations by 10%. A team won it in 2009. |
| 2009 | **ImageNet** — a huge library of labelled images (now over 14 million), the fuel for the next era. |
| 2011 | **Siri** launches on the iPhone — a voice assistant in millions of pockets. |

**Contribution to AI:** Moved AI from *hand-written rules* to *learning from data*. This is still the foundation of AI today.

**Contribution to society:** AI quietly entered everyday life: cleaner inboxes, safer payments, better search and shopping recommendations.

---

## Era 4 — Deep Learning, Transformers & Agents (2012 – today)

**Big idea:** Use very large **neural networks** (deep learning) with huge data and powerful GPUs. The machine learns the important patterns by itself: seeing, listening, reading, writing, and now **doing tasks**.

### Major milestones

| Year | Milestone |
|---|---|
| 2012 | **AlexNet** — deep learning wins the ImageNet image recognition challenge by a big margin. The deep learning boom begins. |
| 2016 | **AlphaGo** (DeepMind) beats Lee Sedol, one of the world's best players, at Go, a game far harder than chess. |
| 2017 | **Transformer** ("Attention Is All You Need", Google) — a new design that works out which words in a sentence relate to each other. Almost every modern LLM is built on it. |
| 2020 | **GPT-3** (OpenAI, 175 billion parameters) — writes essays, code and answers from a simple prompt. |
| 2022 | **ChatGPT** (launched 30 November) — about 100 million users in 2 months. AI goes mainstream. |
| 2023 → | **AI Agents** — LLMs that don't just answer but **act**: search the web, use tools, write and run code, finish multi-step tasks. |

**What is "attention"?** When reading a sentence, the model asks for each word: *"which other words matter for me?"* It is like how you read: when you see "it", your eyes glance back to find what "it" means.

```text
"The dog didn't cross the road because it was tired."
attention links "it" → "dog"  (not "road")
```

**Contribution to AI:** Machines can now understand and generate language, images, audio and code, and work as agents that complete tasks.

**Contribution to society:** Chatbots, voice assistants, translation, self-driving research, medical image analysis, coding assistants. AI is now a daily tool for students and professionals.

---

## The road to ChatGPT: what they planned vs what happened

Most people assume ChatGPT was the plan all along: someone decided to build a chatbot, and built it. The real story is different. Each team solved one narrow problem, and each time the tool turned out to do much more than planned. The next team then made that surprise its goal.

So what was the **first** motive: language tasks (NLP), a chatbot, or writing code? Here is each step, with what the builders aimed at and what actually happened.

| Year | Step (who) | What they aimed at | What actually happened |
|---|---|---|---|
| 2014 | **Attention** (Google and Montreal researchers) | Better **translation** of long sentences | Became the core idea of every modern LLM |
| 2017 | **Transformer** (Google) | Faster, better **translation** (English → German and French) | Became the base of almost every modern AI model |
| 2018 | **GPT-1** (OpenAI) | **NLP tasks** like "is this review positive?", with fewer hand-labelled examples | Showed that learning from plain text first is the key step; gave us the name GPT |
| 2018 | **BERT** (Google) | **Understanding** text | Improved Google Search |
| 2019 | **GPT-2** (OpenAI) | Do tasks **without** being trained for each one | Wrote summaries when an article ended with "TL;DR:"; released in stages over fake-news fears |
| 2020 | **GPT-3** (OpenAI) | Test what happens when the model is **much bigger** | Learned new tasks from 2-3 examples in the prompt |
| 2021 | **Codex** (OpenAI) | Turn GPT-3's accidental **code** skill into a tool | GitHub Copilot |
| 2022 | **InstructGPT** (OpenAI) | Make the model **follow instructions** instead of rambling | The training recipe for ChatGPT |
| Nov 2022 | **ChatGPT** (OpenAI) | A free **research preview** to collect feedback | 1 million users in 5 days, about 100 million in 2 months |

![Five stages from 2014 to 2022: translate, understand, any task, code, chat; each card shows what the builders aimed at above and what surprised them below, ending with 100 million users for ChatGPT](/teaching/ai-agentic/images/road-motive-shift.svg)

*Notice that each "surprise" becomes the next stage's "aimed at".*

**Short answer:**
- The **Transformer's** first motive was **machine translation**, to make Google Translate faster and better.
- **GPT's** first motive was **NLP tasks** with less labelled data. OpenAI's long-term mission was general AI, and GPT was one research path toward it.
- **Code** was a side effect. GPT-3 could write a little code because the internet contains code; Codex made it a goal in 2021.
- The **chatbot** was the **last** step (2022), not the first.

### Three surprises worth remembering

**1. The "sentiment neuron" (2017).** OpenAI trained a network on about 82 million Amazon reviews with one job: guess the next letter. Nobody told it which reviews were positive or negative. Afterwards, researchers found one number inside it that tracked exactly that. Guessing the next piece of text had taught it the mood of a review for free. That hint led to GPT.

**2. The model grew about 1,500 times in two years.** A model's **parameters** (also called **weights**) are the adjustable numbers it learns (Lecture 2 shows how). GPT-1 had 117 million; GPT-3 had 175 billion.

![Bar chart on a linear scale: Transformer base 65 million parameters, GPT-1 117 million, GPT-2 1.5 billion, GPT-3 175 billion; the first three bars are slivers next to GPT-3](/teaching/ai-agentic/images/road-scale.svg)

**3. The preview that became the product.** OpenAI's launch post said it was releasing ChatGPT to get users' feedback and learn its strengths and weaknesses. Google had chat models too (Meena in 2020, LaMDA in 2021) but kept them internal. ChatGPT, released as a test, started the AI boom.

> **Real-life example: the Post-it note.** In 1968 a 3M scientist tried to make a very strong glue and made a weak one that peeled off cleanly. Years later a colleague used it for bookmarks that didn't fall out, and it became the Post-it note.
> - **The strong glue they wanted** → **a better translation model, or a text predictor for NLP tasks**
> - **The weak glue's unexpected use** → **writing code, then chatting**
>
> *Where it breaks:* the weak glue was a failure; the Transformer and GPT worked as planned and *also* did more.

> **Real-life example: WhatsApp's first version.** WhatsApp launched in 2009 as an app for showing a **status** next to your name ("at the gym", "battery low"). People began using statuses to message each other, and messaging became the whole product.
> - **Status app (the plan)** → **ChatGPT as a feedback preview**
> - **Messaging took over** → **chat became the main way people use AI**
>
> *Where it breaks:* WhatsApp was redesigned around messaging; ChatGPT's chat format was planned, only its success was a surprise.

> **Key idea:** nobody set out in 2017 to build ChatGPT. A translation model became a text predictor for language tasks, which surprised everyone by doing many tasks, writing code and finally chatting. Lecture 12 opens up the machines behind this story: why the Transformer has two halves and why GPT kept only one.

---

## The big picture

```text
1943          1956         1970s–80s        1990s–2000s        2012          2017         2022 →
  │             │              │                 │               │             │             │
Neuron ──► AI is born ──► Expert rules ──► Machine Learning ──► Deep ──► Transformers ──► ChatGPT
                                                               Learning                    & Agents
```

## Key takeaways

- The idea of AI is **80+ years old**. The artificial neuron came in **1943**.
- Each era changed **who teaches the machine**: programmers → experts → data (with humans choosing what to look at) → huge data, where the machine finds the patterns itself.
- **Machine Learning** brought AI into daily life (spam filters, recommendations).
- The **Transformer (2017)** made ChatGPT and today's LLMs possible.
- Nobody planned ChatGPT. The Transformer was built for **translation**, GPT for **NLP tasks**; **code** and **chat** came later as surprises.
- **AI Agents** are the newest step: AI that doesn't just talk, it **gets work done**. That's what the rest of this course is about.
- Next: before opening up ChatGPT, we learn the words and the building block behind all of it: **AI vs ML vs Deep Learning**, and how a **neural network** actually works.
