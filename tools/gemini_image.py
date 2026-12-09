"""Generate one image with the Gemini API (Nano Banana), using the owner's own Google key.

The key is read from the GEMINI_API_KEY line of comics/overtime/.env (never committed, never printed),
or from the GEMINI_API_KEY environment variable if that file has no key.

Usage:
  python gemini_image.py --check
  python gemini_image.py --out panels/1.1.png --aspect 16:9 --prompt "..." [--ref sheet.png ...] [--model NAME] [--size 2K]
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://generativelanguage.googleapis.com/v1beta"


def load_key():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                v = line.split("=", 1)[1].strip().strip('"').strip("'")
                if len(v) > 20:
                    return v
    v = os.environ.get("GEMINI_API_KEY", "")
    return v if len(v) > 20 else ""


def call(method, url, key, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(msg)["error"]["message"]
        except Exception:
            pass
        raise SystemExit(f"Gemini API error {e.code}: {msg}")


def image_models(key):
    names, token = [], ""
    while True:
        d = call("GET", f"{API}/models?pageSize=200" + (f"&pageToken={token}" if token else ""), key)
        for m in d.get("models", []):
            n = m["name"].split("/", 1)[1]
            if "image" in n and "generateContent" in m.get("supportedGenerationMethods", []):
                names.append(n)
        token = d.get("nextPageToken", "")
        if not token:
            return names


def pick(names):
    pro = sorted(n for n in names if "pro" in n and "image" in n)
    return (pro or sorted(names))[-1] if names else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prompt")
    ap.add_argument("--out")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--size", default="2K")
    ap.add_argument("--model", default="")
    ap.add_argument("--ref", action="append", default=[])
    a = ap.parse_args()

    key = load_key()
    if not key:
        raise SystemExit("No Gemini key found. Paste it after GEMINI_API_KEY= in " + str(ROOT / ".env"))
    if a.check:
        names = image_models(key)
        print("key works; image models:", ", ".join(names) or "none")
        print("would use:", pick(names))
        return
    model = a.model or pick(image_models(key))
    parts = [{"text": a.prompt}]
    for r in a.ref:
        mime = mimetypes.guess_type(r)[0] or "image/png"
        parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(Path(r).read_bytes()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": a.aspect, "imageSize": a.size}}}
    d = call("POST", f"{API}/models/{model}:generateContent", key, body)
    for cand in d.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            if "inlineData" in p:
                Path(a.out).parent.mkdir(parents=True, exist_ok=True)
                Path(a.out).write_bytes(base64.b64decode(p["inlineData"]["data"]))
                print("saved", a.out, "model", model, "usage", json.dumps(d.get("usageMetadata", {})))
                return
    reason = d.get("promptFeedback") or [c.get("finishReason") for c in d.get("candidates", [])]
    raise SystemExit(f"No image returned: {reason}")


if __name__ == "__main__":
    main()
