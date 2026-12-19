---
tags: [python, api, fastapi, streaming, hugging-face, hands-on]
date: 2026-12-19
---
# Using a Model: From Script to API

**Description:** Turn the tiny GPT into something people and programs can use: a streaming chat in the terminal, a web API with validation, and the same five steps with the real GPT-2.

In Lecture 9 we built a tiny GPT and ran it once from a script. That's useful to **you**. But ChatGPT, Claude and every AI feature in an app work differently: the model sits behind an **API**, and any program can send it text and get text back.

In this lecture we take the same tiny model and make it usable, step by step:

1. **A runtime** that loads the model once and generates text with temperature and top-k
2. **A chat program** in the terminal that streams the answer like ChatGPT
3. **A web API** that any app can call with JSON
4. **The real GPT-2**, used with exactly the same steps

![The tiny GPT model folder is loaded once by tiny_runtime.py and used by a chat program and a web API, which other apps call over HTTP](/teaching/ai-agentic/images/use-many-apps.svg)

---

## What you need

- The `tiny-gpt/` folder from Lecture 9. Run `python tiny_gpt.py` first if you haven't.
- Four new files, in the **same folder** as `tiny_gpt.py`:

| File | What it does |
|---|---|
| [tiny_runtime.py](/teaching/ai-agentic/code/tiny_runtime.py) | Loads the model once, generates text with sampling |
| [chat_cli.py](/teaching/ai-agentic/code/chat_cli.py) | Chat in the terminal with streaming |
| [serve_api.py](/teaching/ai-agentic/code/serve_api.py) | A web API with FastAPI |
| [use_gpt2.py](/teaching/ai-agentic/code/use_gpt2.py) | The same steps with the real GPT-2 |
| [requirements-lecture10.txt](/teaching/ai-agentic/code/requirements-lecture10.txt) | Everything to install |

```bash
pip install -r requirements-lecture10.txt   # torch, safetensors, fastapi, uvicorn, transformers
```

> Use the same virtual environment as Lecture 9. `requirements-lecture10.txt` includes Lecture 9's `requirements.txt`, so keep both files in the same folder and one command installs everything.

---

## Part 1 — The runtime: load once, generate many times

Loading a model is slow: read the files, build the network, pour in the weights. Generating is fast. So we load **once** and keep the model in memory. `tiny_runtime.py` wraps that in a small class.

> **Real-life example:** a restaurant kitchen is set up once in the morning (ovens on, ingredients ready). It is not rebuilt for every order. Loading the model is setting up the kitchen; each prompt is one order.

```python
class TinyModel:
    """A loaded tiny GPT: model + tokenizer, ready to generate."""

    def __init__(self, folder="tiny-gpt"):
        self.config = json.load(open(f"{folder}/config.json"))
        self.stoi = json.load(open(f"{folder}/vocab.json"))
        self.itos = {i: ch for ch, i in self.stoi.items()}
        self.model = TinyGPT(self.config)
        self.model.load_state_dict(load_file(f"{folder}/model.safetensors"))
        self.model.eval()

    def unknown_chars(self, text):
        """Characters the tokenizer has never seen (the model cannot read them)."""
        return sorted({c for c in text if c not in self.stoi})
```

These are the same three files from Lecture 8: **config** (shape), **vocab** (tokenizer) and **weights**. `unknown_chars()` is new. It finds letters the tokenizer has never seen, so we can refuse politely instead of crashing with `KeyError: 'u'` like in Lecture 9.

### Generating one token at a time

At the top of the file, `STOP_CHAR = "\n"` is our **end token**: the training text has one sentence per line, so a newline means the answer is finished. The method that generates text:

```python
    @torch.no_grad()
    def stream(self, prompt, max_tokens=40, temperature=0.8, top_k=5):
        """Yield one generated character at a time; stop at the end token or max_tokens."""
        ids = [self.stoi[c] for c in prompt]
        block = self.config["block_size"]
        for _ in range(max_tokens):
            logits = self.model(torch.tensor([ids[-block:]]))[0, -1]   # last row: one score per token
            next_id = pick(logits, temperature, top_k)
            ch = self.itos[next_id]
            if ch == STOP_CHAR:
                return
            ids.append(next_id)
            yield ch
```

This is the decode loop from Lecture 7, with two **stop conditions**:

- **End token:** our training text has one sentence per line, so a newline means "I'm done". Real models have a special end-of-sequence token for this.
- **`max_tokens`:** a hard limit, so a confused model can't run forever.

`yield` makes `stream()` a **generator**. Instead of returning the whole answer at the end, it hands back each character as soon as it's ready. That's what makes streaming possible.

