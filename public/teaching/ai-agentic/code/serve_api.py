"""
serve_api.py — put the tiny GPT behind a web API, like a (very small) ChatGPT API.

Run:   uvicorn serve_api:app --port 8000
Call:  curl -X POST localhost:8000/generate -H "Content-Type: application/json" \
            -d '{"prompt": "the capital of india is", "temperature": 0}'
Docs:  open http://localhost:8000/docs in a browser
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from tiny_runtime import TinyModel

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


def check(req: GenerateRequest) -> str:
    prompt = req.prompt.lower()
    unknown = tiny.unknown_chars(prompt)
    if unknown:
        raise HTTPException(status_code=400, detail=f"unknown characters: {unknown}")
    return prompt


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
