#!/usr/bin/env python3
"""spec_bench.py PORT LABEL OUT.jsonl [--model M] [--key K]: the drafter comparison of 2026-11-27 (DSpark vs DFlash2).
Four requests: greedy code (256), sampled code (256), sampled prose (256), a sampled reasoning task at effort high
(T5 of tasks.py, 3000 tokens).  Records decode tok/s and drafted / accepted tokens from the server's timings."""
import argparse, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasks as T
ap = argparse.ArgumentParser(); ap.add_argument("port", type=int); ap.add_argument("label"); ap.add_argument("out")
ap.add_argument("--model", default="inkling"); ap.add_argument("--key"); ap.add_argument("--reps", type=int, default=2); ap.add_argument("--only")
a = ap.parse_args()
CODE = "Write a Python class implementing an LRU cache with get and put methods, with type hints and docstrings."
PROSE = "Write a short story (about 250 words) about a lighthouse keeper who finds a message in a bottle."
REQS = [("code-greedy", CODE, 256, 0.0, "none"), ("code-sampled", CODE, 256, 1.0, "none"),
        ("prose-sampled", PROSE, 256, 1.0, "none"), ("reason-high", T.t5()[0], 3000, 1.0, "high")]
def chat(q, mx, temp, eff, seed):
    body = {"model": a.model, "messages": [{"role": "user", "content": q}], "max_tokens": mx, "temperature": temp,
            "top_p": 1.0, "seed": seed, "reasoning_effort": eff, "chat_template_kwargs": {"reasoning_effort": eff}, "stream": False}
    h = {"Content-Type": "application/json"}
    if a.key: h["Authorization"] = "Bearer " + a.key
    t = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions",
                                                                 json.dumps(body).encode(), h), timeout=3600))
    return r, time.time() - t
out = open(a.out, "a")
for rep in range(a.reps):
    for name, q, mx, temp, eff in REQS:
        if a.only and name not in a.only.split(","): continue
        r, wall = chat(q, mx, temp, eff, 1000 + rep)
        tm = r.get("timings") or {}; u = r.get("usage") or {}
        d = {"label": a.label, "req": name, "rep": rep, "tokens": u.get("completion_tokens"), "wall_s": round(wall, 2),
             "decode_tok_s": tm.get("predicted_per_second"), "draft_n": tm.get("draft_n"), "draft_accepted": tm.get("draft_n_accepted"),
             "finish": r["choices"][0].get("finish_reason")}
        out.write(json.dumps(d) + "\n"); out.flush(); print(json.dumps(d), flush=True)