### Picking the next token: temperature and top-k

```python
def pick(logits, temperature, top_k):
    """Turn scores into one token id: greedy when temperature is 0, otherwise sample."""
    if temperature == 0:
        return int(torch.argmax(logits))
    if top_k:
        cutoff = torch.topk(logits, min(top_k, logits.numel())).values[-1]
        logits = logits.masked_fill(logits < cutoff, float("-inf"))      # drop all but the top k
    probs = F.softmax(logits / temperature, dim=-1)
    return int(torch.multinomial(probs, 1))
```

This is Lecture 7's sampling in about ten lines:

| Setting | What happens |
|---|---|
| `temperature=0` | **Greedy**: always the top token. Same answer every time. |
| `top_k=5` | Keep only the 5 best tokens, throw the rest away (`-inf` → probability 0) |
| `temperature=0.8` | Divide scores by 0.8 before softmax: slightly sharper, still varied |
| `temperature=1.5` | Divide by 1.5: flatter, more surprising choices |

Real output for the prompt `"the capital of"`: four answers at each temperature, with top-k 5 and a fixed random seed (`torch.manual_seed(1)`) so you can reproduce them:

```text
T=0   : ' italy is rome.'  ' italy is rome.'       ' italy is rome.'     ' italy is rome.'
T=0.8 : ' italy is rome.'  ' india is new delhi.'  ' india is new delhi.' ' japan is tokyo.'
T=1.5 : ' italy is rome.'  ' india is new delhi.'  ' kenya is nairobi.'  ' japan is tokyo.'
```

Greedy always picks the same country. With temperature, the model picks between countries it knows, because that's where it is genuinely unsure (Lecture 9). Once a country is chosen, it still gets the capital right: those letters are near 100% certain.

---

## Part 2 — A chat program in the terminal

`chat_cli.py` is a **REPL** (read → evaluate → print → loop): read your prompt, generate, print, repeat.

```python
        print(f"gpt> {prompt}", end="", flush=True)
        for ch in tiny.stream(prompt, args.max_tokens, args.temperature, args.top_k):
            print(ch, end="", flush=True)  # stream: show each token as soon as it is ready
            time.sleep(args.delay)
        print("\n")
```

- `end=""` keeps everything on one line
- `flush=True` pushes each character to the screen **right now**. Without it, Python waits and prints a whole chunk later.
- `time.sleep(args.delay)` slows it down a little so you can watch it type. The tiny model is too fast to see otherwise.

The settings come from command-line flags:

```bash
python chat_cli.py                                  # temperature 0.8, top-k 5, max 40 tokens
python chat_cli.py --temperature 0 --max-tokens 30  # greedy
```

Real session, greedy:

```text
$ python chat_cli.py --temperature 0
tiny GPT loaded · temperature=0.0 top_k=5 max_tokens=40
try: "the capital of india is"   (type "quit" to exit)

you> the capital of india is
gpt> the capital of india is new delhi.

you> the capital of
gpt> the capital of italy is rome.

you> the capital of usa is
gpt> sorry, I never saw these characters in training: u
```

The last answer is the **input guard** at work. Lecture 9's script crashed on "usa". Now the program checks first and gives a clear message.

> The chat program and the API both use `tiny_runtime.py`. Write the model logic once, then build as many front-ends as you like on top.

---

## Part 3 — A web API

A terminal program still only works on your computer. A **web API** lets any program, in any language, use the model over HTTP. We use **FastAPI**, a popular Python web framework, and **uvicorn**, the server that runs it.

> **Real-life example:** an API is the counter of a restaurant. You (the client) place an order in a fixed format: the **request**. The kitchen (the model) cooks it, and the waiter brings back the dish: the **response**. You never walk into the kitchen, and you don't need to know how to cook.

### The request and the response

```python
app = FastAPI(title="Tiny GPT API")
tiny = TinyModel()  # load the model once, when the server starts


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=200)
    max_tokens: int = Field(default=40, ge=1, le=200)
    temperature: float = Field(default=0.8, ge=0, le=2)
    top_k: int = Field(default=5, ge=1, le=50)


class GenerateResponse(BaseModel):
    prompt: str
    completion: str
    tokens: int
    stop_reason: str  # "end" = model finished the sentence, "max_tokens" = hit the limit
```

- `tiny = TinyModel()` runs **once** when the server starts. Every request reuses the loaded model.
- `GenerateRequest` describes exactly what a client may send. `Field(ge=0, le=2)` means "between 0 and 2". FastAPI checks every request against this automatically.
- `GenerateResponse` describes exactly what we send back.

### The endpoints

