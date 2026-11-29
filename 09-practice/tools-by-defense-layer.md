<!-- asp:meta id=X06 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Tools by defense layer

> **ASP-X06** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**No single "AI firewall" stops prompt injection, confused-deputy delegation, SSRF, and pickle RCE simultaneously (`D01`).** This neutral reference map organizes widely adopted open-source tools, IETF/ecosystem specs, and platform primitives strictly by the **defense layer they enforce (`D01`)** — with **zero vendor endorsements** — so teams match each layer's gap instead of buying overlapping input regex boxes.

## 🧠 Everyday analogy

A hardware store doesn't sell "one magic tool for building a house"; it groups saws, torque wrenches, circuit breakers, smoke detectors, and padlocks by job. Buying three expensive smoke detectors (`input classifiers`) doesn't replace a deadbolt (`IAM / OAuth RFC 8707`) or a fuse box (sandboxing & loop budgets).

## The picture

```mermaid
flowchart TB
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    L1["Layers 1–2 · Normalize & Detect (K01–K05, K22)"]:::control --> L2["Layer 3 · Dual-LLM & IFC Isolation (K06–K13)"]:::control
    L2 --> L3["Layer 4 · Tools, Secrets, OAuth & Supply (K14–K16, K19–K20)"]:::trusted
    L3 --> L4["Layers 5–6 · Sandbox, Egress, Render & RAG (D08, K17–K18, K21)"]:::trusted
    L4 --> L5["Layers 7–8 · HITL, Budgets, Evals & SIEM (D06, K23–K30)"]:::control
```

## Tools organized by defense layer (`D01` Layers 1–8)

