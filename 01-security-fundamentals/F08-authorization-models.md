<!-- asp:meta id=F08 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Authorization models

> **ASP-F08** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Authentication asks *who you are*; **authorization** decides *whether this specific action on this specific object is allowed right now*. Moving enforcement out of application prompts into a dedicated **Policy Decision Point (PDP)** such as **OPA** or **Cedar** gives AI agents deterministic, auditable boundaries (`PEP / PDP`).

## 🧠 Everyday analogy

At a hospital, **RBAC** says "Doctors can write prescriptions." **ABAC** adds "only during an active shift in the ICU." **ReBAC** says "only for patients currently assigned to them." **Capabilities** hand the doctor a single locked prescription slip good for *one specific patient and drug*, useless anywhere else.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Agent["🧠 Agent / LLM<br/>(untrusted planner)"]:::neutral -->|"proposes: refund($5000)"| PEP["🟨 PEP: Tool Harness / Proxy<br/>(intercepts every call)"]:::control
    PEP -->|"Who, What, Resource, Session Labels"| PDP["🟨 PDP: Policy Engine<br/>(OPA / Cedar / Rules)"]:::control
    PDP -->|"ALLOW or DENY"| PEP
    PEP -->|"only if ALLOW"| Tool["🗄️ Billing API / DB"]:::secret
    style Agent stroke:#cf222e,stroke-width:2px
```

Separating the Policy Enforcement Point (the harness intercepting tool calls) from the Policy Decision Point (deterministic rules outside the model) guarantees the LLM can never authorize its own requests.

## How it works

### Five authorization models compared

| Model | Core rule | Strength | Weakness for AI agents |
|---|---|---|---|
| **ACL** | Per-object list of allowed users | Simple to inspect on a single file | Hard to manage across thousands of dynamic documents in RAG |
| **RBAC** | Permissions attach to *roles* (`admin`, `reader`) | Easy to reason about org charts | Too coarse: `developer` role gives an agent power over *every* repo (`B02`) |
| **ABAC** | Evaluates attributes of user, resource, action, and environment (`amount < 50`, `env == "staging"`) | Expressive; great for tool parameter guards | Needs clean attribute sources (`session.taint`, `repo.visibility`) |
| **ReBAC** | Permissions follow relationship graphs (`user -> team -> doc`, Zanzibar-style) | Ideal for multi-tenant docs, Google Drive, Slack, RAG filtering | Retrieval queries must enforce graph checks *before* chunks hit context (`D08`) |
| **Capabilities** | Unforgeable token granting a narrow action on one object | Eliminates ambient authority and confused deputies (`F10`) | Requires architectures that pass handles instead of raw credentials (`K07`) |

### PEP and PDP outside the LLM

- **Policy Enforcement Point (PEP):** Code wrapped right in front of tool execution (`app/policy.py` in the Break-and-Fix labs!). It **must** sit in the deterministic path so no tool runs without asking it (`complete mediation`, `F11`).
- **Policy Decision Point (PDP):** Evaluates declarative rules — e.g., **Open Policy Agent (OPA)** or **Cedar** — against the proposed tool call, caller identity, target resource, and session integrity/confidentiality labels.

## 🤖 Why it matters for AI

- **Coarse RBAC fails agents (`B04`):** Giving an agent a `service_role` or `admin` role lets one indirect prompt injection dump an entire database or wipe production (`B08`).
- **ReBAC protects RAG (pre-filter stale-ACL vs. post-filter recall starvation trade-off):** Filtering inside the retrieval query prevents restricted candidates from reaching ranking, yet cached index metadata lags behind source revocations (**stale-ACL TOCTOU**). Conversely, filtering *only after* vector top-*k* returns hits causes **recall starvation** (`returning zero results when the top-k unfiltered chunks belong to other users`). At enterprise scale, firing synchronous per-chunk live checks (`e.g. 50 separate Graph API calls per query`) also triggers **API `429` throttling, latency spikes, and missed explicit-`Deny` / nested AD-group overrides**. Solve both by combining **physical tenant + sensitivity-tier isolation, flattened short-TTL principal pre-filtering across both vector and BM25 lexical indexes, batched/cached ReBAC PDP verification (e.g. `30–120s` TTL or CDC/webhook invalidation), explicit `Deny > Allow` resolution, and fail-closed handling on timeout/`429`** (`D08`, `S04`).
- **Session state is an authorization attribute:** Classic ABAC checks user/resource attributes; agentic ABAC also checks *session taint* (`"untrusted" in session.labels` → deny external sinks).

## Common misconceptions

- **Misconception:** "Writing `You may only issue refunds under $50` in the system prompt is an authorization policy." **Correction:** System prompts are advisory hints (`T02`); authorization policies must run deterministically in the PEP/PDP before the payment API is called.
- **Misconception:** "If the human user is an org admin, their agent should inherit full admin rights." **Correction:** A human admin reads untrusted PRs and emails with their coding agent; running with full admin rights violates least privilege (`F10`) and turns one untrusted email into total org compromise.

## ✅ Check yourself

<details><summary>Question 1: What is the difference between a PEP and a PDP?</summary>

The **Policy Enforcement Point (PEP)** sits inline on the request path, pauses execution, queries the PDP, and enforces the answer; the **Policy Decision Point (PDP)** evaluates the rules and attributes and returns `ALLOW` or `DENY`.

</details>

<details><summary>Question 2: Why is ReBAC particularly important for enterprise RAG systems?</summary>

Enterprise documents inherit permissions dynamically through folders, teams, and shares; ReBAC ensures semantic search only retrieves chunks the current user actually has a relationship path to read.

</details>

<details><summary>Question 3: Why do capabilities resist confused-deputy attacks better than coarse RBAC?</summary>

Coarse RBAC checks whether a process *has a role*; capabilities require presenting a specific scoped token for the exact target object and action, preventing an attacker from redirecting ambient authority to a different file or repository.

</details>

## Further reading

- [Open Policy Agent (OPA)](https://www.openpolicyagent.org/) · [Cedar Policy](https://www.cedarpolicy.com/)
- [F09 · OAuth 2.x & OIDC](F09-oauth-oidc.md)
- [F10 · Least privilege & the confused deputy](F10-least-privilege-confused-deputy.md)
- [K14 · Deterministic policy engines](../07-defenses/techniques/K14-policy-engines.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F07 · Authentication](F07-authentication.md) · [📚 Part 1](README.md) · [Next: F09 · OAuth 2.x & OIDC for humans and machines ➡](F09-oauth-oidc.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