```python
@app.get("/health")
def health():
    return {"status": "ok", "parameters": sum(p.numel() for p in tiny.model.parameters())}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    prompt = check(req)
    chars = list(tiny.stream(prompt, req.max_tokens, req.temperature, req.top_k))
    stop = "max_tokens" if len(chars) == req.max_tokens else "end"
    return GenerateResponse(prompt=prompt, completion="".join(chars), tokens=len(chars), stop_reason=stop)


@app.post("/generate/stream")
def generate_stream(req: GenerateRequest):
    prompt = check(req)
    return StreamingResponse(tiny.stream(prompt, req.max_tokens, req.temperature, req.top_k), media_type="text/plain")
```

| Endpoint | Method | Returns |
|---|---|---|
| `/health` | GET | "Is the server alive?" and the parameter count |
| `/generate` | POST | The full answer as JSON, when it is finished |
| `/generate/stream` | POST | Plain text, one character at a time as it is generated |

`check(req)` lowercases the prompt and returns **HTTP 400** if it contains characters the tokenizer doesn't know.

### Run it

```bash
uvicorn serve_api:app --port 8000
```

`serve_api:app` means "the `app` object inside `serve_api.py`". Then call it from a second terminal. These are **real responses**:

```bash
$ curl localhost:8000/health
{"status":"ok","parameters":105216}

$ curl -X POST localhost:8000/generate -H "Content-Type: application/json" \
       -d '{"prompt": "the capital of india is", "temperature": 0}'
{"prompt":"the capital of india is","completion":" new delhi.","tokens":11,"stop_reason":"end"}

$ curl -X POST localhost:8000/generate -H "Content-Type: application/json" \
       -d '{"prompt": "the capital of japan is", "temperature": 0, "max_tokens": 4}'
{"prompt":"the capital of japan is","completion":" tok","tokens":4,"stop_reason":"max_tokens"}

$ curl -N -X POST localhost:8000/generate/stream -H "Content-Type: application/json" \
       -d '{"prompt": "the capital of egypt is", "temperature": 0}'
 cairo.
```

The third call shows the `max_tokens` stop: the answer was cut off after 4 tokens, and `stop_reason` says so. Real LLM APIs report this too, so your app knows the answer is incomplete.

Each `/generate` call took about **10 ms** on a laptop, including the HTTP round trip.

![A real POST /generate request with JSON, the five server steps, the JSON response with new delhi, and real 400 and 422 error responses](/teaching/ai-agentic/images/use-http-flow.svg)

### When the request is wrong

A public API must never trust its input. It works like an online form that refuses a 15-digit phone number before it is ever sent: bad input is rejected at the door, with a clear message. Real error responses:

```bash
$ curl -X POST localhost:8000/generate -H "Content-Type: application/json" \
       -d '{"prompt": "the capital of usa is"}'
{"detail":"unknown characters: ['u']"}                        # HTTP 400

$ curl -X POST localhost:8000/generate -H "Content-Type: application/json" \
       -d '{"prompt": "the", "temperature": 5}'
{"detail":[{"type":"less_than_equal","loc":["body","temperature"],
  "msg":"Input should be less than or equal to 2","input":5,"ctx":{"le":2.0}}]}   # HTTP 422
```

| Code | Meaning | Who caught it |
|---|---|---|
| **200** | OK, here is your answer | — |
| **400** | Bad request: the prompt has letters the model can't read | our `check()` function |
| **422** | Invalid fields: wrong type or out of range | FastAPI, automatically, from `GenerateRequest` |

Without these checks, someone could send `"max_tokens": 1000000` and keep the server busy for a long time (with our limit of 200, that request gets a 422), and an unknown letter would crash the request with a confusing 500 error.

### Free documentation

Open **http://localhost:8000/docs** in a browser. FastAPI builds an interactive page from your code, listing `/health`, `/generate` and `/generate/stream` with their fields and limits. You can send test requests right from the page.

### Calling it from code

**Python**, with only the standard library (tested, real output below):

```python
import json
import urllib.request

def generate(prompt, temperature=0.0, max_tokens=40):
    body = json.dumps({"prompt": prompt, "temperature": temperature, "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(
        "http://localhost:8000/generate",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)

result = generate("the capital of spain is")
print(result)
print(result["prompt"] + result["completion"])
```

```text
{'prompt': 'the capital of spain is', 'completion': ' madrid.', 'tokens': 8, 'stop_reason': 'end'}
the capital of spain is madrid.
```

**JavaScript**, for example from a web page:

```js
const res = await fetch("http://localhost:8000/generate", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ prompt: "the capital of kenya is", temperature: 0 }),
});
const data = await res.json();
console.log(data.prompt + data.completion);
```

