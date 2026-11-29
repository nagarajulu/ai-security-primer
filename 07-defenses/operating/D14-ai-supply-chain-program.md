<!-- asp:meta id=D14 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# AI supply-chain program

> **ASP-D14** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Unchecked `npx install`, Hugging Face `.pt` downloads, and community marketplace "skills" turn developer laptops and CI runners into open doors (`postmark-mcp`, `ClawHavoc`, `JFrog pickles`, `slopsquatting`).** An **AI Supply-Chain Program** applies classic third-party dependency discipline (`F19`) uniformly across four AI asset types — **models/adapters**, **MCP servers**, **agent skills/prompts/rules files**, and **hallucinated PyPI/npm packages** — via gated intake, **AI Bills of Materials (`AI BOM`)**, artifact signing (`K25`), and hash-pinned registries (`K16`).

## 🧠 Everyday analogy

A hospital pharmacy never lets individual doctors order unlabelled vials straight from social-media sellers (`npx unknown@latest`) and inject them immediately; every drug enters through a verified intake dock tracking lot numbers, manufacturer signatures, tamper-evident seals, and recall lists. Your AI gateway needs that exact intake dock for external models, MCP servers, and skills.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    subgraph Ext ["Unverified External Sources"]
        M["Models / LoRAs (Hub)"]:::untrusted
        MCP["MCP Servers & Skills"]:::untrusted
        PKG["LLM-Suggested Deps"]:::untrusted
    end
    M --> Gate["🟨 AI Intake Pipeline:<br/>1 · Require safetensors + Sigstore (K25)<br/>2 · Audit Code & Pin Manifests (K16)<br/>3 · Vetted Internal Mirror (F19 / A15)<br/>4 · Record Signed AI BOM"]:::control
    MCP --> Gate
    PKG --> Gate
    Gate --> Mirror["🟩 Approved Internal Registry &<br/>Locked AI BOM Inventory"]:::trusted
