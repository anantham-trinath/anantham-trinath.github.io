# Lecture template

Copy this skeleton. Keep the section order. Headings may be renamed to fit the topic, but every **bolded** part must exist.

````markdown
---
tags: [course-code, topic, subtopic, basics]
date: YYYY-MM-DD
---
# <Title: plain words, no jargon a fresher can't read>

**Description:** <One or two sentences: what the reader will understand, plus the hook (running example, the thing they'll build). This feeds the course index card.>

<Hook paragraph, 3-5 sentences: a real situation the reader recognises, then the question this lecture answers.>

> **In one line:** <The whole lecture in one sentence a fresher could repeat to a friend.>

**By the end of this lecture you can:**
- <Outcome 1: a verb they can do, e.g. "explain", "calculate", "draw", "run">
- <Outcome 2>
- <Outcome 3>

**You need:** <Lecture N (topic), Lecture M (topic)>, or "Nothing. This is a starting point."

---

## Why should I care?

<The real problem this solves. What breaks or is impossible without it. Tie to something they use: ChatGPT, UPI, WhatsApp, Swiggy, IRCTC.>

---

## Part A: <Concept 1>

<Intuition in 2-4 short paragraphs. Start concrete, end with the general idea.>

> **Analogy: <short scene name>.** <Scene in 2-4 sentences.>
> - **<thing in scene>** → **<concept part>**
> - **<thing in scene>** → **<concept part>**
>
> *Where it breaks:* <one sentence on what the analogy gets wrong.>

> **Real-life example: <scene name>.** <Second analogy from a different domain, same structure.>

<Precise definition: the actual mechanism, with the term bolded and defined.>

![<Alt text: a full sentence describing what the diagram shows, including key numbers>](/teaching/<course>/images/<prefix>-<name>.svg)

*<Caption, optional but recommended: "Notice how ...", in italics.>*

### Worked example

<Step-by-step with the running example and small real numbers. Show shapes/units. Use a table or a `text` code block for arithmetic.>

> **Key idea:** <One-sentence takeaway for Part A.>

---

## Part B: <Concept 2>
<Same pattern as Part A.>

---

## Part C: <Putting it together / end-to-end walkthrough>

<Follow the running example through the whole pipeline, step by step, ideally with a numbered list + one overview diagram.>

---

## Try it yourself (optional, when code helps)

<Short runnable Python. State how to run it and paste the REAL output you got.>

```python
# file: <name>.py (download: /teaching/<course>/code/<name>.py)
...
```

```text
<real output>
```

---

## Common confusions

| People think… | Actually… |
|---|---|
| <misconception> | <correct idea, one or two sentences> |

<3-5 rows. Each comes from the fresher-eye pass.>

---

## Key takeaways

- <5-8 bullets. Each a full sentence. Bold the key term. Together they re-teach the lecture.>

---

## Check yourself

1. <Recall question>
2. <Understanding question: "why", "what would happen if">
3. <Calculation using the worked example's method with new numbers>
4. <Analogy question: "In the X analogy, what plays the role of Y?">
5. <Transfer question: apply it to a new situation>

### Answers

1. <Short answer with one-line reason>
...

---

**Next:** In **Lecture N+1** we <one sentence that hands off to the next topic>.
````

## Callout labels (house set)

These are the labels already used across the site. Use exactly these, as blockquotes starting with the bold label:

| Label | Use for |
|---|---|
| `> **In one line:**` | Once, right after the hook |
| `> **Analogy:**` / `> **Analogy: <scene>.**` | Analogies (primary) |
| `> **Real-life example:**` / `> **Real-life example: <scene>.**` | Second/third analogy, or a real product that uses the idea |
| `> **Key idea:**` | End of each Part |
| `> **Rule of thumb:**` | A practical heuristic |
| `> **Tip:**` | Practical how-to advice |
| `> **Common mistake:**` | One specific mistake inline (the table collects the rest) |
| `> **To feel the scale:**` | Making huge/tiny numbers feel real |
| `> **Security warning:**` | Anything security-sensitive |

Rules: never two callouts with no prose or image between them, unless they are the 2-3 analogies for one concept (those may stack). Keep each callout under ~80 words.

## Tone and language rules

- Write to "you". Friendly and direct, never childish.
- Sentences ≤ ~20 words on average. Paragraphs ≤ 4 sentences.
- Define on first use: "**Softmax** turns a list of scores into percentages that add up to 100%."
- Acronyms: expand on first use: "Time To First Token (**TTFT**)".
- Prefer the concrete number over the adjective: "175 billion knobs", not "a huge number of".
- Each math symbol gets a plain-English reading next to it: "`q · k` (the dot product: multiply matching numbers and add them up)".
- Use the Indian number system only when it helps (lakh/crore) and always give the international form too.
- Banned words: simply, just, obviously, clearly, trivially, easy, of course, as everyone knows.
- No dangling "this/it" at the start of a paragraph. Name the thing.

## Depth rules (deep but simple)

- Show the real mechanism, not only its name. If the lecture says "the model adjusts the weights", it must show how (gradient → small step → new weight, with numbers).
- Always state **shapes** for arrays: "a table of 5 rows (tokens) × 768 numbers".
- Always state **where data comes from and where it goes next**.
- For every "it's expensive / fast / big" claim, give the number or the n × n reasoning.
- Explain at least one "what would go wrong without this?" per core concept.

## Front matter

- `tags`: lowercase kebab, 3-6 tags, first one the course topic.
- `date`: today's date in `YYYY-MM-DD`.
- Optional `description` key overrides the `**Description:**` line. Prefer the line.
