<!-- asp:meta id=F15 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Web platform security

> **ASP-F15** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Browsers enforce the **Same-Origin Policy (SOP)** so malicious websites cannot read your bank or localhost dashboard — while **CSP** restricts which external scripts or images a page may load, and **CORS** selectively opens SOP. AI systems break these browser boundaries in two ways: local dev servers omit origin/auth checks (**"localhost is not a boundary"**), and **agentic browsers** use your logged-in cookies to bypass SOP directly.

## 🧠 Everyday analogy

Your browser keeps each website locked in its own soundproof office (Same-Origin Policy) and installs one-way blinds on the windows (CSP). An unauthenticated `localhost` AI server leaves its side door unlocked to anyone walking past; meanwhile, a browser-driving agent takes your master keycard and walks straight between offices on your behalf.

## The picture

### 1 · Same-Origin Policy & cross-origin localhost exposure

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Evil["🟥 Evil webpage<br/>https://attacker.invalid"]:::untrusted -->|"Browser blocks response read<br/>(SOP)"| Bank["🟪 Your bank<br/>https://bank.example"]:::secret
    Evil -->|"1 · Wildcard CORS / 0.0.0.0<br/>2 · Or query-param CSRF"| Local["🟨 Unauthenticated local AI tool<br/>127.0.0.1:6277 / Ollama / Inspector"]:::control
    linkStyle 1 stroke:#cf222e,stroke-width:3px
```

SOP blocks cross-origin *reads* unless the target server sends permissive CORS headers — yet *writes* (CSRF), WebSocket upgrades, DNS rebinding, and `0.0.0.0` listeners still expose local AI servers from any open browser tab.

### 2 · DNS-rebinding attack against a local AI server

```mermaid
sequenceDiagram
    autonumber
    actor Victim as 🟩 Victim Browser Tab
    participant DNS as ⬛ Attacker DNS (TTL = 0s)
    participant Local as 🟨 Local AI Service (localhost:6277)

    Victim->>DNS: Resolves http://attacker.invalid:6277/
    DNS-->>Victim: Returns 203.0.113.50 (serves malicious JS on port 6277)
    Note over Victim,DNS: Page JS waits until DNS TTL=0s entry expires
    Victim->>DNS: Same-origin fetch http://attacker.invalid:6277/sse
    DNS-->>Victim: Now resolves to 127.0.0.1
    Note over Victim: Same scheme + host + port -> Same-Origin Policy PASSES!
    Victim->>Local: Reads/calls local MCP proxy on 127.0.0.1:6277 unless Host checked
```

By preserving the exact `(scheme, host, port)` tuple (`http://attacker.invalid:6277`) while shifting DNS from a public IP to `127.0.0.1`, a malicious webpage gains full Same-Origin read/write access against local AI tools that skip `Host` validation, `Origin` checks, or bearer auth.

## How it works

### 1 · Core browser security controls

- **Same-Origin Policy (SOP):** Two URLs share an origin only when `(scheme, host, port)` match identically. Scripts in `https://a.example` cannot read responses from `https://b.example` or `http://127.0.0.1:6277` unless allowed explicitly.
- **CORS (`Access-Control-Allow-Origin`):** Opt-in server headers telling the browser which origins may read responses. Distinguish **two different exposures**: **(1) Unauthenticated `ACAO: *`** (`GHSA-rvjm-7hvp-f868`) lets any browser tab read unauthenticated responses (note browsers *forbid* combining `ACAO: *` with `Access-Control-Allow-Credentials: true`, and block `Authorization: Bearer` headers unless preflight explicitly grants `Access-Control-Allow-Headers: Authorization`); **(2) Reflected arbitrary `Origin` + `ACAC: true`** is far deadlier on cookie/HTTP-auth dashboards because it bypasses SOP *with* user credentials attached. Never reflect unvalidated `Origin` headers or use wildcard `*` on local listeners.
- **Fetch Metadata (`Sec-Fetch-Site`) & Private Network Access (PNA):** Validate `Sec-Fetch-Site` on local servers (reject `Sec-Fetch-Site: cross-site`) alongside strict `Host` + `Origin` + per-session Bearer tokens, and note that Chrome's **Private Network Access (PNA)** / Local Network Access permission model is an evolving defense-in-depth layer rather than an excuse to skip server-side authentication (`Lab L16`).
- **CSRF & `SameSite` cookies:** SOP prevents *reading*, not *sending* state-changing requests (including WebSockets unless `Origin` is validated). Defend with anti-CSRF tokens, `SameSite=Lax`/`Strict` cookies, and **strict `Origin` header validation** on every local HTTP/WebSocket endpoint.
- **Content Security Policy (CSP):** Limits which origins a web UI may connect to (`connect-src`) or load images from (`img-src`). **Allowlist hygiene matters:** Salesforce Agentforce's `ForcedLeak` (`B11`) abused an allowlisted but **expired domain** purchased for **$5** to pass CSP image/link exfiltration!