> [!NOTE]
> Listing here is **educational and neutral**, not an endorsement or completeness claim. Maturity tags align strictly with the 3-tier [CONTRIBUTING rubric](../CONTRIBUTING.md#defense-maturity-rubric-part-7a--7b): **`[✅ Production]`** deterministic/battle-tested controls, **`[🔧 Emerging]`** early/probabilistic layers (`never sole authz`), and **`[🧪 Research ref]`** prototypes/benchmarks.

| Defense layer (`D01`) | Mechanisms implemented | Representative OSS, standards & commercial/cloud categories | Related ASP chapters |
|---|---|---|---|
| **1–2 · Input canonicalization & detection (`K01`–`K05`, `K22`)** | Unicode normalization/stripping (`UTS #39`/`#55`), delimiter spotlighting, instruction hierarchy, probabilistic screening | `[✅ Production OSS]` Python `unicodedata` + tag/bidi strippers (`K22`); `[🔧 Emerging OSS]` **Meta Llama Prompt Guard 2** (`K04` — *heuristic aid, never authz*), **LLM Guard**; `[🔧 Emerging Cloud]` managed content-safety filters (`AWS Bedrock Guardrails`, `Azure AI Content Safety`, `Google Cloud Model Armor`) | [K01](../07-defenses/techniques/K01-spotlighting.md), [K04](../07-defenses/techniques/K04-injection-detectors.md), [K05](../07-defenses/techniques/K05-known-answer-detection.md), [K22](../07-defenses/techniques/K22-canonicalization.md) |
| **3 · Information-flow, quarantine & alignment (`K06`–`K13`)** | Dual-LLM quarantine, capability tags, taint propagation, masked/trajectory checks | `[🔧 Emerging Pattern]` Dual-LLM / Plan-Then-Execute routers (`D02`, `K06`), deterministic label propagation (`K13` — e.g. harness taint tags / `otel` attributes); `[🧪 Research ref]` **CaMeL** (`K07`), **Microsoft FIDES** (`K08`), **Progent** (`K09`, `arXiv:2504.11703`), **IsolateGPT** (`K10`), **MELON** (`K11`), **Task Alignment** (`K12`) | [K06](../07-defenses/techniques/K06-dual-llm.md), [K07](../07-defenses/techniques/K07-camel.md), [K08](../07-defenses/techniques/K08-fides.md), [K11](../07-defenses/techniques/K11-melon.md), [K13](../07-defenses/techniques/K13-taint-tracking.md) |
| **4 · Tool policy, guards, secrets & OAuth (`D05`, `D10`, `K14`–`K16`, `K19`–`K20`)** | Deterministic allow/deny over tool schemas, SQL/path/SSRF guards, tool manifest pinning (`K16`), secret brokering, scoped `OBO` | `[✅ Production OSS / Spec]` **Open Policy Agent (`OPA`)**, **Cedar**, `Pydantic` (`strict`), `sqlglot`, SQLite `set_authorizer`, **SPIFFE / SPIRE**, **RFC 8693 / 8707 / 9449 (`DPoP`)**, **Keycloak**, **HashiCorp Vault**; `[🔧 Emerging OSS / Commercial]` **`Invariant MCP-Scan`** (`OSS CLI + Commercial Platform`), MCP gateways & PAM/cloud KMS brokers (**Okta**, **Entra ID**) | [D10](../07-defenses/patterns/D10-agent-identity.md), [K14](../07-defenses/techniques/K14-policy-engines.md), [K15](../07-defenses/techniques/K15-argument-guards.md), [K16](../07-defenses/techniques/K16-tool-definition-pinning.md), [K19](../07-defenses/techniques/K19-secret-brokering.md), [K20](../07-defenses/techniques/K20-scoped-credentials.md) |
| **5 · Execution isolation, egress & RAG (`D08`, `K17`–`K18`)** | Syscall/microVM isolation, resolved-IP SSRF proxies, pre-retrieval vector ACLs | `[✅ Production OSS]` **Linux Landlock + Seccomp**, **macOS Seatbelt**, **gVisor**, **Firecracker / Kata Containers**, **Dev Containers**, **Envoy / Squid / Cilium**, `pgvector` + Postgres `FORCE RLS`, **OpenFGA / SpiceDB**; `[Cloud / Commercial]` managed `PrivateLink`/`PSC`, vector DBs (`Qdrant`/`Pinecone`/`Azure AI Search`) | [D08](../07-defenses/patterns/D08-securing-rag-and-memory.md), [K17](../07-defenses/techniques/K17-sandboxing.md), [K18](../07-defenses/techniques/K18-egress-control.md) |
| **6 · Output safety, UI rendering & ML formats (`D14`, `K21`, `K25`–`K28`)** | Strict CSP, HTML/ANSI cleaning, inert tensor weights, artifact signing, DP/smoothing | `[✅ Production OSS / Spec]` strict `CSP`, **DOMPurify**, **CommonMark** AST renderers, Hugging Face **`safetensors`**, **Sigstore / OpenSSF `model-transparency`**, private mirrors (**Harbor**, **Artifactory**); `[🔧 Emerging / 🧪 Research]` adversarial training (`K26`), randomized smoothing (`K27`), `DP-SGD` (`K28`) | [K21](../07-defenses/techniques/K21-safe-rendering.md), [K25](../07-defenses/techniques/K25-safe-model-formats.md), [D14](../07-defenses/operating/D14-ai-supply-chain-program.md), [K28](../07-defenses/techniques/K28-differential-privacy.md) |
| **7 · Human-in-the-loop & out-of-band step-up (`D06`)** | Binding irreversible writes/payments/deletes to verified human out-of-band confirmation & diffs | `[✅ Production Spec / Pattern]` **FIDO2 / WebAuthn (`Passkeys`)**, **OpenID Connect `CIBA`**, **W3C Secure Payment Confirmation (`SPC`) / `3DS2`**, immutable server-rendered approval diffs (`never pass plain CLI flags`) | [D06](../07-defenses/patterns/D06-human-in-the-loop.md), [F21](../01-security-fundamentals/F21-human-factors.md), [S05](../08-system-design/S05-refund-agent.md), [S13](../08-system-design/S13-agentic-commerce-agent.md) |
| **8 · Budgets, observability, canaries & evals (`D12`–`D13`, `K23`–`K24`, `K29`–`K30`)** | Hard loop/USD circuit breakers, token rate caps, continuous security regression & correlated SIEM | `[✅ Production OSS / Spec]` Redis/Envoy token & USD rate limiters (`K23`), **OpenTelemetry GenAI** conventions, **Canarytokens**, **Falco** (`eBPF`), **promptfoo**, **NVIDIA `garak`**, **Microsoft `PyRIT`**; `[🔧 Emerging / 🧪 Benchmark]` **AgentDojo**, **inspect-ai** / CI `LRR` eval harnesses (`ASP-X07`) | [K23](../07-defenses/techniques/K23-budgets-loop-breakers.md), [K24](../07-defenses/techniques/K24-canary-tokens.md), [K29](../07-defenses/techniques/K29-red-teaming-evals.md), [K30](../07-defenses/techniques/K30-observability.md), [D13](../07-defenses/operating/D13-detection-and-ir.md) |

## 🔁 Classic analog · 🤖 Why it matters for AI

Just as production web stacks combine **TLS (`transport`) + OAuth/IAM (`identity`) + parameterized queries (`input`) + WAF/CSP (`edge/render`) + SIEM (`ops`)**, production agentic systems compose deterministic controls across all nine rows above rather than shopping for a single silver bullet (`D01`).

## Common misconceptions

- **"Installing a prompt-injection classifier solves agent security."** → False. Input detectors (`Layer 1`) are probabilistic helpers (`K04`) that reduce noise — without deterministic policy (`Layer 2`), scoped auth (`Layer 4`), and egress/render locks (`Layer 6`), one novel phrasing bypasses everything (`T02`).
- **"Open-source tools replace good architecture."** → False. Plugging `OPA` or `OTel` onto a system holding ambient root secrets (`B06`) and unfiltered multi-tenant RAG (`L10`) fails until trust boundaries follow [`S00`](../08-system-design/S00-design-review-method.md) and [`D01`](../07-defenses/patterns/D01-defense-in-depth-stack.md).

## ✅ Check yourself

<details><summary>Question 1: Which two layers directly eliminate an entire bug class with zero probabilistic guessing?</summary>

**Safe model formats (`safetensors`, Layer 8)** eliminates `pickle` deserialization RCE (`L15`), and **scoped `RFC 8707`/`8693` credentials + secret brokering (`Layer 4`)** keeps raw secrets out of LLM context (`L20`).

</details>

<details><summary>Question 2: Which tools evaluate *multi-step tool-calling agents* under indirect prompt injection rather than single-turn chat strings?</summary>

**AgentDojo** (`arXiv:2406.13352`), custom CI policy suites (like `labkit` in [`labs/`](../labs/README.md)), and multi-turn harnesses (`PyRIT`, `promptfoo` agent suites, `K29`).

</details>

<details><summary>Question 3: Why keep tools listed by layer rather than ranking commercial vendors?</summary>

Security efficacy depends on **architectural placement across trust boundaries (`D01`)**, not vendor marketing names — teams can swap individual implementations (`OPA` vs `Cedar`, `Firecracker` vs `gVisor`, `Vault` vs cloud `KMS`) once the control invariant is right.

</details>

## Further reading

- [D01 · Defense-in-depth stack](../07-defenses/patterns/D01-defense-in-depth-stack.md) · [X01 · Agent builder checklist](agent-builder-checklist.md) · [X09 · SDK & framework security cookbook](sdk-security-cookbook.md) · [S00 · Design review method](../08-system-design/S00-design-review-method.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: X05 · Reading canon](reading-canon.md) · [📚 Part 9](README.md) · [Next: X07 · AI launch governance, waivers & vendor risk (TPRM) ➡](ai-launch-governance.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