> To call it from a page served on a **different** address, the server must allow it (FastAPI's `CORSMiddleware`). From Node.js, or a page served by the same server, it works as is.

### Streaming vs waiting

`/generate` waits until the whole answer is ready. `/generate/stream` sends each character as soon as `stream()` yields it. Total time is the same, but with streaming the user starts reading after the **first** token. That's why ChatGPT "types" its answers: for a big model, a long answer can take many seconds.

> **Real-life example:** waiting is like getting a long WhatsApp message all at once after a minute of silence. Streaming is like watching the other person type it: same message, same time, but you start reading straight away.

![Timeline comparing a normal response that arrives all at once at the end with a streamed response that shows each token as soon as it is generated](/teaching/ai-agentic/images/use-streaming.svg)

### How this compares to real LLM APIs

Real APIs (OpenAI, Anthropic and others) differ in their details, but the shape is the same:

| Idea | Our API | Real LLM APIs (general shape) |
|---|---|---|
| Which model | always tiny GPT | a `model` field picks one |
| The input | `prompt`: plain text | usually `messages`: a list of turns (`system`, `user`, `assistant`) that the server formats into one prompt |
| Length limit | `max_tokens` | `max_tokens` (or similar) |
| Randomness | `temperature`, `top_k` | `temperature`, `top_p`, sometimes `top_k` |
| The answer | `completion` | the generated text, inside a message object |
| Why it stopped | `stop_reason`: `end` / `max_tokens` | a stop / finish reason: end of turn, length limit, stop sequence, tool call |
| Counting | `tokens` | `usage`: input and output tokens, used for **billing** |
| Streaming | `/generate/stream`, plain text | a `stream` option, sent as **server-sent events** (SSE) |
| Who may call | anyone | an **API key** in a header |

Once you've built this, an LLM API is no longer a black box. It's this server, with a much bigger model behind it.

---

## Part 4 — The same steps with a real model: GPT-2

Our tiny GPT has the same parts as real models (Lecture 9). So using a real model should follow the same steps. Let's check with **GPT-2** (124 million parameters), downloaded from Hugging Face with the `transformers` library.

```python
tokenizer = AutoTokenizer.from_pretrained("gpt2")          # 1. the tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2")       # 2. config + weights -> model
model.eval()
```

The first run downloads the model folder. These are the real files, exactly the kind Lecture 8 described:

| File | Size | What it is (Lecture 8) |
|---|---|---|
| `config.json` | 665 B | the settings (layers, width, heads) |
| `generation_config.json` | 124 B | default generation settings |
| `tokenizer.json`, `vocab.json`, `merges.txt` | 1.36 MB, 1.04 MB, 456 KB | the BPE tokenizer (Lecture 4) |
| `model.safetensors` | 548 MB | the weights |

```python
prompt = "The capital of India is"
ids = tokenizer(prompt, return_tensors="pt").input_ids     # 3. text -> token ids
print("tokens:", [tokenizer.decode(i) for i in ids[0]], "->", ids[0].tolist())

with torch.no_grad():
    logits = model(ids).logits[0, -1]                       # 4. one forward pass, last row
probs = torch.softmax(logits, dim=-1)
```

```python
# 5. the generate loop (greedy) — the very same loop as TinyGPT.generate in tiny_gpt.py
with torch.no_grad():
    for _ in range(12):
        next_id = model(ids).logits[0, -1].argmax()        # last row -> most likely token
        ids = torch.cat([ids, next_id.view(1, 1)], dim=1)  # append and run again
print("\ngreedy:", repr(tokenizer.decode(ids[0])))
```

We wrote the loop **by hand on purpose**, so you can see it is the same loop as our tiny GPT's `generate()`. In real projects you'd usually call `model.generate()`, which wraps this loop and adds a KV cache and the sampling options.

Real output (about 3 seconds on a laptop CPU, after the download):

```text
GPT-2 loaded: 124,439,808 parameters, 12 layers, 768 numbers per token, vocab 50,257

tokens: ['The', ' capital', ' of', ' India', ' is'] -> [464, 3139, 286, 3794, 318]

next-token guesses:
  ' the'        11.3%
  ' a'           5.8%
  ' home'        4.2%
  ' India'       4.1%
  ' now'         3.3%

greedy: 'The capital of India is the capital of the world. It is the capital of the'
```

- **124,439,808 parameters:** the exact number we worked out for GPT-2 small in Lecture 8.
- **5 tokens**, not 23: GPT-2's BPE tokenizer uses word pieces, and our tiny one uses single letters.
- The guesses are **spread out**: the top guess is only 11.3%. A big general model has seen countless ways to continue this sentence.

![Side by side comparison of the same five steps for the tiny GPT and GPT-2: tokenizer, model, encode, forward pass and generate loop, with real numbers](/teaching/ai-agentic/images/use-same-five-steps.svg)

### Why does GPT-2 say "the capital of the world"?

This is a real, unedited answer, and it teaches two lessons:

1. **GPT-2 is a small base model.** It was only pre-trained to continue internet text. It never had instruction tuning or RLHF (Lecture 4), so it isn't trying to *answer* you. It's just continuing a sentence in a plausible way. And at 124M parameters, it doesn't store many facts reliably.
2. **Greedy picking tends to loop.** "It is the capital of the…" repeats itself. Always choosing the single most likely token tends to fall into repeating patterns (Lecture 7). Sampling with temperature, or a repetition penalty, helps.

> Want a model that actually answers? Use an **instruction-tuned** model. Many small ones are on Hugging Face (search "Instruct"), or try **Ollama**, which runs them locally with one command. The code steps stay the same.

---

## Part 5 — How production serving differs

Our server is the real idea in miniature. Think of it as a **home kitchen** next to a **restaurant chain**: the recipe is the same, but the chain adds many kitchens, a booking system, billing, hygiene checks and a manager watching every table. A production LLM service adds layers around the same core:

![Our single-process tiny API compared with a simplified production LLM service: API gateway, scheduler with batching, GPU servers, streaming and monitoring](/teaching/ai-agentic/images/use-production.svg)

| | Our tiny API | A real LLM service |
|---|---|---|
| **Hardware** | one laptop CPU | many GPUs. Big models are split across several GPUs. |
| **Requests at once** | one at a time | **batching**: many users' requests share each GPU step (Lecture 7) |
| **Speed tricks** | none: recompute every step | **KV cache**, optimised GPU code, quantization (Lectures 7–8) |
| **Who may call** | anyone | **API keys** in every request |
| **Fair use** | none | **rate limits** per key: requests and tokens per minute |
| **Cost** | free | count input and output tokens per request, for **billing** |
| **Streaming** | plain text | **server-sent events (SSE)**: a standard streaming format |
| **Watching it** | uvicorn's log | **logging and monitoring**: latency, errors, usage, safety filters |

Every row is a job our `serve_api.py` already does in a tiny way, or one it would need before going public.

---

## Try it yourself

1. **Watch temperature work.** Run `python chat_cli.py --temperature 1.5` and type `the capital of` five times. Then try `--temperature 0`.
2. **Hit the limit.** Call `/generate` with `"max_tokens": 3` and check `stop_reason`.
3. **Break it on purpose.** Send `"top_k": 0`, `"prompt": ""` and a prompt with a capital letter. Which ones get 422, and which work? (Hint: `check()` lowercases the prompt.)
4. **Add a field.** Add `"seconds"` to `GenerateResponse` and fill it with how long generation took (`time.perf_counter()`).
5. **Sample GPT-2.** In `use_gpt2.py`, replace the `next_id = ...argmax()` line inside the loop with these two lines (keep the indentation):

   ```python
   logits = model(ids).logits[0, -1]
   next_id = torch.multinomial(torch.softmax(logits / 0.8, dim=-1), 1)  # sample at temperature 0.8
   ```

   Does it still repeat? One real run gave `The capital of India is a gritty bastion of capitalism and is "tree-lined`: no more loop, but still not an answer, because GPT-2 is a base model.

---

## Key takeaways

- **Load once, generate many times.** Loading is slow, generating is fast, so a runtime keeps the model in memory.
- A **generator** (`yield`) lets you stream: show each token the moment it's ready, so users start reading after the first one.
- **Stop conditions** (end token, `max_tokens`) and **sampling settings** (temperature, top-k) are a few lines of code. They are Lecture 7 in practice.
- A **web API** makes the model usable by every app: JSON in, JSON out. **Validate every request** (400 / 422) instead of crashing.
- Real LLM APIs have the same shape: a prompt or messages, `max_tokens`, `temperature`, a stop reason, token usage, and streaming via SSE. Production adds GPUs, batching, a KV cache, API keys, rate limits and monitoring.
- GPT-2 runs with the **same five steps** as our tiny GPT: tokenizer → config + weights → encode → forward pass → loop. A small **base** model continues text; it doesn't answer questions. That's what instruction tuning adds.
- Next: GPT-2 is just one model. In **Lecture 11** we meet the whole family: **foundation models**, LLMs, small models, image, video and **multimodal** models, and how to pick the right one for a job.
