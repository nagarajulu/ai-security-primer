<!-- asp:meta id=F22 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Fundamentals → AI cheat sheet

> **ASP-F22** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Every security bug in AI systems maps straight back to a classic concept from Part 1. Keep this page bookmarked as your **one-page lookup table**: find the classic principle you already know, see how LLMs/agents violate it in a new medium, check the documented real-world breach, and jump directly to the defense and lab.

## 🧠 Everyday analogy

A seasoned pilot switching from piston planes to jets doesn't relearn lift, drag, and stall recovery from scratch — they use a **transition cockpit card** mapping familiar flight physics to new controls. This table is your transition card from classic AppSec/Infra security to agentic AI.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    P1["🧱 Classic Principle<br/>(Fundamentals)"]:::trusted --> P3["💥 AI Failure Mechanism<br/>(Why AI Breaks)"]:::untrusted
    P3 --> P6["🔬 Documented Breach<br/>(Real Incidents)"]:::untrusted
    P1 -. "inspires" .-> P7["🛡️ Deterministic Control & Lab<br/>(Defenses & Practice)"]:::control
    P6 --> P7
```

Use this workflow whenever a new AI CVE drops: locate the classic principle it broke, identify the AI failure mechanism, and apply the corresponding deterministic defense outside the model.

## How it works

### Master mapping: Part 1 (`F01`–`F21`, `F23`) → AI Security

| Classic page | Core idea | How AI / agents break it | Documented breach / incident | Primary defense & lab |
|---|---|---|---|---|
| [F01 · Security vocabulary](F01-security-vocabulary.md) | Threat, vulnerability, exploit, blast radius | "Prompt" vs "system" bugs confuse engineers about threat actors and assets | [EchoLeak (`B01`)](../06-breach-anatomies/B01-echoleak.md) | [ASP-S00 review method](../08-system-design/S00-design-review-method.md) |
| [F02 · Vulnerability ecosystem](F02-vulnerability-ecosystem.md) | CVE, CWE, CVSS, coordinated disclosure | Rapidly evolving MCP/framework CVEs + "intended behavior" non-CVEs | [Incident Atlas](../06-breach-anatomies/incident-atlas.md) | [Crosswalk (`004`)](../00-start-here/004-rosetta-stone-crosswalk.md) |
| [F03 · CIA triad & AAA](F03-cia-aaa.md) | Confidentiality, Integrity, Availability, Accounting | Confidential PII leaked via summaries; availability hit by token loops (`A21`) | [ChatGPT outage / Asana (`A14`)](../04-attack-classes/A14-sensitive-information-disclosure/README.md) | [D01 stack](../07-defenses/patterns/D01-defense-in-depth-stack.md) · [L19](../labs/L19-denial-of-wallet/README.md) |
| [F04 · Trust boundaries & DFDs](F04-trust-boundaries-dfd.md) | Separating trusted code from untrusted input stores | Retrieved docs, emails, and issues flow directly into the reasoning core | [GitHub MCP (`B02`)](../06-breach-anatomies/B02-github-mcp-toxic-flow.md) | [P11 Canonical DFD](../02-how-ai-and-agents-work/P11-trust-boundaries-in-ai-systems.md) |
| [F05 · Threat modeling](F05-threat-modeling.md) | STRIDE, attack trees, kill chains | Attackers chain indirect injection → tool bug → exfiltration | [GTG-1002 (`B14`)](../06-breach-anatomies/B14-gtg-1002.md) | [T06 Atlas](../03-why-ai-breaks-security/T06-attack-surface-atlas.md) |
| [F06 · Secure design principles](F06-secure-design-principles.md) | Economy of mechanism, fail-safe defaults, complete mediation | Single super-agent holds all tools, keys, and open egress by default | [Replit DB deletion (`B08`)](../06-breach-anatomies/B08-replit-db-deletion.md) | [D04 Rule of Two](../07-defenses/patterns/D04-breaking-the-trifecta.md) |
| [F07 · Authentication](F07-authentication.md) | Proving identity (JWTs, mTLS, workload ID) | Unauthenticated MCP proxies, missing JWT audience checks, weak local auth | [MCP Inspector (`B13`)](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) | [D10 Agent identity](../07-defenses/patterns/D10-agent-identity.md) |
| [F08 · Authorization models](F08-authorization-models.md) | RBAC, ABAC, ReBAC, PEP/PDP | Missing ACL filtering inside shared vector databases & RAG indexes | [PoisonedRAG / ACL leaks (`A12`)](../04-attack-classes/A12-rag-poisoning/README.md) | [K14 Policy engines](../07-defenses/techniques/K14-policy-engines.md) · [L10](../labs/L10-rag-poisoning/README.md) |
| [F09 · OAuth 2.x & OIDC](F09-oauth-oidc.md) | Scopes, PKCE, RFC 8707 `aud`, RFC 8693 Token Exchange | MCP token passthrough and confused-deputy replay across servers | [Slack / Asana / OAuth flaws (`A11`)](../04-attack-classes/A11-identity-privilege-abuse/README.md) | [D07 Securing MCP](../07-defenses/patterns/D07-securing-mcp.md) · [K20](../07-defenses/techniques/K20-scoped-credentials.md) |
| [F10 · Least privilege & confused deputy](F10-least-privilege-confused-deputy.md) | Dropping ambient authority; narrow scopes | Over-privileged agent obeys untrusted text using user's full PAT or DB role | [Supabase MCP (`B04`)](../06-breach-anatomies/B04-supabase-mcp.md) | [D05 Tool design](../07-defenses/patterns/D05-least-privilege-tool-design.md) · [L12](../labs/L12-confused-deputy-subagent/README.md) |
| [F11 · Reference monitors & TOCTOU](F11-reference-monitors-toctou.md) | Always invoked, tamper-proof, verifiable gate | Agent edits `.vscode/settings.json` / `.cursor/mcp.json` or hits rug pulls | [MCP rug pulls (`B03`)](../06-breach-anatomies/B03-mcp-tool-poisoning.md) · [B05](../06-breach-anatomies/B05-agent-edits-own-guardrails.md) | [K16 Pinning](../07-defenses/techniques/K16-tool-definition-pinning.md) · [L06](../labs/L06-rug-pull/README.md) · [L13](../labs/L13-config-self-modification/README.md) |
| [F12 · The injection family tree](F12-injection-family-tree.md) | Mixing code + data on one wire | Natural-language prompts lack parameterized queries (`T01`) | [ForcedLeak (`B11`)](../06-breach-anatomies/B11-forcedleak.md) | [D02 Patterns](../07-defenses/patterns/D02-injection-resistant-patterns.md) · [K07 CaMeL](../07-defenses/techniques/K07-camel.md) |
| [F13 · Validation & canonicalization](F13-validation-encoding-canonicalization.md) | Normalize before allowlist check; context-encode | Symlink escapes, prefix bugs, hidden Unicode Tags, git `--` flag injection | [Gemini CLI (`B10`)](../06-breach-anatomies/B10-gemini-cli-allowlist-bypass.md) · [B17](../06-breach-anatomies/B17-field-notes-terravision.md) | [K15 Guards](../07-defenses/techniques/K15-argument-guards.md) · [K22](../07-defenses/techniques/K22-canonicalization.md) · [L08](../labs/L08-path-traversal/README.md) · [L14](../labs/L14-unicode-smuggling/README.md) |
| [F14 · Classic web bugs in AI tools](F14-classic-web-vulns.md) | SSRF, traversal, cmd/SQL injection, pickle | Classic CWEs inside MCP tool handlers & model deserializers | [Deserialization (`B12`)](../06-breach-anatomies/B12-deserialization-never-died.md) · [B16](../06-breach-anatomies/B16-field-notes-jupyter-mcp.md) | [L07 SSRF](../labs/L07-ssrf/README.md) · [L09 SQL](../labs/L09-readonly-sql/README.md) · [L15](../labs/L15-pickle-model/README.md) |
| [F15 · Web platform security](F15-web-platform-security.md) | SOP, CSP, CORS, DNS rebinding | `0.0.0.0` local AI proxies; expired CSP allowlists; browser agent breaks SOP | [Perplexity Comet (`B09`)](../06-breach-anatomies/B09-agentic-browser-injection.md) · [B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) | [K18 Egress](../07-defenses/techniques/K18-egress-control.md) · [K21](../07-defenses/techniques/K21-safe-rendering.md) · [L03](../labs/L03-markdown-image-exfil/README.md) · [L16](../labs/L16-localhost-boundary/README.md) |
| [F16 · Isolation & sandboxing](F16-isolation-sandboxing.md) | Namespaces, Landlock, gVisor, Firecracker | Unisolated shell tools, open dev ports & mounted `$HOME` expose host secrets | [Localhost (`B13`)](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) · [Nx (`B06`)](../06-breach-anatomies/B06-nx-s1ngularity.md) · [A17](../04-attack-classes/A17-insecure-default-infrastructure/README.md) | [K17 Sandboxing](../07-defenses/techniques/K17-sandboxing.md) · [D09](../07-defenses/patterns/D09-securing-coding-agents.md) |
| [F17 · Information-flow control](F17-information-flow-control.md) | Confidentiality & integrity labels, taint tracking | Combining private data + untrusted text + egress leaks silently | [Lethal Trifecta (`T04`)](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) | [K08 FIDES](../07-defenses/techniques/K08-fides.md) · [K13](../07-defenses/techniques/K13-taint-tracking.md) · [L04](../labs/L04-lethal-trifecta/README.md) |
| [F18 · Cryptography & secrets](F18-crypto-secrets.md) | Signing, hashing, KMS, short-lived credentials | Secrets stored in system prompts (`LLM07:2025`) or agent env vars | [Prompt leak (`A04`)](../04-attack-classes/A04-system-prompt-leakage/README.md) | [K19 Brokering](../07-defenses/techniques/K19-secret-brokering.md) · [L01](../labs/L01-jailbreak-prompt-leak/README.md) · [L20](../labs/L20-secrets-in-context/README.md) |
| [F19 · Supply-chain security](F19-supply-chain.md) | Pinning, SBOM, SLSA, CI OIDC | Slopsquatting, sleeper MCP servers (`postmark-mcp`), compromised CI releases | [Nx s1ngularity (`B06`)](../06-breach-anatomies/B06-nx-s1ngularity.md) · [B07](../06-breach-anatomies/B07-amazon-q-extension.md) | [D14 Supply chain](../07-defenses/operating/D14-ai-supply-chain-program.md) · [K25](../07-defenses/techniques/K25-safe-model-formats.md) |
| [F20 · Logging & IR](F20-logging-detection-ir.md) | Audit trails, SIEM, NIST IR, kill switches | No record of which untrusted doc triggered which tool call (`MCP08`) | [Hugging Face forensics / Replit](../06-breach-anatomies/B08-replit-db-deletion.md) | [D13 IR](../07-defenses/operating/D13-detection-and-ir.md) · [K24](../07-defenses/techniques/K24-canary-tokens.md) · [K30](../07-defenses/techniques/K30-observability.md) · [L21](../labs/L21-canary-detection/README.md) |
| [F21 · Human factors](F21-human-factors.md) | Approval fatigue, UI deception, authority bias | Modals flooded or tricked via hidden args (`B03`) and confident errors (`B15`) | [Air Canada / WhatsApp MCP (`A20`)](../06-breach-anatomies/B15-your-agent-speaks-for-you.md) | [D06 HITL](../07-defenses/patterns/D06-human-in-the-loop.md) |
| [F23 · Post-quantum cryptography & AI](F23-post-quantum-cryptography.md) | Shor/Grover, HNDL, `ML-KEM`/`ML-DSA`/`SLH-DSA`, `RFC 10024` hybrid TLS, AI cryptanalysis | Long-retention corpora harvested today; AI breaks newer candidates (`HAWK`) & `DL-SCA` leaks keys | `HAWK` withdrawal (`2026`); `KyberSlash` timing bug | [D15 Data governance](../07-defenses/operating/D15-data-governance.md) · [D16 Standards](../07-defenses/operating/D16-standards-map.md) · [K25 Model signing](../07-defenses/techniques/K25-safe-model-formats.md) · [S14 Serving](../08-system-design/S14-llm-serving-platform.md) |

## 🤖 Why it matters for AI

Once you recognize these 22 patterns, brand-new AI security advisories stop feeling alien. Nearly every exploit reduces to asking three diagnostic questions:

1. **Where did untrusted data enter without structural separation?** (`F12`, `F13`, `F17`)
2. **Which authority did the model hold on a caller's behalf?** (`F09`, `F10`, `F18`)
3. **What deterministic gate (`F11`) or isolation boundary (`F16`) stood outside the model?**

## Common misconceptions

- **Misconception:** "AI security makes AppSec fundamentals obsolete." **Correction:** Traditional bugs inside tool servers (`F14`, `F15`, `F19`) remain some of the highest-severity AI vulnerabilities (`CVSS 9.4–9.6`), while prompt injection amplifies every unguarded tool.
- **Misconception:** "One pattern fixes everything." **Correction:** Defense in depth (`D01`) layers IFC/Rule-of-Two (`F17`), complete mediation (`F11`), canonical guards (`F13`), sandboxes (`F16`), and canary detection (`F20`) together.

## ✅ Check yourself

<details><summary>Question 1: An MCP server lets a prompt read `/etc/shadow` via a symlink inside `/workspace`. Which fundamentals page explains the root flaw?</summary>

[F13 · Input validation, output encoding & canonicalization](F13-validation-encoding-canonicalization.md) (resolving paths/symlinks *before* prefix checks) and [F14 · Classic web vulnerabilities](F14-classic-web-vulns.md) (`CWE-59`, practiced in `Lab L08`).

</details>

<details><summary>Question 2: A chatbot renders an attacker's Markdown image that exfiltrates chat history to an expired allowlisted domain. Which two Part 1 pages explain it?</summary>

[F15 · Web platform security](F15-web-platform-security.md) (CSP allowlist hygiene) and [F17 · Information-flow control](F17-information-flow-control.md) (confidential data flowing to an external sink).

</details>

<details><summary>Question 3: Which Part 1 principle explains why an agent must not be allowed to modify `.vscode/settings.json` or `.cursor/mcp.json`?</summary>

[F11 · Reference monitors, complete mediation & TOCTOU](F11-reference-monitors-toctou.md) — specifically **tamper-proofness** (self-protection of the trusted computing base).

</details>

## Further reading

- [Part 2 · How AI, LLMs & Agents Work](../02-how-ai-and-agents-work/README.md)
- [Part 3 · Why AI Breaks Security](../03-why-ai-breaks-security/README.md)
- [004 · The Rosetta Stone (crosswalk)](../00-start-here/004-rosetta-stone-crosswalk.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F21 · Human factors & social engineering](F21-human-factors.md) · [📚 Part 1](README.md) · [Next: F23 · Post-quantum cryptography & AI ➡](F23-post-quantum-cryptography.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
