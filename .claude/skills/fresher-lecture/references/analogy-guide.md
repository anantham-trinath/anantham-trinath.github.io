# Analogy guide

An analogy is a bridge, not decoration. A fresher should be able to **predict** something about the concept from the analogy alone. If they can't, the analogy is too vague.

## The rule: 2-3 analogies per core concept

A **core concept** is anything the lecture's outcomes depend on (e.g. attention, KV cache, backpropagation, a process, a cache eviction policy). For each one:

1. **Analogy 1, structural:** captures *how the parts relate* (who asks, who answers, what flows where).
2. **Analogy 2, different domain:** a second everyday world that reinforces it and catches readers the first one missed.
3. **Analogy 3 (optional), behaviour or scale:** shows *why it matters* (cost, speed, failure), or what happens at scale.

Minor terms (a single step or a parameter) need one analogy or real-life example.

## Anatomy of a good analogy callout

```markdown
> **Analogy: the railway reservation chart.** Before a train leaves, IRCTC prints a chart: every seat number with one passenger's name. The TTE doesn't search the whole train; they look up seat 42 directly.
> - **Seat number** → **memory address**
> - **Passenger** → **the value stored there**
> - **The chart** → **the page table**
>
> *Where it breaks:* a real page table has several levels, like a chart of charts.
```

Must have:
- **Scene name** in bold after the label, so readers can refer back to it ("remember the railway chart?").
- **Scene:** 2-4 sentences, concrete, with people and objects, present tense.
- **Mapping:** explicit `thing → concept` bullets (2-4 of them). This is the part most analogies forget.
- **Where it breaks:** one honest line. It stops readers over-extending the analogy and builds trust.

The second and third analogies can be shorter (scene + 2 mappings), but the mapping is never optional.

## Domain bank (pick different domains for one concept)

| Domain | Good for |
|---|---|
| Classroom, exams, tuition, notes | learning, training, testing, memorising vs understanding |
| Cricket (batting order, scoreboard, DRS, field placement) | sequences, scoring, decisions, specialised roles |
| Kitchen, restaurant, chai stall, tiffin | pipelines, parallel work, preparation vs serving, queues |
| Railways, IRCTC, metro, traffic signals | scheduling, routing, addresses, queues, congestion |
| Post office, courier, dabbawalas | messages, addressing, protocols, delivery guarantees |
| Bank, UPI, ATM, ledgers | transactions, consistency, authentication, logs |
| Library, textbook, contents page | indexes, lookup, storage layout, caching |
| Shop, kirana, warehouse, godown | inventory, caching, stock vs demand |
| Hospital, doctors, specialists | routing to experts, triage, mixture-of-experts |
| WhatsApp, phone, contacts, typing… | streaming, notifications, real-time, sync |
| Music mixing desk, radio dial | many parameters, tuning, noise |
| Office, manager, team, interviews | delegation, selection, agents and tools |

## Quality bar: reject an analogy if…

- It needs its own explanation (quantum anything, niche hobbies, foreign-only references).
- It maps only the name, not the mechanism ("attention is like paying attention").
- It quietly teaches something false and has no "where it breaks" line.
- It clashes with the course's existing analogy for the same concept (check the ledger).
- It's the same domain as the other analogy for that concept.
- It's culturally narrow or could exclude someone (religion, caste, politics, gender stereotypes).

## Consistency across a course

- The ledger (`ledgers/<course>.md`) lists every established analogy. When a later lecture revisits a concept, **refer back** ("Remember the classroom from Lecture 5? …") instead of inventing a new one, then add new analogies only if they expand the picture.
- Once a domain is tied to a concept (classroom = attention), don't reuse the same scene for a different concept in the same course.

## Analogy diagrams

At least one per lecture: the everyday scene on the left, the technical version on the right, the same colours on both sides for matching parts, and dashed connector lines labelled with the mapping. See `diagram-guide.md`.
