#!/usr/bin/env python3
"""chat.py PORT PROMPT [--image FILE] [--max N] [--effort E] [--temp T]: one chat request, prints answer + timings."""
import argparse, base64, json, sys, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument("port", type=int); ap.add_argument("prompt")
ap.add_argument("--image"); ap.add_argument("--max", type=int, default=512)
ap.add_argument("--effort", default=None); ap.add_argument("--temp", type=float, default=None)
ap.add_argument("--key", default=None); ap.add_argument("--model", default="inkling")
a = ap.parse_args()
content = a.prompt
if a.image:
    b = base64.b64encode(open(a.image, "rb").read()).decode()
    mime = "image/png" if a.image.endswith(".png") else "image/jpeg"
    content = [{"type": "text", "text": a.prompt}, {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b}"}}]
body = {"model": a.model, "messages": [{"role": "user", "content": content}], "max_tokens": a.max, "stream": False}
if a.effort: body["reasoning_effort"] = a.effort
if a.temp is not None: body["temperature"] = a.temp
h = {"Content-Type": "application/json"}
if a.key: h["Authorization"] = "Bearer " + a.key
t = time.time()
r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions", json.dumps(body).encode(), h), timeout=3600))
dt = time.time() - t
m = r["choices"][0]["message"]
print("THINK:", (m.get("reasoning_content") or "")[:600].replace("\n", " "))
print("ANSWER:", (m.get("content") or "")[:1500])
print("USAGE:", json.dumps(r.get("usage")), "| timings:", json.dumps(r.get("timings")), f"| wall {dt:.1f}s", "| finish", r["choices"][0].get("finish_reason"))
