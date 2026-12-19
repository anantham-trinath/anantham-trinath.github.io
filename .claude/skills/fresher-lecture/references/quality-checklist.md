# Quality checklist

Go through every line. A "no" is a fix, not a note.

## Fresher clarity
- [ ] Every technical term is bolded and defined in plain words on first use.
- [ ] Every acronym is expanded on first use.
- [ ] No concept is used before it is taught (or linked to the earlier lecture that teaches it).
- [ ] Each core concept answers "why does this exist / what breaks without it?"
- [ ] No banned words (simply, just, obviously, clearly, trivially, easy, of course).
- [ ] Average sentence is short; no paragraph is over 4 sentences.
- [ ] A fresher read-through found no "wait, what?" spots.

## Analogies
- [ ] Every core concept has **2-3 analogies** from **different domains**, each in its own callout.
- [ ] Every analogy has a scene name, an explicit `→` mapping, and a "where it breaks" line (the primary one at least).
- [ ] Analogies match the course ledger; none contradicts an earlier lecture.
- [ ] New analogies are added to `ledgers/<course>.md`.

## Diagrams
- [ ] At least one diagram per core concept; hard processes are split into a step sequence.
- [ ] At least one analogy side-by-side diagram.
- [ ] Shapes are true (arrays of vectors where the real system passes arrays), with dimensions labelled.
- [ ] Numbers in diagrams match the text and tables exactly.
- [ ] Every image was looked at after rendering: no clipping, no overlap, fonts ≥ 11px, readable at 390px width.
- [ ] Every image has full-sentence alt text; every file referenced exists; no orphan images.

## Accuracy
- [ ] Every fact, number and date was checked against a primary source (or marked "about").
- [ ] Every worked-example number was recomputed (with code if more than trivial).
- [ ] Every code block was run, and the shown output is the real output.
- [ ] Canonical facts match the course ledger (model sizes, vocab sizes, dates).

## Structure
- [ ] Front matter (`tags`, `date`), `# Title`, `**Description:**`, hook, `In one line`, outcomes, prerequisites.
- [ ] Each Part ends with a `Key idea` callout.
- [ ] Common confusions table (3-5 rows).
- [ ] Key takeaways (5-8 bullets) cover every outcome.
- [ ] Check yourself (3-5 questions) with answers; at least one calculation and one analogy question.
- [ ] Next-lecture hand-off; the previous lecture now links here.
- [ ] Lecture references use unpadded numbers ("Lecture 3").
- [ ] No raw HTML.

## Site
- [ ] `check_lecture.mjs` passes with no ERROR.
- [ ] `node scripts/teaching-index.mjs` ran; the lecture appears with the right number and title.
- [ ] Page renders in the browser at desktop and mobile widths; all images load.
- [ ] `npm run build && npm run prerender` succeed.
