<!-- asp:meta id=B12 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Deserialization never died

> **ASP-B12** · 🟡 201 · Year: 2023–2025 · Evidence: 🟥 Active exploitation (HF pickles) · 🟧 Vendor-patched (LangGrinch) · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [safe deserialization & code-data separation](../01-security-fundamentals/F12-injection-family-tree.md) · [supply-chain provenance](../01-security-fundamentals/F19-supply-chain.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed issue worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

**Classic insecure deserialization keeps coming back inside modern AI stacks in two forms: binary Python `pickle` model checkpoints (`JFrog` 2024 malicious Hub scan, `Sleepy Pickle`) and structured JSON object-hydration tags (`LangGrinch`, `CVE-2025-68664`, Dec 2025).** Whether arbitrary code fires via `pickle` `__reduce__()` on model load or secret extraction fires via unescaped `{"lc": 1}` serialization markers inside `langchain-core`, deserializing untrusted structures with instantiation privilege recreates decades-old RCE/secret-leak bugs. Eliminate executable serialization via **inert formats (`safetensors`, [`K25`](../07-defenses/techniques/K25-safe-model-formats.md))** and **strict schema escaping / key allowlists**.

## Timeline

| Date | Event |
|---|---|
| Feb 27, 2024 | JFrog documents ~100 malicious pickle models on Hugging Face (including `baller423` reverse shell) |
| Jun 11, 2024 | Trail of Bits publishes **Sleepy Pickle** research on silent in-memory weight tampering |
| Dec 4, 2025 | Yarden Porat (Cyata) reports `langchain-core` serialization injection (**LangGrinch**) |
| Dec 23, 2025 | NVD publishes `CVE-2025-68664` (`GHSA-c67j-w6g6-q2cm`, CNA `9.3` / NVD `8.2`); patched in `0.3.81` & `1.2.5` |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Hub["⬛ Malicious Hugging Face Checkpoint (.pt/.pkl)"]:::attacker -->|"torch.load() executes __reduce__"| Host["🤖 Training / Inference Worker"]:::neutral
    User["⬛ Crafted Input Containing JSON 'lc' Key"]:::attacker -->|"langchain-core loads() instantiates object"| LC["⚙️ LangChain Serializer<br/>(< 0.3.81 / 1.2.5)"]:::untrusted
    Host -->|"Shell / weight tamper (M05)"| Env["🟪 GPU Node & Secrets"]:::secret
    LC -->|"Env secret object instantiation"| Env
    linkStyle 0,1,2,3 stroke:#cf222e,stroke-width:3px
```

Both paths violate the same principle: **treating untrusted serialized inputs as constructor instructions rather than inert typed data (`F12`, `M05`)**.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant Store as 🌐 Model Hub / App Payload
    participant Loader as ⚙️ Pickle VM OR langchain-core loads()
    participant Host as 🟪 Secrets & Runtime Memory

    rect rgb(255, 244, 244)
        Note over Atk,Host: Track A: Model Binary Pickle RCE / Sleepy Pickle
        Atk->>Store: Uploads trojanized PyTorch .pt/.bin carrying __reduce__ opcodes
        Loader->>Store: Loads weights into memory via unguarded pickle deserialization
        Loader->>Host: Runs reverse shell (JFrog) OR silently alters weights (Sleepy Pickle)
    end
    rect rgb(245, 248, 255)
        Note over Atk,Host: Track B: LangGrinch JSON Marker Injection (CVE-2025-68664)
        Atk->>Store: Supplies dict/metadata containing {"lc": 1, "type": "secret", "id": ["ENV_VAR"]}
        Store->>Loader: dumps()/dumpd() serializes unescaped key, then loads() re-hydrates it
        Loader->>Host: secrets_from_env=True default resolves os.environ["ENV_VAR"] into output
    end
```

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Inference nodes and app runtimes hold cloud keys and environment variables |
| Exposure to untrusted content | ✅ | Downloaded third-party checkpoints or attacker-supplied `lc`-shaped JSON dictionaries |
| Ability to communicate externally | Optional | Malicious pickles establish outbound C2/reverse shells; LangGrinch extracts secrets into responses |

## Root cause, in principle terms

1. **Executable serialization (`M05`, `F12`):** Python `pickle` embeds arbitrary callable references directly in checkpoint archives so reading weights runs code automatically (`L15`).
2. **In-band type tag confusion (`A06`, `CVE-2025-68664`):** `langchain-core` used a plain reserved key (`"lc"`) inside generic JSON dictionaries to signal serialized LangChain objects without escaping user-controlled dicts. Because `secrets_from_env` defaulted to **`True`**, supplying `{"lc": 1, "type": "secret", "id": ["OPENAI_API_KEY"]}` tricked `loads()` into reading live `os.environ` secrets directly (`and instantiating internal classes`).
3. **Weak behavioral assumptions:** Waiting for a spawned shell (`bash` / `curl`) misses stealthier payloads (`Sleepy Pickle`) that patch weights in memory or read `os.environ` secrets purely through deserialized SDK objects.

## Vendor fix & disclosure

- **Hugging Face & PyTorch ecosystem:** Ecosystem shifted aggressively to `safetensors` (`K25`) as the default serialization format for weights alongside malware scanning, while PyTorch `2.6` switched `torch.load` default `weights_only=True`. **Critical caveat (`CVE-2025-32434`, CVSS `9.3`):** PyTorch versions `<= 2.5.1` remained vulnerable to **arbitrary RCE even when callers explicitly passed `weights_only=True`**, making upgrade to `>= 2.6.0` plus **`safetensors` migration (`K25`)** mandatory.
- **LangChain (`GHSA-c67j-w6g6-q2cm` / `CVE-2025-68664`):** Disclosed Dec 4, 2025; NVD published Dec 23, 2025. Fixed in **`langchain-core` `0.3.81`** and **`1.2.5`** by escaping user-controlled dictionaries containing `"lc"`, flipping **`secrets_from_env` default to `False`**, and enforcing strict **`allowed_objects`** class allowlisting (`parallel JS/TS fix in CVE-2025-68665`).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    In["🟥 Model File OR JSON Payload"]:::untrusted --> G["🟨 Safe Format Check (safetensors) +<br/>Sigstore Verification (K25) +<br/>Strict Key Escaping / Allowlist"]:::control
    G -->|"Pickle opcodes / unescaped tags rejected"| Safe["🟩 Inert Data Loaded Safely"]:::trusted
    linkStyle 1 stroke:#1a7f37,stroke-width:3px
```

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` Supply Chain · `LLM05:2025` Improper Output Handling |
| OWASP Top 10 Web (2021) | `A08:2021` Software and Data Integrity Failures |
| CWE | `CWE-502` Deserialization of Untrusted Data |
| MITRE ATLAS | `AML.T0010` ML Supply Chain Compromise |

## Lessons for builders

1. **Ban `pickle` checkpoints (`K25`, `Lab L15`):** Require `safetensors` + cryptographic artifact signatures (`Sigstore` model transparency) and reject `.pt` / `.pkl` / `.bin` model files in inference & eval loaders (`D14`).
2. **Never use in-band reserved keys without escaping (`CVE-2025-68664`):** Any serializer that interprets magic dictionary markers inside mixed user/system JSON must escape untrusted input structures rigorously and restrict instantiable classes via strict explicit allowlists (`F13`).
3. **Never rely solely on EDR process alerts:** Weight tampering inside Python (`Sleepy Pickle`) happens purely inside existing inference memory without spawning child shells (`M05`).

## Sources

- [JFrog Security (Feb 27, 2024), *Data Scientists Targeted by Malicious Hugging Face ML Models*](https://jfrog.com/blog/data-scientists-targeted-by-malicious-hugging-face-ml-models-with-silent-backdoor/)
- [Trail of Bits (Jun 11, 2024), *Exploiting ML Models with Pickle File Attacks (`Sleepy Pickle`)*](https://blog.trailofbits.com/2024/06/11/exploiting-ml-models-with-pickle-file-attacks-part-1/)
- [GitHub Advisory `GHSA-c67j-w6g6-q2cm` (`CVE-2025-68664`)](https://github.com/advisories/GHSA-c67j-w6g6-q2cm) · [THN coverage](https://thehackernews.com/2025/12/critical-langchain-core-vulnerability.html)
- **Practice & concept links:** [L15 · Pickle model code execution](../labs/L15-pickle-model/README.md) · [M05 · ML artifact supply chain](../05-classic-ml-attacks/M05-ml-artifact-supply-chain.md) · [K25 · Safe model formats](../07-defenses/techniques/K25-safe-model-formats.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B11 · ForcedLeak — a $5 expired-domain CSP bypass](B11-forcedleak.md) · [📚 Part 6](README.md) · [Next: B13 · Localhost is not a boundary ➡](B13-localhost-is-not-a-boundary.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
