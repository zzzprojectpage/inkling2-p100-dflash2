#!/usr/bin/env python3
"""long_ctx.py PORT CHARS OUT.json [--key K] [--model M]: a needle-in-a-haystack request of CHARS characters of the
fork's docs (~3 characters a token), a code word hidden near the start; thinking off, 64 tokens. Prints timings."""
import argparse, json, os, time, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("port", type=int); ap.add_argument("chars", type=int); ap.add_argument("out")
ap.add_argument("--key"); ap.add_argument("--model", default="inkling"); ap.add_argument("--max", type=int, default=64); a = ap.parse_args()
text = open(os.environ.get("LONG_DOCS", "/tmp/long-docs.txt")).read()[:a.chars]
cut = len(text) // 20
text = text[:cut] + "\n\nNote for the reader: the secret code word is PELICAN-47.\n\n" + text[cut:]
q = text + "\n\nQuestion: what is the secret code word mentioned in the note above? Reply with the code word only."
body = {"model": a.model, "messages": [{"role": "user", "content": q}], "max_tokens": a.max, "reasoning_effort": "none", "seed": 1}
h = {"Content-Type": "application/json"}
if a.key: h["Authorization"] = "Bearer " + a.key
t = time.time()
r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions", json.dumps(body).encode(), h), timeout=7200))
d = {"chars": a.chars, "wall_s": round(time.time() - t, 1), "usage": r.get("usage"), "timings": r.get("timings"),
     "answer": r["choices"][0]["message"].get("content"), "thinking": (r["choices"][0]["message"].get("reasoning_content") or "")[-600:], "found": "PELICAN-47" in (r["choices"][0]["message"].get("content") or "")}
json.dump(d, open(a.out, "w"), indent=1); print(json.dumps(d))
