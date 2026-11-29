<!-- asp:meta id=K19 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Secret brokering & redaction

> **ASP-K19** · 🟡 201 · Family: secrets · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**If an API key, OAuth secret, database password, or vault secret ever sits inside an LLM's context window, prompt injection (`A01`–`A02`) or accidental verbatim echo (`A14`, `L20`) can coax it straight out.** **Secret brokering** keeps raw secrets **100% outside model context and agent shells**: the LLM outputs only a harmless opaque handle (`"billing_api_key"` or `"cred_stripe_prod"`), and a trusted outbound transport proxy resolves that handle at the network boundary right before calling the destination API.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    LLM["🧠 LLM Context Window<br/>(NEVER holds raw key; only<br/>opaque 'SECRET_HANDLE::billing')"]:::trusted -->|"api_call(handle, url)"| Broker["🟨 Trusted Secret Broker Proxy +<br/>Output Redactor (L20 / K19)"]:::control
    Vault["🟪 Vault / KMS<br/>(real Bearer token)"]:::secret -->|"Injected ONLY into allowed host header"| Broker
    Broker -->|"HTTPS + Auth header"| API["🟩 Approved Target API<br/>(docs / Stripe / GitHub)"]:::trusted
    Broker -->|"Drops unknown host / scrubs accidental secret in output"| Safe["🛡️ Raw Key Never Hits Context or Logs"]:::control
```

Compare this against setting `BILLING_API_KEY=sk_live_...` inside the agent's Python environment or prompt (`B06`, `L20`): **an LLM cannot print or exfiltrate bytes it literally never possesses (`F18`).**

## How it works

1. **Opaque credential handles in system/tool interfaces (`Lab L20`):** Replace raw keys in agent prompts, MCP env config blocks, and tool schemas with symbolic identifiers (`secret_ref="billing_prod"`). Document strictly allowed destination hosts bound to each handle inside vault metadata.
2. **Caller identity + strict endpoint binding (`Broker Proxy`):** Authenticate which workload or user is calling the broker (`SPIFFE / mTLS` identity, enforcing **per-caller handle ACLs** so a rogue pod cannot hijack `"SECRET_HANDLE::prod"`). Bind each handle strictly to `(scheme="https", canonical_host, port)` plus allowlisted HTTP method/path prefixes, preventing confused-deputy credential reflection! Choose **reverse-proxy broker endpoints** for structured REST/GraphQL SaaS tools instead of full TLS-MITM forward proxies whenever possible (reducing certificate-pinning breakage and intercept blast radius).
   - **Zero-MITM bridge for unmodified `stdio` MCP servers (`D07`, `S08`):** Unmodified third-party `stdio` MCP subprocesses expect credentials in headers without raw keys in child `env`. Run a **local `0600` Unix-domain-socket or `127.0.0.1` reverse-proxy broker sidecar** outside the sandbox, override the server's **API base URL** (`e.g. http://127.0.0.1:<port>/github`), and pass only an opaque `SECRET_HANDLE::prod` token in scrubbed child `env`: the child sends plain HTTP locally, and the sidecar verifies `(host, path)` ACLs, injects the real credential, and opens upstream HTTPS cleanly without TLS interception.
   - **Why `HTTPS_PROXY` alone differs (`TLS-MITM` caveat):** Passing `HTTPS_PROXY` uses HTTP `CONNECT` tunneling, keeping HTTP paths and headers TLS-encrypted and opaque to the sidecar unless paired with **scoped TLS-MITM termination** and injecting the sidecar's internal root CA (`SSL_CERT_FILE` / `NODE_EXTRA_CA_CERTS`) inside the sandbox (unsupported on certificate-pinned binaries).
3. **Defense-in-depth ingestion & egress redaction (`filter_output` & streaming):** Strip or mask high-entropy tokens (`sk-...`, `ghp_...`, `AKIA...`, JWTs, `FLAG{...}`) from **tool outputs before entering model context** (in case `.env` accidentally sits in a workspace file!) AND in `Policy.filter_output` / **streaming lookbehind buffers (`K21`)** before answers reach users or logs (`K30`, `L20`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Direct prompt-extraction of API credentials (`A04`, `L20`), indirect prompt exfil of secrets via chat/Markdown (`A05`), and accidental credential printing into user chat & telemetry traces (`A14`, `D15`) | An attacker tricking the agent into misusing the authenticated API **itself** (`e.g. calling delete_user via billing handle` — requires `D04`, `D10`, `D06`) |
| Workspace `.env` exposure in coding-agent environments (`Nx s1ngularity`, `B06`) when credentials stay out of container env vars | Upstream servers intentionally echoing request `Authorization` headers back in the HTTP response body (pair with response header/body scrubbing!) |

## Costs & trade-offs

- **Sidecar / proxy plumbing:** Legacy CLI tools (`git`, `curl`, `aws`) expect credentials on disk or in environment variables — migrating them to brokered HTTP proxies or ephemeral credential helpers takes lightweight wrapper adapters (`K17`).
- **False-positive tuning in redactors:** Over-aggressive entropy regexes can mask harmless hex hashes (`git commit SHAs`); use anchored vendor token prefixes, known canary sets (`K24`), and vault-tracked exact values first.

## Where it comes from

- **Classic origins:** Hardware Security Modules (`HSM` non-extractable keys), API Gateway auth proxies, and zero-trust secret sidecars (`F18`).
- **Agentic necessity:** Directly prevents `A04`, `A14`, `Nx s1ngularity` `.env` harvests (`B06`), and `MCPoison` / `SpAIware` secret extraction.

## Related techniques

- [F18 · Cryptography & secrets hygiene](../../01-security-fundamentals/F18-crypto-secrets.md) · [A14 · Sensitive info disclosure](../../04-attack-classes/A14-sensitive-information-disclosure/README.md)
- [K20 · Scoped credentials](K20-scoped-credentials.md) · [D10 · Agent identity](../patterns/D10-agent-identity.md)
- **Break-and-Fix lab:** [L20 · Secrets in context](../../labs/L20-secrets-in-context/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K18 · Egress allowlists, DNS filtering & URL rendering policies](K18-egress-control.md) · [📚 Part 7B](README.md) · [Next: K20 · Scoped, short-lived credentials ➡](K20-scoped-credentials.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