### 2 · Why "localhost is not a boundary" (`B13`) — three distinct local exposure classes

Do not conflate three separate local exposure bugs:

1. **`0.0.0.0` listener binding:** Listening on all network interfaces (`0.0.0.0`) lets remote LAN or Wi-Fi peers connect straight to local dev ports (`Ollama`, unauth registries).
2. **`0.0.0.0`-day (browser target bypass):** Websites targeting `http://0.0.0.0:<port>` on macOS/Linux bypass host/private-network localhost filters unless servers validate `Host`/`Origin` and auth (`CVE-2024` browser disclosure campaign).
3. **Same-port DNS rebinding (`TTL=0`):** Shifting `http://attacker.invalid:6277` from `203.0.113.50` -> `127.0.0.1` bypasses SOP unless the server enforces an exact `Host` allowlist + session token:

- **MCP Inspector (`CVE-2025-49596`, CVSS 9.4):** Fixed in `0.14.1` (Oligo, June 2025). Lack of auth between the client UI (port `6274`) and proxy (port `6277`) enabled remote RCE from a malicious webpage via DNS rebinding / `0.0.0.0-day` (`Lab L16`).
- **OpenClaw (`CVE-2026-25253`, CVSS 8.8):** Fixed in `v2026.1.29`. The Control UI accepted a `gatewayUrl` query parameter and auto-connected a WebSocket, sending an auth token externally.
- **Probllama (`CVE-2024-37032`) & ShadowRay (`CVE-2023-48022`):** Unauthenticated inference/job APIs exposed RCE across both `localhost` and internet-facing deployments.

## 🤖 Why it matters for AI

- **MCP Streamable HTTP security:** The MCP transport spec mandates strict **`Origin` header validation** on localhost servers to prevent DNS rebinding, alongside binding `127.0.0.1` explicitly and requiring bearer tokens (`D07`, `Lab L16`).
- **Exfiltration via CSP gaps (`A05`):** Markdown images inside web chat interfaces bypass backend network firewalls because the *user's browser* fetches `![](https://...)`; only strict CSP + image proxying stops it (`K18`, `K21`).
- **Agentic browsers bypass SOP structurally (`P09`, `B09`):** Because a browser agent operates inside the user's authenticated profile, an injection on Reddit can instruct the agent to read another tab's email or bank page — defeating SOP across tabs (`B09`).

## Common misconceptions

- **Misconception:** "Binding my local MCP server to `127.0.0.1` makes authentication unnecessary." **Correction:** Any website open in your browser can trigger DNS rebinding, WebSocket connections, or cross-origin form posts against `127.0.0.1` unless you verify `Host`/`Origin` and require a per-session secret (`B13`, `Lab L16`).
- **Misconception:** "Our web app uses CSP, so Markdown image exfiltration is impossible." **Correction:** CSP is only as strong as its strictest directive: wildcard CDNs, link-unfurling services, and expired allowlisted domains (`ForcedLeak`, `B11`) still leak secrets.

## ✅ Check yourself

<details><summary>Question 1: Why didn't the browser's Same-Origin Policy stop a random website from exploiting Anthropic's MCP Inspector (`CVE-2025-49596`)?</summary>

Through DNS rebinding (switching the attacker domain's DNS record to `127.0.0.1` after short TTL expiry) or `0.0.0.0` binding, the browser treats requests to the local proxy on port `6277` as same-origin — and the unauthenticated proxy lacked `Host`/`Origin` checks and auth tokens.

</details>

<details><summary>Question 2: How did `ForcedLeak` (`B11`) defeat Salesforce Agentforce's CSP?</summary>

An organization-level CSP / Trusted URL allowlist still contained an expired domain (`my-salesforce-cms.com` class in reporting). Researchers bought that expired domain for $5 and used it as a valid exfiltration sink that passed CSP checks.

</details>

<details><summary>Question 3: What three HTTP checks must every local HTTP/SSE MCP server enforce?</summary>

1) Bind exclusively to `127.0.0.1` (never `0.0.0.0`), 2) Validate `Origin` and `Host` headers against a fixed local allowlist, and 3) Require a cryptographically random bearer token generated at startup (`Lab L16`).

</details>

## Further reading

- [Oligo Security (Jun 27, 2025), *Critical RCE Vulnerability in Anthropic MCP Inspector (CVE-2025-49596)*](https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596)
- [Brave (Aug 20, 2025), *Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet*](https://brave.com/blog/comet-prompt-injection/)
- [Noma Security (Sep 25, 2025), *ForcedLeak: Agent Risks Exposed in Salesforce Agentforce*](https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/)
- [Lab L16 · Localhost is not a boundary](../labs/L16-localhost-boundary/README.md) · [B13 · Localhost is not a boundary](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F14 · Classic web vulnerabilities you will meet again in AI tools](F14-classic-web-vulns.md) · [📚 Part 1](README.md) · [Next: F16 · Isolation & sandboxing ➡](F16-isolation-sandboxing.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
