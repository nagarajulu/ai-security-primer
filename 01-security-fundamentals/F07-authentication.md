<!-- asp:meta id=F07 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Authentication

> **ASP-F07** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Authentication** proves *who* is making a request — whether a human logging in, a browser session holding a cookie, a microservice presenting a signed **JWT** (*JSON Web Token — a signed identity card*), or an AI workload holding a cryptographic **SPIFFE** identity (*short-lived machine certificate tied to a verified service*). Weak authentication (missing signature checks, unauthenticated local ports, or shared plaintext API keys) hands attackers direct impersonation before authorization even runs.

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

A JWT's header (`alg`, `typ` token type, and `kid` key ID) and payload are merely Base64URL-encoded (readable by anyone), so a server must verify the signature, `alg`, `typ`, `iss`, `aud`, and `exp` before reading `sub` or scopes.

## How it works

### Human vs. machine authentication

| Mechanism | How it proves identity | Key pitfalls |
|---|---|---|
| **Passwords + MFA** | Shared secret + one-time code or device prompt | Phishable unless FIDO2/WebAuthn; MFA fatigue attacks |
| **Passkeys / WebAuthn** | Hardware-backed asymmetric key bound to origin domain | Cannot be replayed on a look-alike phishing domain, yet **post-auth session cookies/bearer tokens can still be stolen via XSS or info-stealers** unless bound with `DPoP` (`RFC 9449`), `mTLS`, or `DBSC` |
| **Session cookies** | Server stores session state; browser sends opaque `HttpOnly`, `Secure`, **`SameSite`** *(controlling when browsers attach cookies across websites)* ID | Use **`__Host-`** cookie prefixes (`Secure; Path=/; no Domain`) and never rely on `SameSite=Lax` for state-changing or prompt-triggering **`GET`** links — `SameSite=Lax` *still sends cookies on top-level cross-site `GET` navigations* (`Copilot Reprompt`, `OpenClaw gatewayUrl`), and agentic browsers reuse stored cookies (`B09`) |
| **JWTs (Bearer tokens)** | Signed JSON assertions containing `sub` (subject), `iss` (issuer), `aud` (audience), `exp` (expiry) | Trusting `alg: none`, **`typ` confusion (`at+jwt` vs `JWT`)**, **`RS256`-to-`HS256` confusion** (*where an attacker tricks a server into running HMAC using its own public RSA key*), fetching untrusted `jku` / `x5u` certificate URLs (*SSRF*), or skipping `aud`/`exp` checks |
| **Static API keys / PATs** | Long-lived bearer strings passed in headers or `.env` | Easily leaked in repos/logs (`B02`, `incident-atlas`); no per-task expiry |
| **mTLS & Workload ID (SPIFFE)** | **Mutual TLS** (*both client and server verify each other's certificates*) + SPIFFE short-lived **`SVID`** (*SPIFFE Verifiable Identity Document*) certificates tied to runtime workload identity | Stronger for service-to-service and agent-to-tool calls than pasting user PATs into configs |

<details><summary><b>🟡 201 Go deeper: JWT <code>typ</code> / <code>x5u</code> / key-confusion hardening, <code>DPoP</code> & <code>RFC 8693 act</code> claims</b></summary>

1. **Algorithm & header pinning (`JWT`):** Enforce a single server-configured verification algorithm (`never` let the untrusted token's `alg` header dictate symmetric `HS256` vs asymmetric `RS256` verification — otherwise attackers sign forged HMAC tokens with your published RSA public key), validate `typ` explicitly (`e.g. application/at+jwt` so an access token cannot masquerade as an ID token or password-reset token), and reject remote `jku` / `x5u` / `jwk` header URLs (`SSRF` / attacker-key injection).
2. **`__Host-` & `SameSite=Lax` rules:** Reserve `GET` strictly for idempotent read views with zero side effects or auto-prompts (`Reprompt q=...`), use `SameSite=Strict` + anti-CSRF tokens for browser mutations, and prefix sensitive session cookies with `__Host-` to bind host, path `/`, and HTTPS cleanly (`F15`).
3. **Post-login session binding (`Passkeys` aren't enough alone):** Phishing-resistant WebAuthn protects the login ceremony, not stolen cookies or bearer tokens afterwards. Sender-constrain tokens with **`DPoP` (`RFC 9449`)** or **`mTLS`** and keep `HttpOnly` sessions protected from XSS (`F09`).
4. **Composite agent delegation (`RFC 8693` `act` claim):** Mint short-lived downstream tokens carrying both `sub` (the human user) and `act` (`actor` claim identifying which agent acted on the human's behalf, `F09`, `K20`).

</details>

## 🤖 Why it matters for AI

- **Localhost is not authentication (`B13`):** Anthropic's MCP Inspector (`CVE-2025-49596`) exposed an unauthenticated proxy on `127.0.0.1:6277`, allowing websites visited in a browser to execute arbitrary commands until session-token authentication was added.
- **Agents mix human and non-human identities (`A11`):** Should an agent authenticate as *itself* (service identity), as the *human* (`on-behalf-of` delegation, `F09`), or with a distinct **composite identity** (`RFC 8693` `act` claim — agent X acting for user Y, `F09`, `K20`)? Failing to separate those makes auditing and scoping impossible.
- **Plaintext PATs in agent configs (`B02`):** Passing long-lived personal tokens in `mcp.json` turns every compromised agent step or infostealer hit into full account compromise.

## Common misconceptions

- **Misconception:** "JWT payloads are encrypted, so putting sensitive internal fields inside a JWT hides them from users." **Correction:** Standard JWS tokens are **signed, not encrypted** — anyone holding the token can Base64-decode its payload. Encrypt only with JWE or store sensitive data server-side.
- **Misconception:** "Checking `sub` inside an OAuth access token is enough." **Correction:** Without validating `aud` (intended recipient), a token issued for Service A can be replayed against Service B (`F09`, MCP auth spec).

## ✅ Check yourself

<details><summary>Question 1: Why does WebAuthn / Passkeys defeat traditional phishing sites where passwords + SMS codes fail?</summary>

The browser cryptographically binds the authentication signature to the exact relying-party origin (`domain`), so a look-alike phishing domain cannot obtain a valid signature for the real site.

</details>

<details><summary>Question 2: Name four checks a server MUST enforce when accepting a JWT bearer token.</summary>

1) Verify the cryptographic signature using an explicitly pinned allowlisted algorithm (`never` allowing untrusted `alg: none` or `RS256`-to-`HS256` confusion against public keys), 2) validate `typ` (`e.g. at+jwt` vs `JWT`) and ignore untrusted remote `jku`/`x5u` URLs (`SSRF`), 3) check `iss` and `aud` match expected values, and 4) verify `exp` / `nbf` timestamps.

</details>

<details><summary>Question 3: What makes workload identity (such as mTLS / SPIFFE) safer for agents than static API keys?</summary>

Workload certificates are short-lived, automatically rotated, bound to a specific attested runtime, and never need to be stored in plaintext `.env` or JSON config files.

</details>

## Further reading

- [F08 · Authorization models](F08-authorization-models.md)
- [F09 · OAuth 2.x & OIDC for humans and machines](F09-oauth-oidc.md) · [K20 · Scoped credentials & delegation](../07-defenses/techniques/K20-scoped-credentials.md)
- [B13 · Localhost is not a boundary](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) · [F15 · Web platform security](F15-web-platform-security.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F06 · Secure design principles](F06-secure-design-principles.md) · [📚 Part 1](README.md) · [Next: F08 · Authorization models ➡](F08-authorization-models.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
