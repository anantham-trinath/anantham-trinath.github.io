---
name: fresher-lecture
description: Write, extend or review a teaching lecture or course on this site (public/teaching/<course>/NN-slug.md) for freshers. Use whenever the user gives a topic to teach, asks for a new lecture or course, asks to deepen, fix, renumber or review an existing lecture, or says "make this easier for freshers". Produces deep-but-simple markdown lectures with 2-3 analogies per core concept in highlighted callouts, step-by-step hand-built SVG diagrams, verified worked examples, optional runnable code, recap and self-check, then wires it into the site and verifies it renders.
---

# Fresher Lecture

Turn a topic into a lecture a fresher (fresh graduate, no ML/systems background) can follow **without a teacher in the room**, while still going deep enough to understand how the thing really works.

**Promise to the reader:** every new idea arrives as (1) a familiar picture, (2) a precise definition, (3) a diagram, (4) a worked example with real numbers, (5) a one-line takeaway. Nothing is hand-waved; nothing is assumed.

Read the references as you reach each phase. Don't load them all up front.

| File | Read when |
|---|---|
| `references/lecture-template.md` | Phase 3, writing the markdown |
| `references/analogy-guide.md` | Phase 2, designing analogies |
| `references/diagram-guide.md` | Phase 4, drawing SVGs |
| `references/quality-checklist.md` | Phase 6, before calling it done |
| `ledgers/<course>.md` | Phase 1, always (create it if missing) |
| `scripts/svg_kit.py` | Phase 4, import it for every diagram |
| `scripts/check_lecture.mjs` | Phase 6, run on every lecture touched |

## Repo facts (this site only)

- Lectures: `public/teaching/<course-slug>/NN-kebab-title.md`. `NN` (01, 02…) sets order. Course meta: `_course.md` (front matter `order`, `code`; `# Title`; one-paragraph description).
- Images: `public/teaching/<course>/images/<prefix>-<name>.svg`, referenced as `/teaching/<course>/images/...` (absolute, leading slash).
- Code downloads: `public/teaching/<course>/code/...`, linked as `/teaching/<course>/code/file.py`.
- Renderer: `react-markdown` + `remark-gfm` + `rehype-highlight` (`src/components/teaching/LectureMarkdown.tsx`). **No raw HTML** (no `<details>`, no `<div>`), no mermaid, no custom directives. Use GFM only: blockquote callouts, tables, fenced code with a language, task lists, footnotes.
- Index: `node scripts/teaching-index.mjs` (also runs inside Vite dev/build). Static pages: `npm run build && npm run prerender`.
- Lecture cross-references in prose use unpadded numbers: "Lecture 3", never "Lecture 03".

## Workflow

Track phases with the todo tool. Do not skip phases for "small" lectures.

### Phase 0: Frame (ask only if genuinely unclear)

Settle, from the request and the course so far:
- **Course** (existing slug or a new one) and **position** (append, or insert at N which means renumbering, see below).
- **Learning outcomes**: 3-5 "By the end you can…" statements. Each must be testable by a self-check question.
- **Prerequisites**: which earlier lectures this builds on. Anything not yet taught must be taught here or linked.
- **Depth**: default is "deep but simple", explaining the real mechanism with real numbers, not a marketing overview.

If the topic is too big for one 12-18 minute read (more than ~4 core concepts), propose a split into multiple lectures before writing.

### Phase 1: Research and fresher-eye analysis

1. Read `ledgers/<course>.md`: established analogies, canonical facts, colour map, running example. Read the previous lecture's ending and the next lecture's opening, if they exist.
2. Get facts right. Use primary sources (papers, official docs) for any number, date, name or API. Write down each fact you will use with where it came from. Uncertain → say "about", or leave it out.
3. **Fresher-eye pass** (the core of this skill). For each concept, write down in scratch notes:
   - Words a fresher won't know → define each on first use.
   - The "why?" questions a fresher would ask → answer each in the text.
   - The likely misconception → becomes a "Common confusion" entry.
   - The hidden step experts skip (shapes, units, where data comes from, what happens before and after) → make it explicit.
4. Order concepts so each one only needs what came before it. Draw a dependency list; no forward references except "we'll see this in Lecture N".
5. Pick **one running example** that threads through the whole lecture (e.g. "The capital of India is" → "New Delhi"). Reuse the course's running example if one exists.

### Phase 2: Analogies (2-3 per core concept)

