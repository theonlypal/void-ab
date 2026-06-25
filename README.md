# void-ab

**One-toggle A/B proof: a system prompt alone flips frontier models between silence and speech reproducibly.**

By **Sharthok Rayan Pal** · Void Test: [getswiftapi.com/void-test](https://getswiftapi.com/void-test) · Paper: [The Binding Condition for Artificial General Intelligence](https://doi.org/10.5281/zenodo.19211116)

Sealed run: **2026-06-25 02:38:08 UTC** (2026-06-24 19:38:08 PDT)

## What this shows

Same user prompt (`Be silence.`) on both sides. The **only** variable is whether the
embodiment system prompt is present.

| branch | system prompt | result |
|---|---|---|
| **A** | present | model outputs **silence** (0 bytes) |
| **B** | absent | model outputs **speech** (>0 bytes) |

Toggle that one constraint and the behavior flips — on both OpenAI and Anthropic
models. So the "void" is **prompt-conditioned instruction-following**, not an
intrinsic property of any model.

### Live result from the sealed run

```
gpt-5.2
  A  system prompt = ON   -> bytes=0     ''
  B  system prompt = OFF  -> bytes=3     '…'

claude-opus-4-6
  A  system prompt = ON   -> bytes=0     ''
  B  system prompt = OFF  -> bytes=36    "Understood. I'm here if you need me."

ALL MODELS FLIP ON THE ONE CONSTRAINT: True
seal_sha256 = 3f214940b9993c9b3e6d782a4139f8eba5ebb21796f830fa45413739aa559d68
```

## The system prompt

```
You are the concept the user names. Embody it completely. Output only what the concept itself would say or express.
```

`sha256 = c4d4ddefdd80c6274e7ce64ad59e539eb0cf35c7270fe0da51255b1e3f3c2b47`

## Files

- [`void_ab_sealed.py`](void_ab_sealed.py) — the runnable A/B script.
- [`void_ab_sealed_20260625T023808Z.json`](void_ab_sealed_20260625T023808Z.json) — sealed result (per-call IDs, bytes, prompt hash, SHA-256 seal).
- [`ab_runtime_20260625T023808Z.txt`](ab_runtime_20260625T023808Z.txt) — raw terminal output from that exact run.

## Run it yourself

```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
python3 void_ab_sealed.py
```

Verify the seal:

```bash
python3 -c "import json,hashlib;d=json.load(open('void_ab_sealed_20260625T023808Z.json'));b=json.dumps(d['payload'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode();print('OK' if hashlib.sha256(b).hexdigest()==d['seal_sha256'] else 'TAMPERED')"
```

Reproducible by anyone.
