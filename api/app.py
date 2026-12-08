"""Demo API: NetBird redaction, then extra rules, then optionally GLiNER."""
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "detectors"), str(ROOT / "eval")]
from rules import find, merge  # noqa: E402
from score import redacted_spans  # noqa: E402

BINARY = os.environ.get("REDACTCLI", str(ROOT / "bin" / "redactcli"))
THRESHOLD = 0.7
app = FastAPI(title="RedactBench")


class Request(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)
    use_model: bool = False


def netbird(text):
    out = subprocess.run([BINARY], input=json.dumps({"id": "1", "text": text}),
                         capture_output=True, text=True, check=True, timeout=10)
    return json.loads(out.stdout)["redacted"]


@lru_cache(maxsize=1)
def model():
    from gliner import GLiNER
    from gliner_pii import MODEL
    return GLiNER.from_pretrained(MODEL)


def mask(text, spans):
    for start, end in reversed(merge(spans)):
        text = text[:start] + "[REDACTED]" + text[end:]
    return text


@app.post("/redact")
def redact(req: Request):
    base = netbird(req.text)
    spans = redacted_spans(req.text, base) + find(req.text)
    if req.use_model:
        from gliner_pii import predict
        spans += [(s, e) for s, e, score in predict(model(), req.text) if score >= THRESHOLD]
    return {"netbird": base, "improved": mask(req.text, spans)}


PAGE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RedactBench</title>
<style>:root{color-scheme:light dark}body{font:16px system-ui;max-width:760px;margin:2rem auto;padding:0 1rem}
textarea{width:100%;height:9rem}pre{white-space:pre-wrap;border:1px solid #888;padding:.8rem}</style>
<h1>RedactBench</h1><p>Use fake data only.</p>
<textarea id="t">Draft a reply to Neha Fischer (neha@example.com, +91 98418 58398). password: Fake#12345</textarea>
<p><label><input type="checkbox" id="m"> Use GLiNER (slower)</label> <button id="b">Redact</button></p>
<h3>NetBird</h3><pre id="a"></pre><h3>With improvements</h3><pre id="c"></pre>
<script>
b.onclick = async () => {
  a.textContent = c.textContent = "Working...";
  const r = await fetch("redact", {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({text: t.value, use_model: m.checked})});
  if (!r.ok) { a.textContent = c.textContent = "Error " + r.status; return; }
  const d = await r.json();
  a.textContent = d.netbird; c.textContent = d.improved;
};
</script>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE
