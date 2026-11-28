<!-- asp:meta id=F07 level=101 status=draft last_reviewed=2026-11 template=concept -->
# Authentication

> **ASP-F07** · 🟢 101 · Status: ✍️ Draft · Last reviewed: 2026-11

## TL;DR

**Authentication** proves *who* is making a request — whether a human logging in, a browser session holding a cookie, a microservice presenting a **JWT**, or an AI workload holding a cryptographic **SPIFFE** identity. Weak authentication (missing signature checks, unauthenticated local ports, or shared plaintext API keys) hands attackers direct impersonation before authorization even runs.

## 🧠 Everyday analogy

Authentication is checking a person's **government passport** at an airport gate; **authorization** (`F08`) is checking whether their boarding pass actually grants access to seat 4A or the cockpit. Having a real passport never guarantees you're allowed behind the controls.

## The picture

### 1 · Authentication strength ladder & token anatomy

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    A["🟥 None / IP-based<br/>(localhost trust -> DNS rebinding)"]:::untrusted --> B["🟨 Password / static API key<br/>(phishable, leaked in .env)"]:::control
    B --> C["🟨 Password + TOTP/Push MFA<br/>(push-fatigue risk)"]:::control
    C --> D["🟩 Passkeys / WebAuthn<br/>(phishing-resistant origin binding)"]:::trusted
    C --> E["🟩 mTLS / SPIFFE Workload ID<br/>(short-lived X.509 / SVID certs)"]:::trusted
```

Strong authentication replaces static shared secrets and network assumptions ("it came from localhost") with cryptographic proofs bound to origins or short-lived workload certificates.

### 2 · JWT anatomy (and common verification bugs)

```mermaid
flowchart LR
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    H["Header<br/>alg: RS256 · kid: k1"]:::neutral --> P["Claims Payload<br/>sub, iss, aud, exp"]:::secret --> S["Cryptographic Signature<br/>Verify BEFORE trusting claims"]:::control
```

A JWT's header and payload are merely Base64URL-encoded (readable by anyone), so a server must verify the signature, `iss`, `aud`, and `exp` before reading `sub` or scopes.

## How it works

### Human vs. machine authentication

| Mechanism | How it proves identity | Key pitfalls |
|---|---|---|
| **Passwords + MFA** | Shared secret + one-time code or device prompt | Phishable unless FIDO2/WebAuthn; MFA fatigue attacks |
| **Passkeys / WebAuthn** | Hardware-backed asymmetric key bound to origin domain | Cannot be replayed on a look-alike phishing domain |
| **Session cookies** | Server stores session state; browser sends opaque `HttpOnly`, `Secure`, `SameSite` ID | Susceptible to CSRF if `SameSite`/CSRF protections fail, or to agentic browser cookie reuse (`B09`) |
| **JWTs (Bearer tokens)** | Signed JSON assertions containing `sub` (subject), `iss` (issuer), `aud` (audience), `exp` (expiry) | Trusting `alg: none`, key confusion (`RS256` treated as `HS256`), skipping `aud` or `exp` checks |
| **Static API keys / PATs** | Long-lived bearer strings passed in headers or `.env` | Easily leaked in repos/logs (`B02`, `incident-atlas`); no per-task expiry |
| **mTLS & Workload ID (SPIFFE)** | Both client and server present short-lived X.509 certificates tied to runtime workload identity | Stronger for service-to-service and agent-to-tool calls than pasting user PATs into configs |

## 🤖 Why it matters for AI

- **Localhost is not authentication (`B13`):** Anthropic's MCP Inspector (`CVE-2025-49596`) exposed an unauthenticated proxy on `127.0.0.1:6277`, allowing websites visited in a browser to execute arbitrary commands until session-token authentication was added.
- **Agents mix human and non-human identities (`A11`):** Should an agent authenticate as *itself* (service identity), as the *human* (`on-behalf-of` delegation, `F09`), or with a distinct **composite identity** (agent X acting for user Y)? Failing to separate those makes auditing and scoping impossible.
- **Plaintext PATs in agent configs (`B02`):** Passing long-lived personal tokens in `mcp.json` turns every compromised agent step or infostealer hit into full account compromise.

## Common misconceptions

- **Misconception:** "JWT payloads are encrypted, so putting sensitive internal fields inside a JWT hides them from users." **Correction:** Standard JWS tokens are **signed, not encrypted** — anyone holding the token can Base64-decode its payload. Encrypt only with JWE or store sensitive data server-side.
- **Misconception:** "Checking `sub` inside an OAuth access token is enough." **Correction:** Without validating `aud` (intended recipient), a token issued for Service A can be replayed against Service B (`F09`, MCP auth spec).

## ✅ Check yourself

<details><summary>Question 1: Why does WebAuthn / Passkeys defeat traditional phishing sites where passwords + SMS codes fail?</summary>

The browser cryptographically binds the authentication signature to the exact relying-party origin (`domain`), so a look-alike phishing domain cannot obtain a valid signature for the real site.

</details>

<details><summary>Question 2: Name three checks a server MUST enforce when accepting a JWT bearer token.</summary>

1) Verify the cryptographic signature using an explicitly allowlisted algorithm and trusted key (never trusting `alg: none` or unverified `jku`/`kid` headers), 2) check `iss` and `aud` match expected values, and 3) verify `exp` / `nbf` timestamps.

</details>

<details><summary>Question 3: What makes workload identity (such as mTLS / SPIFFE) safer for agents than static API keys?</summary>

Workload certificates are short-lived, automatically rotated, bound to a specific attested runtime, and never need to be stored in plaintext `.env` or JSON config files.

</details>

## Further reading

- [F08 · Authorization models](F08-authorization-models.md)
- [F09 · OAuth 2.x & OIDC for humans and machines](F09-oauth-oidc.md)
- [B13 · Localhost is not a boundary](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F06 · Secure design principles](F06-secure-design-principles.md) · [📚 Part 1](README.md) · [Next: F08 · Authorization models ➡](F08-authorization-models.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
