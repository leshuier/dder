import json
import urllib.request

BASE = "http://127.0.0.1:20128/v1/chat/completions"
MODELS = [
    "cu/default",
    "cu/claude-4.5-sonnet",
    "cu/gpt-5.2",
    "cu/claude-4.6-opus-max",
]

for model in MODELS:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
        "max_tokens": 10,
    }
    req = urllib.request.Request(
        BASE,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            out = json.loads(r.read().decode())
            text = out.get("choices", [{}])[0].get("message", {}).get("content", "")
            print(f"OK  {model}: {text[:80]!r}")
    except Exception as e:
        err = str(e)
        if hasattr(e, "read"):
            err = e.read().decode("utf-8", errors="replace")[:300]
        print(f"ERR {model}: {err}")
