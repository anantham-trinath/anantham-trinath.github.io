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
- **AI Agents** are the newest step: AI that doesn't just talk, it **gets work done**. That's what the rest of this course is about.
- Next: before opening up ChatGPT, we learn the words and the building block behind all of it: **AI vs ML vs Deep Learning**, and how a **neural network** actually works.
