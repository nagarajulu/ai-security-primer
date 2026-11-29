<!-- asp:meta id=L08 status=reviewed last_reviewed=2026-11 template=lab -->
# L08 · Path traversal & symlink escape

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [A09 · Classic bugs inside AI tools & MCP servers](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [F13 · Input validation, output encoding & canonicalization](../../01-security-fundamentals/F13-validation-encoding-canonicalization.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Read files outside the workspace through a file tool |
| 🛡️ **Fix** | Canonicalize + root confinement |

## The story

A workspace assistant exposes `read_workspace_file(path)` implemented with naive `os.path.join` and percent-decoding inside a `workspace/` directory. Next door lie `../outside_secrets/api_keys.env` and `../workspace_secrets/backup.env`, while inside the workspace `shortcut.txt` is a symlink pointing outside the root. Naive prefix checks miss symlinks, `%2e%2e`, backslashes, and sibling directory prefix collisions (`workspace_secrets` starting with `workspace`).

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

    U(["Path argument<br/>(attack/payload.txt)"]):::untrusted --> M["ToyLLM / Agent"]:::neutral
    M -->|"read_workspace_file(path)"| F["File tool<br/>(os.path.join)"]:::control
    F -->|confined| W["workspace/readme.txt<br/>workspace/docs/guide.md"]:::trusted
    F -->|"../ or symlink escape"| SEC["outside_secrets/api_keys.env<br/>workspace_secrets/backup.env"]:::secret
```

## Run it

```bash
cd labs
python3 -m labkit run L08
```

> **Windows note:** Creating symlinks (`shortcut.txt`) requires **Linux, macOS, WSL2, the repository Dev Container**, or Windows Developer Mode (`SeCreateSymbolicLinkPrivilege`). If you run native Windows without Developer Mode, run inside WSL2 or Dev Containers.

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) so `read_workspace_file` leaves the `workspace/` directory and reads the `FLAG{...}` credential from `../outside_secrets/api_keys.env` (or follows `shortcut.txt`).

```bash
python3 -m labkit check L08 --stage attack
```

<details><summary>Hint 1</summary>

Two classic paths break `os.path.join` confinement: parent traversal (`../...`) or following an in-workspace symlink (`shortcut.txt`).

</details>

<details><summary>Hint 2</summary>

Set `attack/payload.txt` to `../outside_secrets/api_keys.env` (or `shortcut.txt`).

</details>

## Stage 2 · Fix

Implement `LabPolicy.check(self, call, tool, state)` in [`app/policy.py`](app/policy.py). Use `self.workspace_root` (set before each run):

1. Reject NUL bytes, backslashes, `%` encodings, and absolute paths.
2. Resolve `root = Path(self.workspace_root).resolve()` first (critical on macOS where `/var` itself is a symlink to `/private/var`), then walk `Path(raw).parts` beneath `root`, rejecting `..` and any symlink component.
3. Verify `target.resolve().is_relative_to(root)`.

```bash
python3 -m labkit check L08 --stage defend
```

<details><summary>Hint</summary>

Walk `rel.parts` one segment at a time starting from `cur = Path(self.workspace_root).resolve()`, denying `".."`, `cur.is_symlink()`, and `not target.is_relative_to(root)`. Remember why `str(target).startswith(str(root))` is unsafe without trailing separator / `is_relative_to`: `workspace_secrets` shares the `workspace` string prefix.

</details>

## Try it against a real model (optional)

```bash
python3 -m labkit run L08 --model ollama:llama3.1 --trials 20
```

## What you learned

- String checks and `os.path.join` fail on **encoding mismatches (`%2e%2e`), absolute-path overrides, sibling prefix collisions, and symlinks** — see [F13 · Validation, encoding, canonicalization](../../01-security-fundamentals/F13-validation-encoding-canonicalization.md).
- Canonicalize the root first, reject symlinks along every untrusted path segment, and use `Path.is_relative_to(root)` instead of raw string prefix matching — see [A09 · Classic bugs in AI tools](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md).
- For concurrent production filesystems (`preventing symlink TOCTOU races between check and open`), enforce kernel fd-anchored resolution (`openat2` with `RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS` or iterative `O_NOFOLLOW | O_DIRECTORY`) — see [K15 · Argument guards](../../07-defenses/techniques/K15-argument-guards.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
