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

    L1["Row 1 · Input & Prompt Normalization (K01–K04, K22)"]:::control --> L2["Rows 2–3 · Policy, Arg & IFC Gates (K06–K15)"]:::control
    L2 --> L3["Row 4 · Identity, Secrets & OAuth (D10, K19–K20)"]:::trusted
    L3 --> L4["Rows 5–6 · Sandbox, Egress & Render (K17–K18, K21)"]:::trusted
    L4 --> L5["Rows 7–9 · RAG, Supply Chain & Evals (D08, D14, K24–K30)"]:::control
```

## Tools organized by defense layer

> [!NOTE]
> Listing here is **educational and neutral**, not an endorsement or completeness claim. Maturity tags distinguish **`[Production]`** battle-tested tooling from **`[Research ref]`** prototypes/papers. Verify license terms, active maintenance, and fit for your threat model before production use.

| Defense layer (`D01`) | Mechanisms implemented | Representative OSS, standards & commercial/cloud categories | Related ASP chapters |
|---|---|---|---|
| **1 · Prompt & input normalization (`K01`–`K04`, `K22`)** | Unicode normalization/stripping (`UTS #39`/`#55`), delimiter spotlighting, classifier screening | `[Production OSS]` Python `unicodedata` + tag/bidi strippers, **Meta Llama Prompt Guard 2**, **LLM Guard**; `[Commercial / Managed Cloud]` cloud content-safety filters (`AWS Bedrock Guardrails`, `Azure AI Content Safety`, `Google Cloud Model Armor`, specialized AI gateway filters) | [K01](../07-defenses/techniques/K01-spotlighting.md), [K04](../07-defenses/techniques/K04-injection-detectors.md), [K22](../07-defenses/techniques/K22-canonicalization.md) |
| **2 · Policy engines & argument guards (`K09`, `K14`, `K15`)** | Deterministic allow/deny over tool names, arguments, paths, URLs, & SQL ASTs | `[Production OSS]` **Open Policy Agent (`OPA`)**, **Cedar**, `Pydantic` (`strict`), `sqlglot`, SQLite `set_authorizer`; `[Cloud / Commercial]` managed API/MCP policy gateways & schema firewalls; `[Research ref]` **Progent** (`arXiv:2504.11703`) | [K09](../07-defenses/techniques/K09-progent.md), [K14](../07-defenses/techniques/K14-policy-engines.md), [K15](../07-defenses/techniques/K15-argument-guards.md) |
| **3 · Information-flow & architectural patterns (`K06`–`K08`, `K10`)** | Dual-LLM quarantine, capability tags, taint propagation | `[Production Pattern]` custom harness Dual-LLM / Plan-Then-Execute routers (`D02`, `K06`); `[Research ref]` **CaMeL** architecture, **Microsoft FIDES (`github.com/microsoft/fides`)**, **IsolateGPT** hub isolation | [K06](../07-defenses/techniques/K06-dual-llm.md), [K07](../07-defenses/techniques/K07-camel.md), [K08](../07-defenses/techniques/K08-fides.md) |
| **4 · Identity, secrets & OAuth scoping (`D10`, `K19`, `K20`)** | Workload identity, token exchange, audience pinning, out-of-context secret brokering | `[Production OSS / Spec]` **SPIFFE / SPIRE**, **RFC 8693 / 8707 / 9449 (`DPoP`)**, **Keycloak**, **HashiCorp Vault**; `[Cloud / Commercial]` enterprise IdPs (**Okta**, **Microsoft Entra ID** `OBO`), cloud KMS/Secrets Manager (`AWS/GCP/Azure`) & managed PAM brokers | [D10](../07-defenses/patterns/D10-agent-identity.md), [K19](../07-defenses/techniques/K19-secret-brokering.md), [K20](../07-defenses/techniques/K20-scoped-credentials.md) |
| **5 · Sandboxing & browser isolation (`K17`)** | Syscall filtering, ephemeral rootless workspaces, microVM multi-tenancy | `[Production OSS]` **Linux Landlock + Seccomp**, **macOS Seatbelt (`sandbox-exec`)**, **gVisor (`runsc`)**, **Firecracker / Kata Containers**, **Dev Containers**; `[Cloud / Commercial]` managed serverless sandbox runners & remote browser isolation (`RBI`) | [K17](../07-defenses/techniques/K17-sandboxing.md), [F16](../01-security-fundamentals/F16-isolation-sandboxing.md) |
| **6 · Network egress & safe UI rendering (`K18`, `K21`)** | Allowlisted outbound proxy, resolved-IP SSRF guards, strict CSP, HTML/ANSI cleaning | `[Production OSS]` **Envoy / Squid / Cilium**, strict `CSP`, **DOMPurify**, **CommonMark** AST renderers; `[Cloud / Commercial]` cloud SWG/CASB egress proxies (`Zscaler`/`Netskope` categories), cloud private links (`AWS PrivateLink`, `GCP PSC`, `Azure Private Link`) | [K18](../07-defenses/techniques/K18-egress-control.md), [K21](../07-defenses/techniques/K21-safe-rendering.md) |
| **7 · RAG ACLs & memory protection (`D08`)** | Metadata ACL filtering inside vector stores, provenance tagging | `[Production OSS]` `pgvector` + Postgres `FORCE RLS`, **Qdrant**, **OpenFGA / SpiceDB** ReBAC PDPs; `[Cloud / Commercial]` managed vector databases (`Pinecone`, `Weaviate`, `Azure AI Search`) & enterprise DLP (`Microsoft Purview` / cloud DLP categories) | [D08](../07-defenses/patterns/D08-securing-rag-and-memory.md), [S04](../08-system-design/S04-enterprise-rag.md) |
| **8 · AI supply chain & model formats (`D14`, `K16`, `K25`)** | Inert tensor formats, artifact signing, MCP manifest scanning/pinning | `[Production OSS / Spec]` Hugging Face **`safetensors`**, **Sigstore / OpenSSF `model-transparency`**, `SLSA` / lockfile digests; `[Commercial / Registry]` enterprise private registries (**JFrog Artifactory**, **Harbor**, **Chainguard**-style verified images) & commercial MCP security scanners (`Invariant MCP-Scan` etc.) | [K16](../07-defenses/techniques/K16-tool-definition-pinning.md), [K25](../07-defenses/techniques/K25-safe-model-formats.md), [D14](../07-defenses/operating/D14-ai-supply-chain-program.md) |
| **9 · Evaluation, red-teaming & observability (`K24`, `K29`, `K30`)** | Automated security evals, canary traps, correlated provenance telemetry | `[Production OSS / Spec]` **promptfoo**, **NVIDIA `garak`**, **Microsoft `PyRIT`**, **OpenTelemetry GenAI** conventions, **Canarytokens**, **Falco** (`eBPF`); `[Cloud / Commercial]` enterprise SIEM/SOAR platforms, managed AI red-teaming & telemetry suites; `[Benchmark]` **AgentDojo** | [K24](../07-defenses/techniques/K24-canary-tokens.md), [K29](../07-defenses/techniques/K29-red-teaming-evals.md), [K30](../07-defenses/techniques/K30-observability.md) |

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
