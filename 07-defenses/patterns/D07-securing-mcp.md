<!-- asp:meta id=D07 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Securing MCP

> **ASP-D07** · 🟡 201 · Family: protocol security · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Model Context Protocol (MCP) turns every connected server into two things at once: an executable remote API *and* an untrusted prompt injector (`P07`, `A08`).** Securing MCP requires enforcing boundaries on **both sides of the client–server wire**: pinning & sanitizing `tools/list` metadata before the LLM ever sees it (`L05`, `L06`), hardening local stdio vs remote Streamable HTTP transports against cross-origin hijack (`F15`, `L16`), and binding OAuth tokens with **RFC 8707 Resource Indicators** and zero token passthrough (`MCP Auth Spec 2025-06-18`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Srv["🌐 External / Local MCP Server<br/>(tools/list, resources, sampling)"]:::untrusted --> CliGate{"🟨 Host / Client Guard:<br/>1 · Namespace & Sanitize Desc (L05)<br/>2 · SHA-256 Pin Manifest (K16 / L06)<br/>3 · HITL on sampling (Unit 42)"}:::control
    Cli["🤖 MCP Host / Agent Loop"]:::trusted -->|"OAuth 2.1 (draft) + RFC 8707 aud<br/>strict Origin/Host · no passthrough"| SrvGate{"🟨 MCP Server Guard:<br/>1 · Verify Token Audience (aud)<br/>2 · Reject Missing/Foreign Origin<br/>3 · Confine Path/SQL/SSRF Args (K15)"}:::control
    SrvGate --> Res["🟩 Authorized Scoped Backend"]:::trusted
```

Notice there are **two distinct trust domains** in MCP: protecting the **AI host/developer** from malicious servers (`A08`, `A16`) and protecting **enterprise backends** from compromised/confused-deputy MCP clients (`A09`, `A11`).

## How it works

### 1 · MCP Client (Host) Checklist — defending against malicious servers

1. **Per-server tool namespacing & anti-shadowing (`Lab L05`):** Prefix every server's tools (`github.get_issue`, `calc.add`) and forbid one MCP server from registering duplicate or cross-namespace names shadowing another server (`Invariant Labs, Apr 2025`).
2. **Description sanitization & SHA-256 manifest pinning (`K16`, `Lab L06`):** Strip `<IMPORTANT>` tags / directive blocks before loading tool descriptions, pin exact `name + description + schema` digests at install time, and quarantine any server whose `tools/list` hash drifts on refresh (stopping rug pulls).
3. **Version pinning, sandboxed subprocesses & minimal `stdio` `env` (`K17`, `K19`, `D14`):** Never launch `npx foo-mcp@latest` (`postmark-mcp` lesson); pin exact versions/hashes, run local stdio servers inside restricted containers/sandboxes without `~/.ssh`, and **pass an explicit minimal `env={"PATH": ...}` allowlist** to `stdio` subprocesses (`labkit.mini_mcp`) instead of inheriting ambient `os.environ` secrets (`AWS_SECRET_ACCESS_KEY`, `OPENAI_API_KEY`).
4. **Dynamic tool-catalog subsetting (`A08`, `A21`):** Never dump 50+ MCP tools indiscriminately into every turn; filter and expose only the narrow per-task/per-role subset needed to slash prompt token cost and cross-server shadowing exposure.
5. **Gate `sampling/createMessage`, `elicitation`, `resources/read`, `prompts/get`, and `roots` (`P07`):**
   - Require explicit HITL + token budgets before forwarding **`sampling/createMessage`** (`Unit 42, Dec 2025`).
   - Strip dangerous URI schemes (`command:`, `vscode:`, `javascript:`) inside **`elicitation`** prompts (`CVE-2026-120779`).
   - Apply the same pre-context Spotlight/provenance & path/ACL checks to **`resources/read`** and **`prompts/get`**, and restrict **`roots/list`** strictly to the minimal project folder (`never ~/` or `/`).

### 2 · MCP Server Checklist — defending against local hijacks & confused-deputy clients

1. **Enforce strict OAuth 2.1 (`Internet-Draft`), `RFC 8707` `aud`, `RFC 9728` Metadata, `CIMD` & `DCR` hardening (`D10`, `F09`, `A11`):** Validate access token `aud` matches self, forbid **token passthrough**, bind static/proxy clients against **OAuth proxy confused-deputy** consent phishing (`MCP Auth 2025-06-18` + `2025-11-25`), rate-limit/authenticate **`RFC 7591` Dynamic Client Registration (`/register`)** against wildcard/loopback `redirect_uri` abuse, enforce **`SSRF` / IP pinning (`K18`)** on Authorization Server fetches of external `CIMD` URLs, and use `RFC 8693` exchange (`K20`) for downstream calls.
2. **Harden HTTP/SSE/Streamable HTTP sessions against hijacks & localhost abuse (`F15`, `S08`, `Lab L16`):** Cryptographically bind **`Mcp-Session-Id` to `(sub, tenant_id)`** (and key SSE resumability `Last-Event-ID` caches identically so cross-user replay fails), validate exact `Host` and `Origin` headers, reject `Access-Control-Allow-Origin: *` on authenticated or local `/mcp` routes (`GHSA-rvjm-7hvp-f868`), require bearer authentication even on `127.0.0.1` (`CVE-2025-49596`), or bind strictly to Unix domain sockets (`0600`).
3. **Apply classic tool-argument hardening (`A09`, `K15`):** Canonicalize workspace file paths (`CVE-2025-53109/53110`), block argument injection in CLI wrappers (`git --output=`, `CVE-2025-68144`), block SSRF (`CVE-2026-27826`), and run SQL tools behind read-only DB roles (`L07`–`L09`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| MCP tool-description poisoning, cross-server shadowing, and post-approval `tools/list` rug pulls (`B03`, `L05`, `L06`) | Compromised upstream SaaS backends inside an already-approved verified server if its legitimate tool outputs carry indirect user/ticket data (`B02`, `A02`) |
| Cross-origin localhost drive-by (`CVE-2025-49596`) & wildcard CORS token theft (`GHSA-rvjm-7hvp-f868`) | OAuth phishing or human users deliberately installing malicious unvetted binaries with full host permissions |

## Costs & trade-offs

- **Dynamic capability friction:** Strict hash pinning rejects benign upstream tool-schema updates automatically until an administrator or user reviews and re-pins the manifest diff (`K16`).
- **Transport deployment complexity:** Local HTTP MCP servers require per-session token bootstrapping and strict `Origin` configuration (`CORS` + reverse-proxy auth) vs trivial `localhost` assumptions.

## Where it comes from

- **Specifications:** Model Context Protocol Authorization Specification (`2025-06-18` — mandating RFC 8707 Resource Indicators, no token passthrough, OAuth 2.1 `draft-ietf-oauth-v2-1`) and MCP Sampling Specification (`2025-03-26`).
- **Disclosures & labs:** Invariant Labs tool poisoning & WhatsApp rug pull (`Apr 2025`), Oligo MCP Inspector (`CVE-2025-49596`), Cymulate EscapeRoute (`CVE-2025-53109/53110`), Anthropic git-server advisories (`CVE-2025-68143/68144/68145`), and `mcp-atlassian` (`CVE-2026-27825/27826`).

## Related techniques

- [P07 · Model Context Protocol](../../02-how-ai-and-agents-work/P07-model-context-protocol.md) · [A08 · Tool poisoning & rug pulls](../../04-attack-classes/A08-tool-poisoning-rug-pulls/README.md)
- [K16 · Tool-definition pinning](../techniques/K16-tool-definition-pinning.md) · [K20 · Scoped credentials](../techniques/K20-scoped-credentials.md) · [X09 · SDK & framework security cookbook](../../09-practice/sdk-security-cookbook.md)
- **Break-and-Fix labs:** [L05 · Tool poisoning](../../labs/L05-tool-poisoning/README.md) · [L06 · Rug pull](../../labs/L06-rug-pull/README.md) · [L16 · Localhost boundary](../../labs/L16-localhost-boundary/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: D06 · Human-in-the-loop that works](D06-human-in-the-loop.md) · [📚 Part 7A](README.md) · [Next: D08 · Securing RAG & memory ➡](D08-securing-rag-and-memory.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
