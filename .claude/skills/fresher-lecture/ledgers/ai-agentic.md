# Ledger: ai-agentic (AI Agentic)

The course's single source of truth for analogies, facts, examples and visual language. Read it before writing; update it after.

## Lectures and image prefixes

| # | File | Topic | Image prefix |
|---|---|---|---|
| 1 | 01-history-of-ai.md | History of AI + "road to ChatGPT: planned vs happened" story | uses `road-motive-shift`, `road-scale` |
| 2 | 02-ai-ml-deep-learning-neural-networks.md | AI/ML/DL, neurons, networks | `nn-` |
| 3 | 03-how-gpt-works.md | GPT end-to-end pipeline | `gpt-` |
| 4 | 04-how-gpt-is-trained.md | Tokenizer, next-token training, backprop, fine-tuning | `train-` |
| 5 | 05-inside-attention.md | Q/K/V, causal mask, softmax, multi-head | `attn-` |
| 6 | 06-inside-transformer-block.md | Residual, layer norm, FFN | `block-` |
| 7 | 07-how-inference-works.md | Prefill/decode, KV cache, sampling, TTFT | `infer-` |
| 8 | 08-whats-inside-a-model-file.md | Weights files, params, MoE, quantization | `file-` |
| 9 | 09-build-a-tiny-gpt.md | Tiny GPT in Python | `code-` |
| 10 | 10-using-a-model.md | CLI, API, streaming, GPT-2 | `use-` |
| 11 | 11-foundation-models-and-model-landscape.md | Foundation models, open vs closed, modalities | `models-` |
| 12 | 12-why-transformer-built-this-way.md | Why the Transformer is built this way: RNN → encoder-decoder → decoder-only GPT-1→3, Codex, InstructGPT | `road-` (shared with L1) |

Run `ls public/teaching/ai-agentic/images | sed 's/-.*//' | sort | uniq -c` to confirm the prefixes before choosing a new one.

Planned next (deferred by the user): prompting, embeddings, RAG, then agents (tool use, agent loop, memory, reliability).

## Running examples

- **Main sentence:** "The capital of India is" → "New Delhi" (pipeline, inference).
- **Attention:** "Money in the bank" ("bank" attends 74.4% to "Money"; bank vector [0.50, 0.50] → [0.84, 0.09]).
- **Translation (L12):** "I love India" → "मुझे भारत से प्यार है" (3 English tokens → encoder 3 × 512; decoder 6 steps incl. `<end>`).
- **Training shift:** "The cat sat on the mat" → 5 training examples.

## Established analogies (reuse; don't contradict)

| Concept | Analogy (lecture) |
|---|---|
| AI ⊃ ML ⊃ DL ⊃ GenAI ⊃ LLM | Food ⊃ fruit ⊃ mango (2) |
| Rules vs learning | Spam filter "l0ttery" (1); UPI fraud rules (2) |
| Train vs test data | Practice questions vs final exam (2) |
| Activation / non-linearity | "Double then triple = ×6" (2) |
| Layers build features | Face: edges → eyes/nose → face (2) |
| Learning by adjusting weights | Tuning a recipe's salt (2) |
| Pre-training (autoregressive) | Pile of stories, guess the next word, uncover to check (4). Don't call it "fill-in-the-blank": that is the masked game |
| Supervised vs self-supervised | Cricket coach's verdict vs pausing match video to predict the shot (4); friend corrects your singing vs pause-and-sing the next line (4); "a book that quizzes you on its own next line" (2) |
| Masked vs autoregressive LM | Newspaper fill-in-the-blank vs dictation (4); proofreader restoring smudges vs grandmother storyteller (11, diagram); third umpire replay vs live commentator (11) |
| BPE tokenizer | Personal shorthand for frequent words (4) |
| Next-token targets | Cover the sentence with your hand, slide right (4) |
| Backpropagation | Music mixing desk with 175 billion knobs (4) |
| Batches / steps | Study a few pages, check, adjust (4) |
| Fine-tuning | Graduate joins a company, on-the-job training (4); graduate with general degree (11) |
| Attention (Q/K/V) | Classroom: question + name badge (5); searching a shelf of labelled books (5, diagram) |
| Causal mask | Mystery novel, no flipping to the last page (5) |
| Multi-head attention | Panel of specialists (5) |
| Transformer block | Study group: discuss together, then work alone (6) |
| Layer norm | Concert sound engineer balancing mics (6) |
| Prefill vs decode | Exam: read the whole question, then write word by word (7) |
| KV cache | Short notes per chapter of a long book (7) |
| Temperature | Creativity dial on a chef (7) |
| Top-k / top-p | Shortlisting job candidates (7) |
| Streaming | WhatsApp "typing…" (7, 10) |
| TTFT vs tokens/sec | First dish vs the rest of the dishes (7) |
| Model file vs engine | song.mp3 needs a player (8) |
| File header / index | Textbook contents page (8) |
| Mixture of Experts | Hospital with 100 specialists, see 2 (8) |
| Quantization | Rounding ₹199.87 → ₹200 (8) |
| Tiny training data | 8 flashcards for a child (9) |
| config.json vs code | House blueprint vs builder (9) |
| Load model once | Restaurant kitchen set up in the morning (10) |
| API | Restaurant counter: order format = request (10) |
| Instruct vs reasoning model | Friend who answers instantly vs "let me work it out" (11) |
| Closed vs open weights | Eating at a restaurant vs having the recipe (11) |
| Diffusion | Sculptor removing stone (11) |
| RNN bottleneck / sequential | Interpreter without a notepad; single railway ticket counter (12) |
| Encoder-decoder + cross-attention | Two-person translation desk: reader writes note cards, writer glances at them (12, diagram) |
| Parallel self-attention | Wedding kitchen: 20 cooks at once, each sees every pot (12) |
| Pre-training picks up side skills | Reading 1,000 Hindi novels; boy who copies the newspaper daily (12) |
| Side effect becomes product (Codex) | Post-it note weak glue (1) |
| Base vs instruction-tuned | Autocomplete friend vs helpful friend, chai stall name (12) |
| Preview becomes product (ChatGPT) | WhatsApp began as a status app (1) |
| Pre-training vs short instruction tuning | Same batter, T20 coach for the last 3 overs (12) |
| Choosing a model | Don't buy the phone that tops the chart; match your needs (11) |

