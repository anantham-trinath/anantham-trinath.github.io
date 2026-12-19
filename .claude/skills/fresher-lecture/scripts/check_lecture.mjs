#!/usr/bin/env node
// Structural + fresher-quality lint for teaching lectures.
//
//   node .claude/skills/fresher-lecture/scripts/check_lecture.mjs public/teaching/<course>/NN-slug.md [...more]
//   node .claude/skills/fresher-lecture/scripts/check_lecture.mjs public/teaching/<course>   # whole course
//
// Exit code 1 if any ERROR. WARNs need a fix or a conscious reason.
import { readFileSync, existsSync, readdirSync, statSync } from "node:fs";
import { join, resolve, dirname, basename } from "node:path";
import { fileURLToPath } from "node:url";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "../../../..");
const PUBLIC = join(REPO, "public");

const BANNED = ["simply", "just", "obviously", "clearly", "trivially", "of course", "as everyone knows", "it's easy", "it is easy"];
const ANALOGY_RE = /^> \*\*(Analogy|Real-life (example|analogy|examples))\b/;
const MIN_ANALOGIES_PER_PART = 2;
const MIN_ALT_WORDS = 8;

const lectureFiles = (target) => {
  const abs = resolve(target);
  if (statSync(abs).isDirectory()) {
    return readdirSync(abs).filter((f) => /^\d+-.*\.md$/.test(f)).sort().map((f) => join(abs, f));
  }
  return [abs];
};

const stripCode = (md) => md.replace(/```[\s\S]*?```/g, (m) => "\n".repeat(m.split("\n").length - 1));

