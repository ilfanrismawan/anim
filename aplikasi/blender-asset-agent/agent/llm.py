"""Minimal OpenAI-compatible chat client (stdlib only). Works with any server exposing /v1/chat/completions:
Ollama (http://localhost:11434/v1), LM Studio (http://localhost:1234/v1), llama.cpp server, vLLM, or hosted
providers of open-weight models. Images are sent as base64 data URLs for vision-capable (VLM) models."""
import base64, json, os, pathlib, urllib.request


class ChatModel:
    def __init__(self, base_url, model, api_key=None, temperature=0.2, max_tokens=3000, timeout=3600):
        # timeout is generous on purpose: a 7B model on CPU runs at ~1.5 tokens/s (one script ≈ 10–20 min)
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model, self.temperature, self.max_tokens, self.timeout = model, temperature, max_tokens, timeout
        self.api_key = api_key or os.environ.get("AGENT_API_KEY", "")

    def chat(self, messages):
        body = json.dumps({"model": self.model, "messages": messages, "temperature": self.temperature,
                           "max_tokens": self.max_tokens}).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(self.url, data=body, headers=headers)
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


def image_part(path, max_side=512):
    """Encode an image file as an OpenAI-style image_url content part."""
    raw = pathlib.Path(path).read_bytes()
    try:  # downscale to keep requests small for local VLMs
        from io import BytesIO
        from PIL import Image
        im = Image.open(BytesIO(raw)).convert("RGB"); im.thumbnail((max_side, max_side))
        buf = BytesIO(); im.save(buf, "JPEG", quality=88); raw, mime = buf.getvalue(), "image/jpeg"
    except Exception:
        mime = "image/png"
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64.b64encode(raw).decode()}"}}
