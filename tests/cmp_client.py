#!/usr/bin/env python3
"""cmp_client.py PORT LABEL OUTDIR [--key KEY] [--model NAME] [--efforts none,high] [--seed N]

The Inkling-2-Mini test of 2026-11-26 against the earlier Q8 numbers (test 053 of 2026-11-24, same shapes):
  * prompt read: ~8.6K tokens of docs/DETAILS.md, thinking off, 64 tokens out (server timings);
  * short speed: a 38-token code request, 256 tokens, greedy and sampled (model defaults);
  * five tasks (tasks.py) at each effort, 6000 tokens at "none" and 12000 at "high", graded automatically.
Writes OUTDIR/results.jsonl and OUTDIR/summary.md."""
import argparse, json, os, re, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasks as T

ap = argparse.ArgumentParser()
ap.add_argument("port", type=int); ap.add_argument("label"); ap.add_argument("out")
ap.add_argument("--key"); ap.add_argument("--model", default="inkling")
ap.add_argument("--efforts", default="none,high"); ap.add_argument("--seed", type=int, default=1234)
ap.add_argument("--skip-speed", action="store_true"); ap.add_argument("--only")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
RES = open(os.path.join(a.out, "results.jsonl"), "a")

def chat(messages, max_tokens, effort=None, temperature=None, timeout=7200):
    body = {"model": a.model, "messages": messages, "max_tokens": max_tokens, "stream": False, "seed": a.seed}
    if effort is not None: body["reasoning_effort"] = effort
    if temperature is not None: body["temperature"] = temperature
    h = {"Content-Type": "application/json"}
    if a.key: h["Authorization"] = "Bearer " + a.key
    t = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request(
        f"http://127.0.0.1:{a.port}/v1/chat/completions", json.dumps(body).encode(), h), timeout=timeout))
    return r, time.time() - t

def record(d):
    d["label"] = a.label
    RES.write(json.dumps(d) + "\n"); RES.flush()
    print(json.dumps({k: v for k, v in d.items() if k not in ("answer_text", "thinking")})[:400], flush=True)

def answer_of(text):
    m = re.findall(r"ANSWER:\s*(.+)", text or "")
    return m[-1].strip().strip("*").strip() if m else None

def norm(s):
    return re.sub(r"[\s\*\$`\\{}]|\\boxed|\\frac", "", s or "").rstrip(".").upper()

def grade(name, want, text):
    if name == "T3-code":
        blocks = re.findall(r"```python\n(.*?)```", text or "", re.S)
        blocks = [b for b in blocks if "def solve" in b]
        if not blocks: return False, "no code block with solve()"
        src = blocks[-1] + "\n\nimport sys\nok = 0\n"
        for args, exp in want:
            src += f"try:\n    ok += solve({args[0]!r}, {args[1]!r}) == {exp!r}\nexcept Exception:\n    pass\n"
        src += "print(ok)\n"
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f: f.write(src)
        try:
            out = subprocess.run([sys.executable, "-I", f.name], capture_output=True, text=True, timeout=60).stdout.strip()
        except subprocess.TimeoutExpired:
            out = "timeout"
        finally:
            os.unlink(f.name)
        return out == str(len(want)), f"{out}/{len(want)} tests"
    got = answer_of(text)
    if got is None: return False, "no ANSWER line"
    if name == "T2-knights":
        g = sorted(set(re.findall(r"\b[A-E]\b", got.upper())))
        return g == sorted(want.split(",")), f"answered {','.join(g)} (right: {want})"
    if name == "T5-dice":
        g = norm(got).replace("DFRAC", "")
        m = re.search(r"(\d+)\s*/\s*(\d+)", got) or re.search(r"\{(\d+)\}\{(\d+)\}", got)
        ok = bool(m) and f"{m.group(1)}/{m.group(2)}" == want
        return ok, f"answered {got[:40]} (right: {want})"
    g = re.sub(r"[^\d-]", "", got)
    return g == want, f"answered {got[:30]} (right: {want})"

def timings(r):
    return r.get("timings") or {}

if not a.skip_speed:
    # prompt read: ~8.6K tokens of the fork's docs
    doc = open(os.environ.get("INK", os.path.expanduser("~/inkling2-p100")) + "/polystrata/docs/DETAILS.md").read()[:34000]
    r, wall = chat([{"role": "user", "content": doc + "\n\nSummarize the text above in three short bullet points."}], 64, "none")
    tm = timings(r)
    record({"task": "prompt-read", "effort": "none", "prompt_tokens": r["usage"]["prompt_tokens"], "wall_s": round(wall, 2),
            "prompt_tok_s": tm.get("prompt_per_second"), "decode_tok_s": tm.get("predicted_per_second"), "timings": tm})
    code = "Write a Python class implementing an LRU cache with get and put methods, with type hints and docstrings."
    for mode, temp in (("greedy", 0.0), ("sampled", None)):
        for rep in range(2):
            r, wall = chat([{"role": "user", "content": code}], 256, "none", temp)
            tm = timings(r)
            record({"task": f"speed-short-{mode}", "rep": rep, "prompt_tokens": r["usage"]["prompt_tokens"],
                    "completion_tokens": r["usage"]["completion_tokens"], "wall_s": round(wall, 2),
                    "decode_tok_s": tm.get("predicted_per_second"), "draft_n": tm.get("draft_n"),
                    "draft_accepted": tm.get("draft_n_accepted"), "finish": r["choices"][0].get("finish_reason")})

for eff in a.efforts.split(","):
    lim = 6000 if eff == "none" else 12000
    for name, f in T.TASKS:
        if a.only and name not in a.only.split(","): continue
        q, want = f()
        try:
            r, wall = chat([{"role": "user", "content": q}], lim, eff)
            msg = r["choices"][0]["message"]
            text = msg.get("content") or ""
            ok, why = grade(name, want, text)
            u = r["usage"]; tm = timings(r)
            record({"task": name, "effort": eff, "pass": ok, "why": why, "finish": r["choices"][0].get("finish_reason"),
                    "completion_tokens": u["completion_tokens"], "prompt_tokens": u["prompt_tokens"], "wall_s": round(wall, 1),
                    "tok_s_wall": round(u["completion_tokens"] / wall, 1), "decode_tok_s": tm.get("predicted_per_second"),
                    "draft_n": tm.get("draft_n"), "draft_accepted": tm.get("draft_n_accepted"),
                    "answer_text": text[-1500:], "thinking": (msg.get("reasoning_content") or "")[-800:]})
        except Exception as e:
            record({"task": name, "effort": eff, "pass": False, "why": f"error {e}"})