function splitParts(lines) {
  // A "part" = an H2 section whose heading starts with "Part" (core-concept sections).
  const parts = [];
  let cur = null;
  lines.forEach((line, i) => {
    const h2 = line.match(/^## (.+)/);
    if (h2) {
      cur = /^Part\b/i.test(h2[1]) ? { title: h2[1], start: i + 1, lines: [] } : null;
      if (cur) parts.push(cur);
    } else if (cur) cur.lines.push(line);
  });
  return parts;
}

function checkFile(file) {
  const issues = [];
  const err = (m) => issues.push(["ERROR", m]);
  const warn = (m) => issues.push(["WARN", m]);
  const raw = readFileSync(file, "utf8");
  // Blank out front matter (keeping line numbers) so it isn't read as prose.
  const md = stripCode(raw).replace(/^---\n[\s\S]*?\n---/, (m) => "\n".repeat(m.split("\n").length - 1));
  const lines = md.split("\n");
  const course = basename(dirname(file));

  // ---- front matter + header
  const fm = raw.match(/^---\n([\s\S]*?)\n---/);
  if (!fm) err("missing front matter");
  else {
    if (!/^tags:\s*\[.+\]/m.test(fm[1])) err("front matter: missing tags: [..]");
    if (!/^date:\s*\d{4}-\d{2}-\d{2}/m.test(fm[1])) err("front matter: missing date: YYYY-MM-DD");
  }
  if (!/^# .+/m.test(md)) err("missing '# Title'");
  if (!/^\*\*Description:\*\*/m.test(md)) warn("missing '**Description:**' line");
  if (!/^> \*\*In one line:\*\*/m.test(md)) err("missing '> **In one line:**' callout");
  if (!/By the end of this lecture/i.test(md)) warn("missing learning outcomes ('By the end of this lecture you can')");

  // ---- required sections
  const h2s = [...md.matchAll(/^## (.+)$/gm)].map((m) => m[1].toLowerCase());
  const need = [
    ["common confusions", "Common confusions"],
    ["takeaway", "Key takeaways"],
    ["check yourself", "Check yourself"],
  ];
  for (const [needle, name] of need) if (!h2s.some((h) => h.includes(needle))) err(`missing section '## ${name}'`);
  if (!/^#{2,3} Answers/m.test(md)) warn("self-check has no '### Answers'");
  if (!/\*\*Next:?\*\*|Lecture \d+/.test(md.split("\n").slice(-15).join("\n"))) warn("no next-lecture hand-off near the end");

  // ---- parts: analogies, diagrams, key idea
  const parts = splitParts(lines);
  if (parts.length === 0) warn("no '## Part …' sections found; analogy-per-concept check skipped");
  for (const p of parts) {
    const body = p.lines.join("\n");
    const analogies = p.lines.filter((l) => ANALOGY_RE.test(l)).length;
    const images = (body.match(/!\[[^\]]*\]\([^)]+\)/g) || []).length;
    const isWrapUp = /together|end-to-end|walkthrough|summary|hands-on|try it|code|build/i.test(p.title);
    if (!isWrapUp && analogies < MIN_ANALOGIES_PER_PART)
      err(`'${p.title}' (line ${p.start}): ${analogies} analogy callout(s), need ≥ ${MIN_ANALOGIES_PER_PART}`);
    const isHandsOn = /hands-on|try it|code|build/i.test(p.title);
    if (images < 1) (isHandsOn ? warn : err)(`'${p.title}' (line ${p.start}): no diagram`);
    if (!/^> \*\*Key idea:\*\*/m.test(body) && !isWrapUp) warn(`'${p.title}' (line ${p.start}): no '> **Key idea:**' callout`);
  }

  // ---- analogy quality: mapping arrows in the callout block
  lines.forEach((l, i) => {
    if (!ANALOGY_RE.test(l) || !/^> \*\*Analogy/.test(l)) return;
    let j = i, block = "";
    while (j < lines.length && lines[j].startsWith(">")) block += lines[j++] + "\n";
    if (!/→|->/.test(block)) warn(`line ${i + 1}: analogy has no explicit 'thing → concept' mapping`);
    if (!/where it breaks/i.test(block)) warn(`line ${i + 1}: analogy has no '*Where it breaks:*' line`);
  });

  // ---- images
  for (const m of md.matchAll(/!\[([^\]]*)\]\(([^)\s]+)\)/g)) {
    const [, alt, src] = m;
    const line = md.slice(0, m.index).split("\n").length;
    if (!src.startsWith(`/teaching/${course}/`)) warn(`line ${line}: image path should start with /teaching/${course}/ : ${src}`);
    if (!existsSync(join(PUBLIC, src))) err(`line ${line}: image not found: ${src}`);
    if (alt.trim().split(/\s+/).length < MIN_ALT_WORDS) warn(`line ${line}: alt text too short (< ${MIN_ALT_WORDS} words)`);
  }
  // ---- local links (code downloads, other lectures)
  for (const m of md.matchAll(/(?<!!)\[[^\]]*\]\((\/teaching\/[^)\s#]+)\)/g)) {
    const p = m[1];
    if (/\.\w+$/.test(p) && !existsSync(join(PUBLIC, p))) err(`broken local link: ${p}`);
  }

  // ---- markdown/renderer hazards
  lines.forEach((l, i) => {
    if (/<(details|summary|div|span|br|img|iframe)\b/i.test(l)) err(`line ${i + 1}: raw HTML won't render (no rehype-raw)`);
    if (/Lecture 0\d\b/.test(l)) warn(`line ${i + 1}: use unpadded lecture numbers ("Lecture 3")`);
    if (/```mermaid/.test(l)) err(`line ${i + 1}: mermaid is not supported; draw an SVG`);
  });
  // Opening fences are the even-indexed matches; they need a language.
  const fences = [...raw.matchAll(/^```(.*)$/gm)];
  fences.forEach((f, idx) => {
    if (idx % 2 === 0 && !f[1].trim()) warn(`line ${raw.slice(0, f.index).split("\n").length + 1}: code fence without a language`);
  });

  // ---- tone
  const prose = lines.filter((l) => !l.startsWith("|") && !l.startsWith("![") && !l.startsWith("**Description:**"));
  for (const word of BANNED) {
    const re = new RegExp(`\\b${word.replace(/'/g, "'")}\\b`, "i");
    const hits = prose.map((l, i) => (re.test(l.replace(/`[^`]*`/g, "")) ? i + 1 : 0)).filter(Boolean);
    if (hits.length) warn(`avoid "${word}" (lines ${hits.slice(0, 6).join(", ")}${hits.length > 6 ? "…" : ""})`);
  }
  // Split each line on its own so headings and list items don't merge into one "sentence".
  const sentences = prose
    .filter((l) => l.trim() && !/^#/.test(l))
    .flatMap((l) => l.replace(/[>*_`]/g, " ").replace(/^\s*(-|\d+\.)\s+/, "").split(/(?<=[.!?])\s+/))
    .filter((s) => s.split(/\s+/).filter(Boolean).length > 3);
  const long = sentences.filter((s) => s.split(/\s+/).length > 35);
  const avg = sentences.reduce((a, s) => a + s.split(/\s+/).length, 0) / Math.max(1, sentences.length);
  if (avg > 22) warn(`average sentence length ${avg.toFixed(1)} words (target ≤ 20)`);
  if (long.length) warn(`${long.length} sentence(s) over 35 words, e.g. "${long[0].slice(0, 90)}…"`);

  // ---- size
  const words = md.split(/\s+/).filter(Boolean).length;
  if (words < 1500) warn(`only ${words} words; is it deep enough?`);
  if (words > 6000) warn(`${words} words; consider splitting into two lectures`);

  const analogyTotal = lines.filter((l) => ANALOGY_RE.test(l)).length;
  const imageTotal = (md.match(/!\[/g) || []).length;
  return { file, issues, stats: { words, parts: parts.length, analogies: analogyTotal, images: imageTotal } };
}

function orphanImages(courseDir) {
  const imgDir = join(courseDir, "images");
  if (!existsSync(imgDir)) return [];
  const all = readdirSync(courseDir).filter((f) => f.endsWith(".md")).map((f) => readFileSync(join(courseDir, f), "utf8")).join("\n");
  return readdirSync(imgDir).filter((f) => !all.includes(`images/${f}`));
}

const targets = process.argv.slice(2);
if (!targets.length) {
  console.error("usage: check_lecture.mjs <lecture.md | course-dir> [...]");
  process.exit(2);
}
let errors = 0;
const courseDirs = new Set();
for (const target of targets) {
  for (const file of lectureFiles(target)) {
    courseDirs.add(dirname(file));
    const { issues, stats } = checkFile(file);
    console.log(`\n${file.replace(REPO + "/", "")}  [${stats.words} words · ${stats.parts} parts · ${stats.analogies} analogies · ${stats.images} images]`);
    if (!issues.length) console.log("  OK");
    for (const [lvl, msg] of issues) {
      if (lvl === "ERROR") errors++;
      console.log(`  ${lvl.padEnd(5)} ${msg}`);
    }
  }
}
for (const dir of courseDirs) {
  const orphans = orphanImages(dir);
  if (orphans.length) console.log(`\nWARN  orphan images in ${dir.replace(REPO + "/", "")}/images: ${orphans.join(", ")}`);
}
console.log(`\n${errors} error(s)`);
process.exit(errors ? 1 : 0);
