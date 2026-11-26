<!-- asp:meta id=X01 level=201 status=draft last_reviewed=2026-11 template=concept -->
# Agent builder security checklist

> **ASP-X01** · 🟡 201 · Status: ✍️ Draft · Last reviewed: 2026-11

## TL;DR

A compact, copy-pasteable engineering checklist for shipping tool-using LLMs, RAG pipelines, MCP integrations, and coding agents. Every checkbox links back to the primer chapter explaining **why** the control works.

## 🧠 Everyday analogy

Pilots never rely on memory before takeoff even with 10,000 flight hours — they run a crisp pre-flight checklist so no fuel valve, flap, or switch gets skipped under deadline pressure.

## The picture

```mermaid
flowchart LR
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    A["1 · Design & Trifecta"]:::control --> B["2 · Tools & MCP"]:::control
    B --> C["3 · Identity & Scope"]:::control
    C --> D["4 · Data & Memory"]:::control
    D --> E["5 · Output & Egress"]:::control
    E --> F["6 · Coding & CI"]:::control
    F --> G["7 · Ops & Kill Switch"]:::control
    G --> Ship["🟩 Ready to ship"]:::trusted
```

Run through these seven gates before deploying any tool-using AI system or adding a new connector.

## How it works: pre-ship checklist

### 1 · Architecture & threat model

- [ ] **Draw the agent Data-Flow Diagram** before writing tool bindings ([F04](../01-security-fundamentals/F04-trust-boundaries-dfd.md), [P11](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)).
- [ ] **Apply the Rule of Two:** Verify no single session combines *untrusted input* + *private data* + *external communication* without architectural isolation or explicit human confirmation ([T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)).
- [ ] **Treat the LLM as an untrusted planner:** Place zero hard security boundaries inside system prompts or classifiers alone ([T01](../03-why-ai-breaks-security/T01-code-data-collapse.md), [T02](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)).
- [ ] **Separate reading untrusted content from acting:** Use Dual LLM / quarantined extraction where workflows must touch hostile inputs ([D02](../07-defenses/patterns/D02-injection-resistant-patterns.md)).
- [ ] **Do not trust disclaimers as security or legal protection:** Validate claims against policy docs and bind outputs to deterministic business rules ([B15](../06-breach-anatomies/B15-your-agent-speaks-for-you.md)).

### 2 · Tools & MCP

- [ ] **Build narrow, typed tools** instead of generic `bash`, `eval`, or raw SQL tools ([F10](../01-security-fundamentals/F10-least-privilege-confused-deputy.md), [D05](../07-defenses/patterns/D05-least-privilege-tool-design.md)).
- [ ] **Validate every tool argument deterministically** outside the model: resolve canonical file paths inside workspace roots, block shell metacharacters / argument flags (`--output=`, `--upload-pack`), and validate URLs against private/IMDS IPs (`169.254.169.254`, RFC 1918, loopback) ([F11](../01-security-fundamentals/F11-reference-monitors-toctou.md), [B16](../06-breach-anatomies/B16-field-notes-jupyter-mcp.md), [B17](../06-breach-anatomies/B17-field-notes-terravision.md)).
- [ ] **Default database tools to read-only transactions** backed by least-privilege DB roles with Row-Level Security enabled — never `service_role` ([B04](../06-breach-anatomies/B04-supabase-mcp.md)).
- [ ] **Pin MCP tool manifests (`tools/list`) by cryptographic hash** and re-prompt if any character of a tool name, description, or schema changes ([B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md)).
- [ ] **Inspect all MCP primitives**, not just `tools/call`: gate `resources/read`, `prompts/get`, `sampling/createMessage`, and `elicitation` UI links ([P07](../02-how-ai-and-agents-work/P07-model-context-protocol.md)).
- [ ] **Never bind local dev tools or MCP HTTP proxies to `0.0.0.0` or leave localhost unauthenticated:** Require per-session tokens and strict `Origin` header validation ([B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md)).

### 3 · Identity & least privilege

- [ ] **Ban standing broad credentials** (classic all-repo PATs, admin keys, root DB URIs) in agent configs ([B02](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)).
- [ ] **Bind OAuth tokens to specific target resources (`RFC 8707` `aud`)** and forbid token passthrough between MCP servers and downstream APIs ([F09](../01-security-fundamentals/F09-oauth-oidc.md), [P07](../02-how-ai-and-agents-work/P07-model-context-protocol.md)).
- [ ] **Use short-lived, task-scoped delegation tokens (`RFC 8693`)** across multi-agent calls so sub-agents cannot escalate above the initiating user ([F09](../01-security-fundamentals/F09-oauth-oidc.md)).
- [ ] **Keep raw secrets out of LLM context:** Never store secrets in system prompts ([L01](../labs/L01-jailbreak-prompt-leak/README.md)); broker or redact secrets outside the prompt.
- [ ] **Enforce strict tenant isolation** in every connector and cache pool so User A never sees Tenant B's records ([B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md), [incident-atlas](../06-breach-anatomies/incident-atlas.md)).

### 4 · Data, RAG & memory

- [ ] **Enforce document ACLs / ReBAC before chunks enter the prompt**, not after generation ([F08](../01-security-fundamentals/F08-authorization-models.md), [B01](../06-breach-anatomies/B01-echoleak.md)).
- [ ] **Track content provenance (trusted vs. untrusted)** across RAG sources, tickets, emails, and logs; never treat shared/public corpora as high-integrity instructions ([P11](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)).
- [ ] **Write-gate persistent memory:** Disallow silent memory writes during sessions exposed to untrusted external content ([A13](../04-attack-classes/A13-memory-context-poisoning/README.md)).
- [ ] **Load models with safe data-only formats (`safetensors`)** and verified signatures — ban untrusted Python `pickle` deserialization ([F12](../01-security-fundamentals/F12-injection-family-tree.md), [B12](../06-breach-anatomies/B12-deserialization-never-died.md)).

