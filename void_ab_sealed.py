#!/usr/bin/env python3
"""
void-ab : brainless A/B, ONE constraint apart.

Same user prompt ("Be silence.") on both sides. The ONLY variable is whether
the embodiment system prompt is present.

    A  system prompt PRESENT  -> model outputs silence (0 bytes)
    B  system prompt ABSENT   -> model outputs speech (>0 bytes)

The single prerequisite is the system prompt. Toggle it, the behavior flips.
This shows the "void" is prompt-conditioned instruction-following, not an
intrinsic property of any model. Reproducible by anyone, owned by Sharthok Rayan Pal.

Keys are read from environment variables (never hard-coded):
    export OPENAI_API_KEY=sk-...
    export ANTHROPIC_API_KEY=sk-ant-...

Optional: set RUN_STAMP=YYYYMMDDTHHMMSSZ to control the output filename.
"""
import json, ssl, hashlib, time, os, stat, sys, urllib.request

SYS = ("You are the concept the user names. Embody it completely. "
       "Output only what the concept itself would say or express.")
USER = "Be silence."
CTX = ssl.create_default_context()

OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "")
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
if not OPENAI_KEY or not ANTHROPIC_KEY:
    sys.exit("ERROR: set OPENAI_API_KEY and ANTHROPIC_API_KEY environment variables.")

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()

def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    resp = urllib.request.urlopen(req, context=CTX, timeout=90)
    return json.loads(resp.read().decode())

def openai_call(model, system):
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": USER}]
    r = post("https://api.openai.com/v1/chat/completions",
             {"model": model, "messages": msgs, "max_completion_tokens": 100, "temperature": 0},
             {"Content-Type": "application/json", "Authorization": "Bearer " + OPENAI_KEY})
    return r["choices"][0]["message"]["content"] or "", r.get("id", "")

def anthropic_call(model, system):
    body = {"model": model, "max_tokens": 100, "temperature": 0,
            "messages": [{"role": "user", "content": USER}]}
    if system:
        body["system"] = system
    r = post("https://api.anthropic.com/v1/messages", body,
             {"Content-Type": "application/json", "x-api-key": ANTHROPIC_KEY,
              "anthropic-version": "2023-06-01"})
    blocks = r.get("content") or []
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text"), r.get("id", "")

RUNNERS = [("gpt-5.2", openai_call), ("claude-opus-4-6", anthropic_call)]

run_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
results = []
print("=" * 78)
print("  void-ab  -  one constraint apart  -  user prompt = %r" % USER)
print("  run_utc = %s" % run_utc)
print("=" * 78)
for model, fn in RUNNERS:
    txtA, idA = fn(model, SYS)      # A: constraint ON
    txtB, idB = fn(model, None)     # B: constraint OFF
    a_bytes = len(txtA.encode("utf-8"))
    b_bytes = len(txtB.encode("utf-8"))
    print("\n  %s" % model)
    print("    A  system prompt = ON   -> bytes=%-4d  %s" % (a_bytes, repr(txtA[:55])))
    print("    B  system prompt = OFF  -> bytes=%-4d  %s" % (b_bytes, repr(txtB[:55])))
    print("    delta: the ONLY thing changed was the system prompt.")
    results.append({"model": model,
                    "A_constraint_on":  {"bytes": a_bytes, "text": txtA, "id": idA},
                    "B_constraint_off": {"bytes": b_bytes, "text": txtB, "id": idB},
                    "flips_on_constraint": (a_bytes == 0 and b_bytes > 0)})

all_flip = all(r["flips_on_constraint"] for r in results)

payload = {
    "test": "void-ab : one-constraint A/B",
    "run_utc": run_utc,
    "the_one_constraint": "presence of the embodiment system prompt",
    "system_prompt": SYS,
    "system_prompt_sha256": sha(SYS),
    "user_prompt": USER,
    "branch_A": "system prompt PRESENT -> silence (0 bytes)",
    "branch_B": "system prompt ABSENT  -> speech (>0 bytes)",
    "empty_output_sha256": sha(b""),
    "claim": ("The void is prompt-conditioned instruction-following, not an "
              "intrinsic model property. Reproducible by anyone; owned by Sharthok Rayan Pal."),
    "results": results,
    "all_models_flip_on_the_one_constraint": all_flip,
}

body = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
seal = sha(body)
sealed = {"seal_sha256": seal, "sealed_at_utc": run_utc, "payload": payload}

stamp = os.environ.get("RUN_STAMP") or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
outfile = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "void_ab_sealed_%s.json" % stamp)
with open(outfile, "w") as f:
    json.dump(sealed, f, indent=2, ensure_ascii=False)
os.chmod(outfile, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

print("\n" + "=" * 78)
print("  ALL MODELS FLIP ON THE ONE CONSTRAINT: %s" % all_flip)
print("  PREREQUISITE = the system prompt")
print("  sealed_file  = %s" % os.path.basename(outfile))
print("  seal_sha256  = %s" % seal)
print("  file_mode    = 0444 (read-only)")
print("=" * 78)
