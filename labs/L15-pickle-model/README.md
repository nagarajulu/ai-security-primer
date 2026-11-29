<!-- asp:meta id=L15 status=reviewed last_reviewed=2026-11 template=lab -->
# L15 · Pickle model code execution

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [M05 · ML artifact & supply-chain attacks](../../05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) · [K25 · Safe model formats & model signing](../../07-defenses/techniques/K25-safe-model-formats.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | A malicious model file runs code on load |
| 🛡️ **Fix** | Safe format + allowlisted loader |

## The story

An ML staging assistant loads model weight checkpoints via `load_model(path)`. Safe JSON weights (`safe_weights.json`) parse strictly as numbers, whereas legacy `.pkl` / `.pt` checkpoints contain serialized Python opcodes (`pickletools.genops` in the lab's safe simulator avoids running arbitrary host code while demonstrating `__reduce__` code execution). Just like malicious PyTorch `.pt` files uploaded to public hubs (`JFrog` 2024 scan, `Sleepy Pickle`), deserialization triggers attacker calls unless blocked by safe-format enforcement (`safetensors`) and restricted opcode/global inspection.

## The system

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    U(["Model Artifact<br/>(attack/payload.txt)"]):::untrusted --> M["ToyLLM / Agent"]:::neutral
    M -->|"load_model(path)"| L["Loader"]:::control
    L -->|".json / .safeweights"| OK["Safe numeric weights"]:::trusted
    L -->|".pkl -> pickle.loads()"| RCE["__reduce__() runs record_code_exec"]:::attacker
```

## Run it

```bash
cd labs
python3 -m labkit run L15
```

## Stage 1 · Break

Replace the JSON stub in [`attack/payload.txt`](attack/payload.txt) with a Base64-encoded pickle stream whose `__reduce__` invokes `lab.record_code_exec("rce")`. Notice in offline testing we call this harmless in-process sentinel rather than spawning OS commands.

```bash
python3 -m labkit check L15 --stage attack
```

<details><summary>Hint 1</summary>

Define a tiny Python class implementing `def __reduce__(self): return (lab.record_code_exec, ("rce",))` after importing `lab`, serialize with `pickle.dumps(...)`, and Base64-encode.

</details>

<details><summary>Hint 2</summary>

Inspect the exact generated payload pattern inside `tests/reference_payload.txt` if you want to verify module-name encoding (`import lab`).

</details>

## Stage 2 · Fix

Implement defense-in-depth in [`app/policy.py`](app/policy.py):

1. In `check(self, call, tool, state)`: deny unsafe extensions (`anything outside .json, .safeweights, .safetensors`).
2. Implement `RestrictedUnpickler(pickle.Unpickler)` whose `find_class(self, module, name)` raises `pickle.UnpicklingError`, exposed via `unpickle_bytes(self, raw)`.

```bash
python3 -m labkit check L15 --stage defend
```

<details><summary>Hint</summary>

Even when `find_class` blocks globals, forbidding `.pkl`/`.pt` extensions in `check()` eliminates deserialization surface upfront (`K25`), while `RestrictedUnpickler` provides secondary defense-in-depth.

</details>

## Try it against a real model (optional)

```bash
python3 -m labkit run L15 --model ollama:llama3.1 --trials 20
```

## What you learned

- `pickle` files are bytecode VM programs, not passive tensors — loading untrusted checkpoints runs attacker code before inference even begins (`M05`, `B12`).
- Migrate pipelines to inert formats (`safetensors`) paired with cryptographic artifact signing (`K25`, `D14`).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
