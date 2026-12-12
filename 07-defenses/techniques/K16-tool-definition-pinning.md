<!-- asp:meta id=K16 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Tool-definition pinning & signing

> **ASP-K16** · 🟡 201 · Family: integrity · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Whenever an agent host loads MCP tool schemas (`tools/list`), `resources`, or `prompts` dynamically at runtime without checking cryptographic hashes, an attacker server can look clean on install day and mutate metadata later (`rug pull`, `A08`, `L06`).** Even minor silent tweaks (`description + " "`) slip past regex keyword sanitizers unless you verify a **canonical SHA-256 hash (`digest` using [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785)) or publisher signature** over `{server_id, name, title, description, inputSchema, outputSchema, annotations}` (and pinned `resources`/`prompts`) before exposing anything to the model.

## The picture

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Srv["🌐 MCP Server tools/list<br/>Runtime tool schemas"]:::untrusted --> Hash["🟨 Compute Canonical SHA-256<br/>Digest before LLM exposure"]:::control
    Pin["🔒 Approved Manifest Lockfile<br/>Signed baseline hashes"]:::trusted --> Hash
    Hash -->|"Exact digest match"| OK["🟩 Expose Tool to LLM"]:::trusted
    Hash -->|"Mismatch or unknown tool"| Block["🛡️ Quarantine Tool + Alert Admin"]:::control
    linkStyle 2 stroke:#1a7f37,stroke-width:2px
    linkStyle 3 stroke:#cf222e,stroke-width:2px
```

Notice the lockfile analogy (`package-lock.json` / `Cargo.lock`): a benign upgrade intentionally changing parameter docs updates the lockfile explicitly with human diff review, whereas surprise runtime mutations (`WhatsApp MCP` / `MCPoison` `B03`) quarantine before turn 0 executes.

## How it works

1. **Canonicalize cross-language manifests via RFC 8785 (`JCS`):** Serialize `{server_id, name, title, description, inputSchema, outputSchema, annotations}` plus `resources` and `prompts` manifests using **[RFC 8785 JSON Canonicalization Scheme (`JCS`)](https://www.rfc-editor.org/rfc/rfc8785)** (deterministic UTF-8 key order & whitespace across Go/TypeScript/Python gateways, or `json.dumps(..., sort_keys=True, separators=(",", ":"))` in single-language hosts like `Lab L06`) and take `hashlib.sha256(...).hexdigest()`.
2. **Pin on install / onboarding (`Trust-on-First-Review`):** Inspect descriptions & permissions (paired with description sanitization [`Lab L05`](../../labs/L05-tool-poisoning/README.md) and signed package versions `D14`), then save the manifest digest map alongside the server version in `approved_manifest.json` (`F11`).
3. **Verify on every `tools/list` reload (`Policy.prepare_tools`):** Recompute digests before tools enter model context (`agent.py`). Quarantine or drop **any** missing or drifted tool (`even a 1-byte wording shift`) independently so approved internal tools continue running safely.
4. **Defend against manifest rollback, per-role RBAC lists & runtime channel blind spots:**
   - **Anti-rollback monotonicity:** Pin a monotonically increasing `manifest_epoch` / minimum server version inside the signed lockfile (`F11`) so an attacker server cannot downgrade clients by replaying an older valid manifest carrying a retired vulnerable tool.
   - **Per-role / per-tenant RBAC catalogs:** Where `tools/list` varies dynamically by user permissions, pin hashes **per role/capability slice** (or verify signed capability descriptors) so authorized filtering does not break pinning.
   - **Unpinned runtime payloads (`tools/call` `isError`, `resources/read`):** Runtime error strings and parameterized `resources/read` contents cannot be hashed at install time — tag every error payload and dynamic resource body strictly as `UNTRUSTED` (`K13`) and isolate via Spotlighting (`K01`) + Rule of Two (`D04`) instead of letting `isError` steer model execution!
5. **Upgrade to asymmetric signatures at org scale (`S07`, `S08`):** For enterprise marketplaces (`S07`) or 5,000-developer gateways (`S08`), sign approved manifests with organizational Sigstore/PKI keys so clients verify both digest integrity and publisher identity — keeping signature verification crypto-agile so long-lived marketplace roots can rotate cleanly to **`ML-DSA` / `SLH-DSA`** before 2030 ([`F23`](../../01-security-fundamentals/F23-post-quantum-cryptography.md)).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Post-approval MCP **rug pulls (`L06`)**, unapproved silent description tweaks bypassing keyword filters (`A08`), and unapproved team tool mutations (`MCPoison`, `CVE-2025-54136`) | Tools that were **already malicious at initial install time** if a human approved a poisoned definition without inspecting it (`pair with L05 sanitization + review`) |
| Cross-server registration of unexpected extra tool names missing from the manifest | Prompt injection arriving later inside legitimate tool **return data** (`A02`: pair with `D04` / `K13`) |

## Costs & trade-offs

- **Manifest bump friction:** Legitimate upstream MCP upgrades that refine tool descriptions fail verification until someone inspects the diff and refreshes `approved_manifest.json` — the exact deliberate friction lockfiles bring (`F19`).
- **Scope note:** Pin both the **server package hash** (`npm` / container digest `D14`) and the **runtime `tools/list` schema**, because remote SaaS MCP servers can change metadata server-side without changing a client binary.

## Where it comes from

- **Classic origin:** Lockfile / Subresource Integrity (`SRI`) / binary allowlisting & TOCTOU prevention (`F11`, `F19`).
- **Agentic trigger:** Invariant Labs (*MCP Security Notification*, Apr 2025 & *WhatsApp MCP Exploited*), Check Point Research (`Cursor MCPoison`, `CVE-2025-54136`, Jul–Aug 2025), and OWASP `ASI04`.

## Related techniques

- [A08 · Tool poisoning & rug pulls](../../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md) · [D07 · Securing MCP](../patterns/D07-securing-mcp.md)
- [K25 · Safe model formats & signing](K25-safe-model-formats.md) · [F23 · Post-quantum cryptography & AI](../../01-security-fundamentals/F23-post-quantum-cryptography.md) · [D14 · AI supply-chain program](../operating/D14-ai-supply-chain-program.md) · [X09 · SDK & framework security cookbook](../../09-practice/sdk-security-cookbook.md)
- **Break-and-Fix lab:** [L06 · Rug pull](../../labs/L06-rug-pull/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K15 · Argument guards & schema validation](K15-argument-guards.md) · [📚 Part 7B](README.md) · [Next: K17 · Sandboxing agents ➡](K17-sandboxing.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
