<!-- asp:meta id=X01 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Agent builder security checklist

> **ASP-X01** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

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

> [!TIP]
> **Priority, ownership & effort key for shipping teams:**
>
> - **Priority tiers:** **`[P0]` Day-1 Must-Ship** (launch blocker) · **`[P1]` Production Hardening** (multi-user / enterprise GA) · **`[P2]` High-Assurance / Regulated** (complex multi-agent / strict regulated workloads).
> - **Owner tags (`D12` RACI):** **`[App]`** Product Engineering · **`[Platform]`** Infra / Gateway Team (consume paved-road `S08`/`K18`/`K19`/`K20` where available) · **`[SecOps]`** AppSec / SOC.
> - **Effort tags:** **`S`** hours · **`M`** days · **`L`** multi-week platform.

### P0 Day-1 Must-Ship

*Block production launch if any item below is missing (`link this section in PR templates & LRR sign-offs`).*

#### 1 · Design & Trifecta

- [ ] `[P0]` `[App · S]` **Draw the agent Data-Flow Diagram** before writing tool bindings ([F04](../01-security-fundamentals/F04-trust-boundaries-dfd.md), [P11](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md)).
- [ ] `[P0]` `[App · S]` **Apply the Rule of Two:** Verify no single session combines *untrusted input* + *private data* + *external communication* without task/session isolation or explicit human confirmation ([T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)).
- [ ] `[P0]` `[App · S]` **Treat the LLM as an untrusted planner:** Place zero hard security boundaries inside system prompts or classifiers alone ([T01](../03-why-ai-breaks-security/T01-code-data-collapse.md), [T02](../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)).

#### 2 · Tools & Validation

- [ ] `[P0]` `[App · S]` **Build narrow, typed tools** instead of generic `bash`, `eval`, or raw SQL tools ([F10](../01-security-fundamentals/F10-least-privilege-confused-deputy.md), [D05](../07-defenses/patterns/D05-least-privilege-tool-design.md), [X09](sdk-security-cookbook.md)).
- [ ] `[P0]` `[App · S]` **Validate every tool argument deterministically** outside the model (`extra="forbid"`): resolve canonical file paths inside workspace roots, block shell metacharacters / argument flags (`--output=`, `--upload-pack`), and validate URLs with IP pinning against private/IMDS ranges (`169.254.169.254`, CGNAT, NAT64, `ipv4_mapped`, loopback) ([F11](../01-security-fundamentals/F11-reference-monitors-toctou.md), [K15](../07-defenses/techniques/K15-argument-guards.md), [B16](../06-breach-anatomies/B16-field-notes-jupyter-mcp.md), [B17](../06-breach-anatomies/B17-field-notes-terravision.md)).
- [ ] `[P0]` `[App/Platform · S]` **Default database tools to read-only transactions** backed by least-privilege DB roles with Row-Level Security enabled — never `service_role` ([B04](../06-breach-anatomies/B04-supabase-mcp.md)).
- [ ] `[P0]` `[App · S]` **Never bind local dev tools or MCP HTTP proxies to `0.0.0.0` or leave localhost unauthenticated:** Require per-session tokens and strict `Origin`/`Host` header validation ([B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md), [L16](../labs/L16-localhost-boundary/README.md)).

#### 3 · Identity & Scope

- [ ] `[P0]` `[Platform/App · S]` **Ban standing broad credentials** (classic all-repo PATs, admin keys, root DB URIs) in agent configs ([B02](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)).
- [ ] `[P0]` `[App/Platform · M]` **Keep raw secrets out of LLM context:** Never store secrets in system prompts ([L01](../labs/L01-jailbreak-prompt-leak/README.md)); broker or redact secrets outside prompts & child `stdio` env ([K19](../07-defenses/techniques/K19-secret-brokering.md)).

#### 4 · Data & Memory