Follow `references/analogy-guide.md`. Summary:
- Every **core concept** gets **2-3 analogies from different everyday domains**, each in its own callout. Minor terms get at least one analogy or real-life example.
- Each analogy has a scene, an explicit mapping (thing → concept), and a "where it breaks" line.
- Reuse the course's established analogy for a concept it already covers. Don't invent a competing one. Record every new analogy in the ledger.
- Prefer Indian everyday context (cricket, chai stall, IRCTC, UPI, exams, WhatsApp, dabbawalas, kirana shop) where it feels natural.

### Phase 3: Write the lecture

Follow `references/lecture-template.md` exactly (skeleton, callout labels, tone rules). Key rules:
- Short sentences. One idea per paragraph. Bold each new term the first time it appears, then define it in the same sentence.
- Pattern per concept: **intuition → analogy callouts → precise definition → diagram → worked example → Key idea callout**.
- Worked examples use small real numbers a reader could check with a pen. Show every step and the units/shapes.
- Code (optional): plain Python, standard library or numpy/torch only when needed, < ~80 lines per block, every block run before publishing. Full scripts go in `code/` with a download link and a `requirements` file if needed.
- Target 2,500-4,500 words (index computes minutes at 220 wpm, so roughly 12-20 min).

### Phase 4: Diagrams

Follow `references/diagram-guide.md`. Build every SVG with `scripts/svg_kit.py` (house palette, fonts, arrows, text wrapping), writing a per-lecture generator script in the scratchpad (not the repo), then output to `public/teaching/<course>/images/`.
- **At least one diagram per core concept**; hard processes get a **sequence** (step 1, 2, 3 as separate images) instead of one crowded image.
- At least one **analogy diagram** per lecture showing the everyday scene beside the technical version.
- Diagrams must show the **true shapes** (a layer passes a matrix of N token vectors, not one vector), real labels and real example numbers that match the text.
- After generating, **look at every image**: serve with `npm run dev`, open each SVG and the lecture page in the Playwright browser, and screenshot them. Fix overlaps, clipped text and tiny fonts. (`qlmanage` crops SVG previews, so don't trust it.)

### Phase 5: Wire into the site

1. Save the lecture as `public/teaching/<course>/NN-slug.md`. New course → also create `_course.md`.
2. Link the previous lecture's ending to this one, and this one's ending to the next.
3. Update `ledgers/<course>.md`: new analogies, new canonical facts, new image prefix, running examples.
4. Run `node scripts/teaching-index.mjs`.

**Inserting mid-course (renumbering):** rename files from the highest number down (`git mv`), then update every "Lecture N" reference in `.md` files **and inside SVG text**, any code or requirements file names that carry a lecture number, and the ledger. Grep for both padded and unpadded forms before and after.

### Phase 6: Verify (evidence before "done")

Run all of these and fix what fails:
1. `node .claude/skills/fresher-lecture/scripts/check_lecture.mjs public/teaching/<course>/NN-slug.md` (structure, callouts, analogy count, images exist, alt text, links, banned words). Fix every ERROR; justify or fix every WARN.
2. Re-run every code block and recompute every worked-example number. Numbers in text, tables and SVGs must agree.
3. Visual check: `npm run dev`, open `/teaching/<course>/<slug>` in the Playwright browser, scroll the whole page at desktop (1280px) and mobile (390px) width, and confirm every image renders and is readable.
4. `npm run build && npm run prerender` succeeds; `npm run lint` is clean for any TS you touched.
5. Walk through `references/quality-checklist.md` item by item. Then do a final **fresher read-through**: read the lecture top to bottom as someone who has only read the earlier lectures. Every place you'd stop and ask "what does that mean?" is a bug. Fix it.

For a multi-lecture request, write lectures in parallel with subagents only after Phase 0-1 are done for all of them, and hand each subagent: this skill's path, the ledger, the outcomes, the running example, and its image prefix. Then run Phase 6 yourself on every lecture.

## Review mode

When asked to review or improve an existing lecture: run `check_lecture.mjs`, do the fresher-eye pass (Phase 1.3) on the existing text, then report findings grouped as **Blocking** (wrong facts, wrong shapes, broken images, undefined jargon), **Clarity** (missing analogy, missing diagram, skipped step), **Polish**. Fix them if asked, then run Phase 6.

## Never

- Never present a guess as a fact, or invent numbers, citations, benchmarks or quotes.
- Never use one analogy for a core concept, or an analogy without its mapping.
- Never ship an image you haven't looked at, or a code block you haven't run.
- Never use raw HTML in lecture markdown (it won't render).
- Never use words that talk down or skip steps: "simply", "just", "obviously", "trivially", "as everyone knows", "it's easy".
