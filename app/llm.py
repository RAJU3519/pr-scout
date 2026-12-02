import os
import requests

def chat(prompt):
    base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    models = [os.getenv("PRIMARY_MODEL", "qwen2.5:3b"),
              os.getenv("FALLBACK_MODEL", "qwen2.5:1.5b")]
    for model in models:
        try:
            r = requests.post(f"{base}/api/chat", json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0.1}
            }, timeout=int(os.getenv("REQUEST_TIMEOUT", "90")))
            r.raise_for_status()
            answer = r.json().get("message", {}).get("content", "").strip()
            if answer:
                return answer
        except Exception as exc:
            print(f"[LLM] {model} failed: {exc}")
    raise RuntimeError("Primary and fallback LLM calls both failed")