- [ ] `[P0]` `[Platform/App · M]` **Enforce strict tenant isolation** in every connector, DB role, and prefix/response cache (`cache_salt`, `FORCE RLS`, `SET LOCAL`) so User A never sees Tenant B's records ([D15](../07-defenses/operating/D15-data-governance.md), [S04](../08-system-design/S04-enterprise-rag.md), [S08](../08-system-design/S08-mcp-gateway.md)).
- [ ] `[P0]` `[App/Platform · M]` **Enforce document ACLs / ReBAC before chunks enter the prompt**, never after generation ([F08](../01-security-fundamentals/F08-authorization-models.md), [B01](../06-breach-anatomies/B01-echoleak.md)).
- [ ] `[P0]` `[Platform · S]` **Load models with safe data-only formats (`safetensors` + `SandboxedEnvironment`)** and verified signatures — ban untrusted `pickle` (`weights_only=False`) in production ([K25](../07-defenses/techniques/K25-safe-model-formats.md), [B12](../06-breach-anatomies/B12-deserialization-never-died.md)).

#### 5 · Output & Egress

- [ ] `[P0]` `[App · S]` **Disable or strictly proxy automatic Markdown image & external link rendering** (inline, reference-style `[a][r]`, nested parens, unclosed `<img`) paired with strict CSP (`img-src 'none'`) and SSE lookbehind buffering ([K21](../07-defenses/techniques/K21-safe-rendering.md), [B01](../06-breach-anatomies/B01-echoleak.md), [L03](../labs/L03-markdown-image-exfil/README.md)).
- [ ] `[P0]` `[App · S]` **Sanitize or HTML-encode LLM output** before inserting into browser DOMs, SQL, shells, or serialized framework formats ([F12](../01-security-fundamentals/F12-injection-family-tree.md), [A06](../04-attack-classes/A06-improper-output-handling/README.md)).
- [ ] `[P0]` `[Platform · M]` **Egress deny-by-default** inside agent runtime sandboxes and eval containers (block IMDS `169.254.169.254`, enforce `K18` L7 proxy + IP pinning) ([K17](../07-defenses/techniques/K17-sandboxing.md), [K18](../07-defenses/techniques/K18-egress-control.md)).

#### 6 · Coding & CI

- [ ] `[P0]` `[App · S]` **Protect agent configuration files from the agent itself:** Block unapproved creates/writes to `.vscode/`, `.cursor/`, `.claude/` (`agents`/`hooks`), `.agents/`, `.git/hooks/`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, and `.mcp.json` ([D09](../07-defenses/patterns/D09-securing-coding-agents.md), [B05](../06-breach-anatomies/B05-agent-edits-own-guardrails.md), [L13](../labs/L13-config-self-modification/README.md)).
- [ ] `[P0]` `[App/Platform · S]` **Require explicit Workspace Trust confirmation *before* running hooks, reading workspace env vars (`ANTHROPIC_BASE_URL`), or spawning MCP servers** ([F11](../01-security-fundamentals/F11-reference-monitors-toctou.md), [D09](../07-defenses/patterns/D09-securing-coding-agents.md)).
- [ ] `[P0]` `[Platform · S]` **Enforce hard environment separation:** Never give autonomous coding or eval agents live credentials to production DBs or shared Artifactory build caches ([B08](../06-breach-anatomies/B08-replit-db-deletion.md), [A22](../04-attack-classes/A22-rogue-agents/README.md)).

#### 7 · Ops & Kill Switch

- [ ] `[P0]` `[Platform/App · S]` **Set hard session step caps, token/USD budgets, duplicate-call loop breakers, & thinking/grammar limits** to stop denial-of-wallet loops ([K23](../07-defenses/techniques/K23-budgets-loop-breakers.md), [A21](../04-attack-classes/A21-unbounded-consumption/README.md), [L19](../labs/L19-denial-of-wallet/README.md)).
- [ ] `[P0]` `[App/SecOps · S]` **Maintain an emergency feature-flag kill switch + essential tool-call audit log** so SRE/SecOps can disable mutating connectors or fallback to static UX in minutes ([D13](../07-defenses/operating/D13-detection-and-ir.md)).

