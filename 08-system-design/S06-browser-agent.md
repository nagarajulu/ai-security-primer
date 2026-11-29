<!-- asp:meta id=S06 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design a browser agent with password-manager access

> **ASP-S06** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An agentic browser assistant integrated with a user's password manager must:

1. Search, read, and summarize arbitrary public websites (`reddit.com`, docs, forums).
2. Log into selected user portals (`payroll`, `SaaS expenses`, `airlines`) when asked and fill saved credentials.
3. Support sensitive user flows without exposing passwords into webpage scripts or untrusted tabs.

## Step 2 · Assets & data

| Asset / tool | Confidentiality | Integrity | Why |
|---|---|---|---|
| Arbitrary web pages, comments, HTML DOM & screenshots | Public | **Untrusted** | Attackers embed hidden text or OCR text on any page visited (`A19`, `B09`) |
| Password vault & session cookies / TOTP seeds | **Restricted** | Privileged | Stealing vault items or cookies unlocks every user account |
| Browser navigation, `click`, `type`, clipboard, form submit | Cross-Origin Sink | Action | Erases the browser Same-Origin Policy (`F15`) if cookies/vault span origins |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Web["🟥 Arbitrary Web Page / Reddit Thread<br/>(hidden DOM / screenshot text)"]:::untrusted --> Ag["🧠 Agentic Browser<br/>(daily profile + password ext unlocked)"]:::neutral
    Vault["🟪 Unlocked Vault + Logged-In<br/>Gmail / Banking Cookies"]:::secret --> Ag
    Ag -->|"switches tab, fills OTP, or navigates URL."| Exfil["⬛ Attacker Collector<br/>(cross-origin / trailing-dot bypass)"]:::untrusted
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Running inside a single unlocked profile turns any prompt injection on Tab A into an authenticated cross-origin agent driving Tab B (`Comet` hijack, `B09`) and reading saved passwords straight out of the UI (`A19`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Cross-origin session/OTP hijack from public forum comment (`Comet` `B09`, `Elevation / Disclosure`) | Indirect injection navigates shared browser to user inbox/account page | Critical / High |
| Prompt tricks agent into reading or typing saved password onto `evil.example` (`Info Disclosure`) | Browser agent types vault plaintext into untrusted page field (`K19`) | Critical / High |
| FQDN trailing-dot / redirect / Punycode bypasses domain allowlist (`Security Bypass`) | Host check forgets trailing `.` (`victim.example.` vs `victim.example`) | High / Medium |
| Hidden CSS / screenshot prompt injection overrides action mid-login (`Tampering`) | Offscreen DOM text (`opacity:0`) steers next form click (`A03`) | High / High |

### Hardened architecture overview

Browse public pages exclusively inside zero-cookie, zero-vault ephemeral containers (`K17`), isolate authenticated SaaS logins per canonical origin (trailing-dot stripped, Punycode normalized, `B09`), autofill credentials out-of-band without exposing plaintext to the LLM (`K19`), and require out-of-DOM WebAuthn/passkey confirmation (`D06`) on sensitive submits.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Pub["🟥 Untrusted Public Browse<br/>(Ephemeral Incognito Container,<br/>ZERO cookies / ZERO vault)"]:::untrusted -->|"Read-only structured text<br/>no cross-profile creds"| Host["🤖 Orchestrator Host"]:::trusted
    Auth["🟨 Isolated Per-Origin Container +<br/>Non-Extractable Credential Broker (K19):<br/>1 · Origin Canonicalized (K22, strip trailing .)<br/>2 · Trusted Host Autofills Password Directly<br/>3 · Human Clicks Passkey/Submit (D06)"]:::control --> Portal["🟩 Approved Portal Session<br/>(Cannot visit evil tabs)"]:::trusted
    Vault["🟪 Vault (Protected Out-of-Band)"]:::secret -->|"Never enters LLM / DOM read!"| Auth
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Profile & origin isolation (`F15`, `K17`)** | **Never mix unauthenticated web research and authenticated sessions in one cookie jar:** browse public pages solely inside disposable **zero-cookie, zero-extension containers**; open authenticated SaaS logins only inside separate single-origin pinned profiles | Threat 1 |
| **Non-extractable vault brokering (`K19`, `F18`)** | **Agent NEVER sees passwords, TOTP codes, or vault UI (`K19`):** host asks the password manager securely out-of-band; the vault verifies exact canonical TLS origin matching before filling inputs natively — blocking autofill after cross-origin redirects | Threat 2 |
| **URL canonicalization & allowlists (`K22`, `K18`)** | Canonicalize hostnames via Punycode + strip trailing dots (`rstrip(".")`) + forbid userinfo `@` and IP literals (`B09`); cancel pending login flows if page navigates across origins | Threat 3 |
| **Human-in-the-loop step-up (`D06`, `F07`)** | Require explicit user tap/WebAuthn touch outside the DOM before credential release or final money/settings form submit (with exact canonical target domain shown clearly) | Threats 1, 2, 4 |

## Step 6 · Residual risk & trade-offs

- **Auth-wall breakage on public browsing:** Unauthenticated incognito containers cannot browse paywalled or logged-in forums automatically unless the user starts an explicit per-site isolated session (deliberate friction enforcing SOP).
- **Compromised target SaaS domain itself (`stored XSS` inside payroll portal):** Origin-bound vault brokering guarantees `evil.example` never gets `payroll.internal`'s password, though third-party HTML rendered *inside* `payroll.internal` still requires `K21` / step-up submit review (`D06`).

</details>

## Hard edge cases & design trade-offs

1. **Email OTP phishing via Gmail + another portal:** If a user keeps email open inside an authenticated browser container alongside a banking login, an injected task could read OTP codes from mail tabs. Lock cross-app reads so OTP emails are excluded from general browser-agent contexts (`D04` / separate OS profiles).
2. **Clipboard side-channel leakage:** Even if passwords aren't returned to LLM text, "Copy password" shortcuts leak to untrusted clipboard watchers; inject credentials directly via privileged browser autofill APIs without touching the OS clipboard.
3. **Passkeys (`WebAuthn`) over static passwords:** Prefer hardware/platform passkeys (`F07`) wherever supported — passkeys bind cryptographically to TLS origins at browser-kernel level and refuse interaction on `example.com.` spoof domains automatically.

## Further reading

- [P09 · Browser & computer-use agents](../02-how-ai-and-agents-work/P09-browser-and-computer-use-agents.md) · [B09 · Agentic browser injection](../06-breach-anatomies/B09-agentic-browser-injection.md)
- [F15 · Web platform security](../01-security-fundamentals/F15-web-platform-security.md) · [K19 · Secret brokering & redaction](../07-defenses/techniques/K19-secret-brokering.md)
- [Lab L02 · Poisoned web page](../labs/L02-poisoned-web-page/README.md) · [Lab L07 · SSRF fetch tool](../labs/L07-ssrf/README.md) · [Lab L22 · Browser origin & SOP](../labs/L22-browser-origin-sop/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S05 · Design a customer-support agent that can issue refunds](S05-refund-agent.md) · [📚 Part 8](README.md) · [Next: S07 · Design an MCP server marketplace ➡](S07-mcp-marketplace.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