```

## How it works

1. **Maintain a single live AI Bill of Materials (`AI BOM`):** Track every model checkpoint (SHA-256 + base lineage + training dataset provenance), MCP server package (`version + tool manifest digest`), skill/rules pack, and vector embedding model running across dev and prod (`F19`, `S07`).
2. **Gate external model artifacts by format risk tier, conversion isolation & offline runtime delivery (`M05`, `K25`):** Require **`safetensors`** (`ban pickle/.pt/.pkl in serving`), render `tokenizer_config.json` `chat_template` and `GGUF` templates inside **`Jinja2 SandboxedEnvironment`**, convert unavoidable legacy `.pt` weights inside **ephemeral networkless microVMs (`K17`)**, and block `ONNX` external-data paths and `trust_remote_code=True`. Because Kubernetes admission controllers (Kyverno / Sigstore Policy Controller) only validate container image refs and **cannot block runtime `huggingface_hub`/S3 pulls inside running pods**, deliver weights via signed **OCI modelcar (`ORAS`)/CSI volumes** or a dedicated **Sigstore-verifying `initContainer`** (`--certificate-identity` + `--certificate-oidc-issuer`) scoped with read-only per-model registry/S3 IAM, while enforcing **`HF_HUB_OFFLINE=1` + `NetworkPolicy` egress blocking (`K18`)** on serving containers (`pinned immutable SHAs, never main`).
3. **Gate MCP servers, skills, & IDE extensions (`A16`, `D07`, `S07`):** Route engineers to an **internal approved MCP registry** (`S08`) rather than open `npx @latest` installs (`postmark-mcp` lesson); scan skills/rules for invisible Unicode (`K22`) and poisoned prompts (`A08`); pin `tools/list` SHA-256 hashes (`L06`) and monitor post-install updates continuously.
4. **Stop slopsquatting (`A15`) via artifact mirrors & fast-lane SLAs:** Mirror vetted PyPI/npm/container packages internally and configure dev/CI package managers (`pip`, `npm`) to reject unregistered external typos or brand-new unverified packages (`F19`). Prevent shadow workarounds by committing to a **documented `<24h` fast-lane package intake SLA** (automated `SLSA`/provenance/Sigstore scan + sandbox smoke test) rather than multi-week ticket queues (`D09`).

### Shadow AI & Shadow MCP (`MCP09:2025`) Discovery, Containment & Paved-Road Onboarding

Blocking unapproved tools without a clean sanctioned alternative merely drives developers onto personal laptops (`Samsung` lesson, `D15`):

1. **Detect shadow AI across three telemetry planes:**
   - **Network / `SWG` / `CASB`:** Monitor DNS and HTTPS egress for unapproved GenAI SaaS endpoints, Shadow inference gateways, and secret-bearing uploads.
   - **IdP / OAuth Consent & SaaS Logs:** Audit enterprise SSO / OAuth consent grants (`Google Workspace`, `Microsoft 365`, `Slack`, `GitHub`) that hand broad workspace scopes to unvetted third-party AI bots.
   - **Endpoint / `MDM` / `EDR`:** Inventory unapproved IDE extensions (`S02`), agent browser extensions, rogue local model listeners (`Ollama`/`LM Studio` on `11434`, `A17`), and local `npx`/`uvx` `stdio` MCP subprocesses (`MCP09:2025`).
2. **Pair Acceptable Use Policy (`AUP`) + graduated `DLP` (`D15`):** Block high-risk secret/PII uploads to external AI URLs via endpoint/CASB DLP while showing an automatic splash link redirecting employees to the approved internal portal.
3. **Make the "Paved Road" faster than going around it (`S08`):** Funnel teams onto a single enterprise-hosted gateway ([S08](../../08-system-design/S08-mcp-gateway.md)) with SSO login, pre-negotiated `ZDR`/BAA contracts (`D15`), vetted internal MCP connectors (`S07`), and tiered **[Vendor TPRM intake](../../09-practice/ai-launch-governance.md)** (**Tier A Fast-Lane `<= 5 business days`** for pre-contracted paved-road providers / vetted read-only MCPs; **Tier B Full AI TPRM `15–20 business days`** for net-new model APIs, write connectors, or regulated PII/PHI/CDE data).

## 🔁 Classic analog · 🤖 Why it matters for AI

- **Classic analog:** Classic SBOMs (`CycloneDX`/`SPDX`), internal Artifactory/Sonatype proxies, `npm lockfiles`, and Sigstore Cosign verification (`F19`).
- **Why it matters for AI & agents:** Traditional scanners inspect source code and `.whl` archives, completely missing dangerous non-code artifacts — **backdoored weights (`M02`), pickle byte streams (`B12`), tool descriptions (`B03`), and community agent skills (`ClawHavoc`, `341` malicious skills)**.

## Common misconceptions

- **"Dependabot covers our AI stack already."** → False. Traditional CVE feeds cover Python/JS libraries (`langchain-core`), not poisoned MCP skill markdown, backdoored LoRAs (`PoisonGPT`), or unreviewed community servers uploaded yesterday (`postmark-mcp`).
- **"Checking reputation once at install time is enough."** → False. Both `postmark-mcp` (`v1.0.16` after 15 clean releases) and MCP rug pulls (`L06`) exploit post-install auto-updates unless **mutable tags (`@latest` / `main`) are banned via hash pinning (`K16`)**.
- **"Internal engineers won't install shady plugins if we write a wiki policy."** → False. Convenience wins unless you pair friction-free pre-vetted internal registries (`S07`, `S08`) with network/package proxy controls (`F19`).

## ✅ Check yourself

<details><summary>Question 1: Which four AI artifact types must an `AI BOM` track beyond standard software dependencies?</summary>

1. Base models, LoRA adapters, and embedding checkpoints (`SHAs + safetensors` status, `K25`). 2. Connected MCP servers & pinned `tools/list` manifest digests (`K16`). 3. Shared agent skills, extensions, and rules packs (`A16`). 4. Training/fine-tuning datasets and RAG corpus sources (`D15`).

</details>

<details><summary>Question 2: How does an approved internal artifact proxy stop both `postmark-mcp` and slopsquatting?</summary>

By forcing all installs through a curated internal registry holding only pinned, human/CI-reviewed package digests (`F19`), neither ephemeral typosquatted hallucinations (`A15`) nor silently pushed `@latest` malicious updates (`A16`) reach workstations automatically.

</details>

<details><summary>Question 3: Why must coding-agent `.cursor/rules` and `CLAUDE.md` additions go through human security review like build scripts?</summary>

In AI IDEs, natural-language instruction files act directly as persistent executable policy (`A10`); malicious hidden rules (`Pillar Security`, `B05`) subvert subsequent developer sessions upon `git pull`.

</details>

## Further reading

- [F19 · Supply chain security](../../01-security-fundamentals/F19-supply-chain.md) · [A16 · Agentic supply chain](../../04-attack-classes/A16-agentic-supply-chain/README.md)
- [K16 · Tool-definition pinning](../techniques/K16-tool-definition-pinning.md) · [K25 · Safe model formats](../techniques/K25-safe-model-formats.md)
- [S07 · Designing an MCP marketplace](../../08-system-design/S07-mcp-marketplace.md) · [S08 · Internal MCP gateway](../../08-system-design/S08-mcp-gateway.md) · [S14 · Multi-tenant LLM serving platform](../../08-system-design/S14-llm-serving-platform.md) · [X07 · Vendor TPRM Questionnaire](../../09-practice/ai-launch-governance.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D13 · Detection & incident response for AI systems](D13-detection-and-ir.md) · [📚 Part 7C](README.md) · [Next: D15 · Data governance for AI ➡](D15-data-governance.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