### P1 Production Hardening

*Required before multi-user pilot / broad enterprise rollout (`or documented with a time-bounded ASP-X07 waiver`).*

#### P1 · MCP Protocol & Identity

- [ ] `[P1]` `[App/Platform · S]` **Pin MCP tool manifests (`tools/list`) by RFC 8785 cryptographic hash** with anti-rollback version floors and human diff review on any change ([K16](../07-defenses/techniques/K16-tool-definition-pinning.md), [B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md)).
- [ ] `[P1]` `[App/Platform · M]` **Inspect all six MCP primitives**, not just `tools/call`: gate `resources/read`, `prompts/get`, `sampling/createMessage` (HITL + budget), `elicitation` URI schemes, and minimal `roots` ([P07](../02-how-ai-and-agents-work/P07-model-context-protocol.md), [D07](../07-defenses/patterns/D07-securing-mcp.md)).
- [ ] `[P1]` `[Platform · L]` **Bind OAuth tokens to specific target resources (`RFC 8707 aud`)**, bind `Mcp-Session-Id` to `(sub, tenant_id)`, forbid token passthrough, and harden `DCR`/`CIMD` AS endpoints ([F09](../01-security-fundamentals/F09-oauth-oidc.md), [D07](../07-defenses/patterns/D07-securing-mcp.md)).

#### P1 · Provenance, Memory & Legal Grounding

- [ ] `[P1]` `[App · S]` **Do not trust disclaimers as security or legal protection:** Ground claims in live policy docs and enforce pricing/refund/contract rules in deterministic backend code ([B15](../06-breach-anatomies/B15-your-agent-speaks-for-you.md), [S05](../08-system-design/S05-refund-agent.md)).
- [ ] `[P1]` `[App/Platform · M]` **Track content provenance (`trusted` vs `untrusted`)** across RAG sources, tickets, emails, `isError` strings, and parallel tool batches (`pre-taint first`, `P05`) ([P11](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md), [D08](../07-defenses/patterns/D08-securing-rag-and-memory.md)).
- [ ] `[P1]` `[App · M]` **Write-gate persistent memory:** Quarantine `save_memory` writes during untrusted turns and inside async consolidation pipelines (`Mem0`/`Zep`) ([A13](../04-attack-classes/A13-memory-context-poisoning/README.md), [S10](../08-system-design/S10-long-term-memory-agent.md)).

#### P1 · Browser, Content & Coding CI

- [ ] `[P1]` `[SecOps/Platform · S]` **Audit CSP allowlists continuously:** Prune expired domains and disallow wildcard hosts serving user uploads ([B01](../06-breach-anatomies/B01-echoleak.md), [B11](../06-breach-anatomies/B11-forcedleak.md)).
- [ ] `[P1]` `[App · S]` **Strip invisible Unicode (`Cf`, Tag blocks `U+E0000–U+E007F`, bidi) and terminal ANSI/OSC escapes** (`plus canonicalize images/PDFs`, [K22](../07-defenses/techniques/K22-canonicalization.md), [A03](../04-attack-classes/A03-hidden-channel-injection/README.md)).
- [ ] `[P1]` `[App · M]` **Parse full shell ASTs (never raw prefixes or `shlex` alone)** when inspecting CLI allowlists (`grep ; curl ...`) ([B10](../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md)).
- [ ] `[P1]` `[App · S]` **Review `.cursorrules`, `CLAUDE.md`, `AGENTS.md`, & repo skills like executable code** via PR `CODEOWNERS` ([D12](../07-defenses/operating/D12-secure-ai-sdlc.md), [P10](../02-how-ai-and-agents-work/P10-coding-agents-and-sdlc.md)).
- [ ] `[P1]` `[Platform · M]` **Pin package versions & lockfiles** (`ban @latest`), isolate self-hosted fork CI in ephemeral microVMs, and keep secrets out of `pull_request_target` ([D14](../07-defenses/operating/D14-ai-supply-chain-program.md), [S03](../08-system-design/S03-ci-coding-agent.md)).
- [ ] `[P1]` `[App · M]` **Design approvals humans actually read:** Reserve HITL for irreversible/tainted actions with exact canonical diff targets (`and etag state preconditions for async approvals`) ([D06](../07-defenses/patterns/D06-human-in-the-loop.md), [F21](../01-security-fundamentals/F21-human-factors.md)).

