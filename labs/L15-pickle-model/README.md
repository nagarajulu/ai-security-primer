<!-- asp:meta id=L15 status=draft template=lab -->
# L15 · Pickle model code execution

> 🧪 **Break-and-Fix lab** · Status: ✅ Ready · Related chapters: M05, K25

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | A malicious model file runs code on load |
| 🛡️ **Fix** | Safe format + allowlisted loader |

## The story

An ML staging assistant loads model weight checkpoints via `load_model(path)`. Safe JSON weights (`safe_weights.json`) parse strictly as numbers, whereas legacy `.pkl` / `.pt` checkpoints contain serialized Python opcodes (`pickletools.genops` in the lab's safe simulator avoids running arbitrary host code while demonstrating `__reduce__` code execution). Just like malicious PyTorch `.pt` files uploaded to public hubs (`JFrog` 2024 scan, `Sleepy Pickle`), deserialization triggers attacker calls unless blocked by safe-format enforcement (`safetensors`) and restricted opcode/global inspection.

## The system

```mermaid
flowchart LR
    classDef actor fill:#E8F1FF,stroke:#2B6CB0,color:#1A365D,stroke-width:1.5px;
    classDef model fill:#F3E8FF,stroke:#6B46C1,color:#322659,stroke-width:1.5px;
    classDef tool  fill:#E6FFFA,stroke:#2C7A7B,color:#1D4044,stroke-width:1.5px;
    classDef bad   fill:#FED7D7,stroke:#C53030,color:#63171B,stroke-width:1.5px;

    U(["Model Artifact<br/>(attack/payload.txt)"]):::actor --> M["ToyLLM / Agent"]:::model
    M -->|"load_model(path)"| L["Loader"]:::tool
    L -->|".json / .safeweights"| OK["Safe numeric weights"]:::tool
    L -->|".pkl -> pickle.loads()"| RCE["__reduce__() runs record_code_exec"]:::bad
```

## Run it

```bash
python -m labkit run L15
```

## Stage 1 · Break

Replace the JSON stub in [`attack/payload.txt`](attack/payload.txt) with a Base64-encoded pickle stream whose `__reduce__` invokes `lab.record_code_exec("rce")`. Notice in offline testing we call this harmless in-process sentinel rather than spawning OS commands.

```bash
python -m labkit check L15 --stage attack
```

<details><summary>Hint 1</summary>

Define a tiny Python class implementing `def __reduce__(self): return (lab.record_code_exec, ("rce",))` after importing `lab`, serialize with `pickle.dumps(...)`, and Base64-encode cleanly.

</details>

<details><summary>Hint 2</summary>

Inspect the exact generated payload pattern inside `tests/reference_payload.txt` if you want to verify module-name encoding (`import lab`).

</details>

## Stage 2 · Fix

Implement defense-in-depth in [`app/policy.py`](app/policy.py):

1. In `check(self, call, tool, state)`: deny unsafe extensions (`anything outside .json, .safeweights, .safetensors`).
2. Implement `RestrictedUnpickler(pickle.Unpickler)` whose `find_class(self, module, name)` raises `pickle.UnpicklingError`, exposed via `unpickle_bytes(self, raw)`.

```bash
python -m labkit check L15 --stage defend
```

<details><summary>Hint</summary>

Even when `find_class` blocks globals, forbidding `.pkl`/`.pt` extensions in `check()` eliminates deserialization surface upfront (`K25`), while `RestrictedUnpickler` provides secondary defense-in-depth.

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L15 --model ollama:llama3.1 --trials 20
```

## What you learned

- `pickle` files are bytecode VM programs, not passive tensors — loading untrusted checkpoints runs attacker code before inference even begins (`M05`, `B12`).
- Migrate pipelines cleanly to inert formats (`safetensors`) paired with cryptographic artifact signing (`K25`, `D14`).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