Domains already "taken" for a specific concept: classroom = attention; restaurant = API/serving/TTFT; mixing desk = parameters/backprop. Don't reuse these scenes for unrelated concepts.

## Canonical facts (keep consistent everywhere)

| Fact | Value |
|---|---|
| GPT-2 small | 124M parameters, 12 layers, 12 heads, d_model 768, context 1,024 |
| GPT-2/GPT-3 vocabulary (BPE) | 50,257 tokens |
| GPT-2 weights file (`model.safetensors`) | ~548 MB |
| GPT-3 | 175B parameters, 96 layers, 96 heads, d_model 12,288, context 2,048 |
| Transformer paper | "Attention Is All You Need", 2017 |
| Reading speed used by the site | 220 words/minute |
| GPT-3 training data | ~300 billion tokens (Brown et al., 2020). Hand-labelling at 5 s each ≈ 47,000 years |
| Learning types of GPT stages | Pre-training = self-supervised, SFT = supervised, RLHF = reinforcement |
| BERT masking rate | ~15% of tokens hidden (Devlin et al., 2018). Course example: 6 tokens → 1 masked prediction vs 5 autoregressive |

| Original Transformer (Vaswani et al., 2017) | Built for translation (WMT14 EN-DE ~4.5M pairs, EN-FR ~36M); 6+6 layers, d_model 512, 8 heads; base ~65M params (12 h on 8 P100), big ~213M (3.5 days); EN-DE 28.4 BLEU |
| GPT-1 (Radford et al., June 2018) | Decoder-only, 12 layers, 768, 117M, BooksCorpus ~7,000 books, SOTA on 9 of 12 tasks; motive: NLP tasks with less labelled data |
| GPT-2 (Feb 2019) | 1.5B, 48 layers, WebText ~40 GB / ~8M pages (Reddit links ≥3 karma); staged release, full model Nov 2019; TL;DR summarisation trick |
| Sentiment neuron (OpenAI, Apr 2017) | LSTM next-character on ~82M Amazon reviews |
| Codex (Chen et al., 2021) | 159 GB Python from 54M GitHub repos; HumanEval 164 problems: GPT-3 0%, Codex-12B 28.8%; Copilot preview June 2021 |
| InstructGPT (Ouyang et al., 2022) | 1.3B InstructGPT preferred over 175B GPT-3; moon-landing example |
| ChatGPT | 30 Nov 2022, research preview, InstructGPT recipe on GPT-3.5 with dialogue data; 1M users in 5 days |

Split rule: Lecture 1 holds the motives/dates story (no jargon); Lecture 12 holds the architecture reasons. Don't duplicate the planned-vs-happened table in Lecture 12.

Add new facts here with their source when a lecture introduces them.

## Colour map (diagrams)

Purple = tokens/input · Orange = learned weights · Green = output/result · Blue = memory/KV cache · Red = cost/error · Grey = arrows. Positive values orange, negative blue in heatmaps.

## Code assets

`public/teaching/ai-agentic/code/`: tiny GPT (`tiny_gpt.py`, `run_saved.py`, `inspect_model.py`, `tiny_runtime.py`, `chat_cli.py`, `serve_api.py`, `use_gpt2.py`), `requirements-lecture10.txt`. Note: HF `generate()` crashed locally on GPT-2, so `use_gpt2.py` uses a manual greedy loop.