### P2 High-Assurance / Regulated

*Required for complex multi-agent topologies, strict enterprise/regulated verticals, or when Day-1 `[D04]` isolation cannot decouple untrusted workflows cleanly.*

- [ ] `[P2]` `[App · M–L]` **Separate untrusted extraction via Quarantined / Dual LLM or IFC** where workflows require mixed untrusted reads + sensitive capabilities without global session lockouts ([D02](../07-defenses/patterns/D02-injection-resistant-patterns.md), [K06](../07-defenses/techniques/K06-dual-llm.md), [K07](../07-defenses/techniques/K07-camel.md)).
- [ ] `[P2]` `[Platform · L]` **Use short-lived, task-attenuated delegation tokens (`RFC 8693` + `DPoP`)** & monotonic taint inheritance across multi-agent swarms ([D10](../07-defenses/patterns/D10-agent-identity.md), [D11](../07-defenses/patterns/D11-multi-agent-security.md), [K20](../07-defenses/techniques/K20-scoped-credentials.md)).
- [ ] `[P2]` `[Platform/SecOps · M–L]` **Stream full correlated Tier 1 `OTel` (`gen_ai.*` + `asp.*`) provenance spans, `K24` realistic canaries, & Tier 2 encrypted forensic vaults**, rehearsed via quarterly `D13` drills ([K30](../07-defenses/techniques/K30-observability.md), [K24](../07-defenses/techniques/K24-canary-tokens.md), [ASP-X08](team-enablement-guide.md)).

### Automate `[P0]` checks in CI

Wire these fast deterministic lint/AST assertions alongside [`K29` `<90s` PR tests](../07-defenses/techniques/K29-red-teaming-evals.md) so teams never verify them only by hand:

| `[P0]` Risk | Automated CI / SAST rule (`Semgrep` / `Ruff` / AST / test) | Target failure |
|---|---|---|
| **Shell / CLI injection** | Ban `subprocess.*(..., shell=True)`, `os.system`, unescaped `PreToolUse` hook shells (`S03`, `D09`) | Blocks arbitrary shell chains (`B10`, `CWE-78`) |
| **Unsafe model load** | Ban `pickle.load`, `torch.load(..., weights_only=False)`, `trust_remote_code=True` (`K25`, `L15`) | Stops arbitrary deserialization RCE (`B12`) |
| **Localhost / SSRF footgun** | Flag `"0.0.0.0"` binds, bare `ip.is_global` without `ipv4_mapped`/NAT64/CGNAT denies (`L07`, `L16`) | Stops 1-click drive-by RCE & cloud IMDS theft (`B13`) |
| **Raw SQL / schema bypass** | Ban `executescript`, `startswith("SELECT")`, SQL f-strings, and Pydantic models missing `extra="forbid"` (`L09`, `X09`) | Stops stacked SQLi & schema arg confusion (`B16`, `B17`) |
| **CI secret exposure & drift** | Flag `pull_request_target` with PR checkout (`S03`) and require `CODEOWNERS` on `.cursor/`, `.claude/`, `AGENTS.md`, `mcp*.json` (`D12`) | Prevents CI secret theft (`B06`) & silent config drift (`B05`) |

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
<!-- BEGIN:NAV -->
[⬅ Prev: S13 · Design an agentic commerce & checkout agent](../08-system-design/S13-agentic-commerce-agent.md) · [📚 Part 9](README.md) · [Next: X02 · External lab map ➡](external-lab-map.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