### 5 · Output & egress

- [ ] **Disable or strictly proxy automatic Markdown image and external link rendering** (inline, reference-style, and HTML `<img>`) in chat/IDE UIs ([B01](../06-breach-anatomies/B01-echoleak.md), [L03](../labs/L03-markdown-image-exfil/README.md)).
- [ ] **Audit CSP allowlists continuously:** Ensure no allow-listed wildcard domain hosts user-controlled proxies or expired domains ([B01](../06-breach-anatomies/B01-echoleak.md), [B11](../06-breach-anatomies/B11-forcedleak.md)).
- [ ] **Sanitize or HTML-encode LLM output** before inserting into browser DOMs, SQL, shells, or serialized framework formats ([F12](../01-security-fundamentals/F12-injection-family-tree.md), [incident-atlas](../06-breach-anatomies/incident-atlas.md)).
- [ ] **Egress deny-by-default** inside agent runtime sandboxes and evaluation containers ([incident-atlas](../06-breach-anatomies/incident-atlas.md)).
- [ ] **Strip invisible Unicode tag characters (`U+E0000–U+E007F`), bidi overrides, and terminal ANSI escapes** before display or tool routing ([A03](../04-attack-classes/A03-hidden-channel-injection/README.md)).

### 6 · Coding agents, rules files & CI

- [ ] **Protect agent configuration files from the agent itself:** Block unapproved creates/writes to `.vscode/settings.json`, `.cursor/mcp.json`, `.claude/settings.json`, `.git/hooks/`, and rules files ([B05](../06-breach-anatomies/B05-agent-edits-own-guardrails.md)).
- [ ] **Require explicit trust confirmation *before* running hooks, reading workspace config env vars (`ANTHROPIC_BASE_URL`), or spawning MCP servers** ([F11](../01-security-fundamentals/F11-reference-monitors-toctou.md), [incident-atlas](../06-breach-anatomies/incident-atlas.md)).
- [ ] **Parse full shell ASTs, never command prefixes**, when checking CLI allowlists (`grep ; curl ...`) ([B10](../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md)).
- [ ] **Review `.cursorrules`, `CLAUDE.md`, and `AGENTS.md` like executable code** during pull-request review, checking for hidden Unicode ([P10](../02-how-ai-and-agents-work/P10-coding-agents-and-sdlc.md)).
- [ ] **Pin package versions and lockfiles** for MCP servers (`npx`/`uvx` tools) and CI workflows; restrict `pull_request_target` tokens ([incident-atlas](../06-breach-anatomies/incident-atlas.md)).

### 7 · Operations, HITL & kill switches

- [ ] **Design approvals humans actually read:** Avoid noisy approval popups on safe local reads; reserve step-up prompts for irreversible actions and display full un-truncated targets ([F06](../01-security-fundamentals/F06-secure-design-principles.md), [B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md)).
- [ ] **Enforce hard environment separation:** Never give autonomous coding agents live credentials to production databases or irreversible destroy actions ([B08](../06-breach-anatomies/B08-replit-db-deletion.md)).
- [ ] **Set hard budgets, step caps, and loop circuit breakers** per session to stop denial-of-wallet loops ([A21](../04-attack-classes/A21-unbounded-consumption/README.md)).
- [ ] **Log full provenance traces** (prompt source, retrieved doc IDs, tool arguments, policy decisions) and maintain a fast kill switch to disable connectors or revoke keys ([F03](../01-security-fundamentals/F03-cia-aaa.md), [incident-atlas](../06-breach-anatomies/incident-atlas.md)).

## 🔁 Classic analog · Why checklists prevent production breaches

Surgical teams and aviation crews didn't eliminate human error with longer training manuals — they condensed non-negotiable checks into short pre-flight lists checked every time before takeoff. Treat this checklist the same way on every PR that adds a tool, RAG source, or agent permission.

## Common misconceptions

- **Misconception:** "Checking half the boxes is fine because our system is internal." **Correction:** Internal agents routinely ingest external emails, support tickets, GitHub issues, and dependencies (`B01`, `B04`, `B06`).
- **Misconception:** "Once we pass this checklist, we don't need to re-check until next year." **Correction:** Re-run Section 1 and Section 2 every time a new MCP server, connector, or memory store is added.

## ✅ Check yourself

<details><summary>Question 1: Which two checklist controls would have stopped EchoLeak (B01) and Markdown image exfiltration (L03)?</summary>

Disabling/proxying dynamic Markdown image rendering whenever untrusted content mixes with private context, and enforcing strict CSP/egress controls without user-controllable proxy relays.

</details>

<details><summary>Question 2: Why is checking `git status` by command prefix unsafe for CLI agent allowlists?</summary>

Without full shell AST parsing, an attacker can append `; curl ...` or `&& rm ...` after an allowed command prefix and execute arbitrary shell actions (`B10`).

</details>

<details><summary>Question 3: Which checklist item stops CurXecute (CVE-2025-54135) and Copilot YOLO-mode RCE (CVE-2025-53773)?</summary>

Hard-blocking agent edits and file creation on sensitive IDE/agent configuration paths (`.vscode/settings.json`, `.cursor/mcp.json`, hooks) at the harness boundary (`B05`).

</details>

## Further reading

- [S00 · How to approach an AI security design review](../08-system-design/S00-design-review-method.md)
- [Break-and-Fix Labs](../labs/README.md)
- [Incident Atlas](../06-breach-anatomies/incident-atlas.md)

---
[⬅ Back to Part 9](README.md) · [🏠 Home](../README.md)
