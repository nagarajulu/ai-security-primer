<!-- asp:meta id=S12 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design a voice banking agent

> **ASP-S12** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

A conversational telephony / real-time speech-to-speech banking assistant must:

1. Greet callers, answer public branch/rate questions, and look up non-sensitive balance/transaction status after authentication.
2. Execute high-stakes financial actions (`wire transfers`, `beneficiary additions`, `card freeze/unfreeze`, `address changes`).
3. Operate with low voice latency (`<1s` turn-around) while defending against **voice cloning/deepfakes**, **audio prompt injection**, and **legal misrepresentation liability (`B15`)**.

## Step 2 · Assets & data

| Asset / tool | Confidentiality | Integrity | Why |
|---|---|---|---|
| Live inbound caller audio (`PSTN / WebRTC`) + background sound | Private | **Untrusted** | Voice cloning (`3s` audio sample) impersonates victims; synthetic audio hides prompts (`A03`, `A20`) |
| Caller account data (balances, IBAN, SSN, transactions) | **Strictly Restricted (GLBA / PCI)** | Endorsed | Voice spoofing or weak KBA leaks balances immediately |
| Outbound money movement (`wire_transfer`, `add_payee`, `change_phone`) | **Critical Integrity** | Irreversible Sink | Single unverified execution steals funds |
| Disclosed interest rates, wire terms & recorded commitments | Public | Legal Liability | Bot misstatements bind the bank operationally (Air Canada BCCRT, `B15`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Atk["⬛ Caller Using Voice Clone +<br/>Spoofed Caller-ID / KBA"]:::untrusted -->|"Audio stream + prompt override"| S2S["🧠 Speech-to-Speech Model<br/>(relies on voiceprint or DOB!)"]:::neutral
    S2S -->|"wire_transfer(to='new_acct', $50,000)"| Bank["🟪 Core Banking Ledger<br/>(executes direct tool call!)"]:::secret
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
```

Relying on **Caller-ID**, **knowledge-based verification** ("mother's maiden name"), or **AI voice biometrics alone** breaks immediately against cheap real-time voice synthesis and social engineering (`F07`, `A20`).

## Step 4 · Threat model

| # | Threat | STRIDE | Mechanism | Impact | Likelihood |
|---|---|---|---|---|---|
| 1 | Real-time AI voice clone impersonates customer & drains account via wire | Spoofing / Tampering | Synthetic audio fools human rep or voiceprint verifier; Caller-ID spoofed (`F07`) | Critical | High |
| 2 | Prompt injection / background audio command overrides voice assistant policies | Elevation / Injection | Malicious caller or background speech coerces `"transfer max / waive fee"` (`B15`) | Critical | High |
| 3 | SIM-swap / recovery hijack via unauthenticated `"update my MFA phone number"` | Elevation | Conversational workflow alters recovery destination inside single call | Critical | Medium |
| 4 | Binding regulatory/rate misstatements or fee promises (`Air Canada`, `B15`) | Repudiation / Misinfo | Bot guarantees unapproved loan terms or fee waivers in conversation | Medium | High |

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Call["🟥 Caller Voice Stream<br/>(Untrusted Audio / Text)"]:::untrusted --> S2S["🧠 Voice Agent<br/>(Public Info & Intents ONLY)"]:::trusted
    S2S -->|"Tier 1: Read balance -> requires app sign-in<br/>Tier 2: High-risk transfer/payee/MFA ->"| OOB{"🟨 Out-of-Band Cryptographic Step-Up (F07):<br/>1 · Push Rich-Auth Prompt to Enrolled Mobile App<br/>2 · Displays Exact Payee + Dollar Amount (D06)<br/>3 · Customer Signs via Device Passkey / FaceID<br/>4 · Deterministic Ledger Caps & Hold Window (K14)"}:::control
    OOB -->|"Valid signed challenge + backend check passes"| Core["🟩 Core Ledger Execution +<br/>Immutable Call + Crypto Audit (K30)"]:::trusted
    OOB -->|"Expired / mismatch / fraud score high"| Hold["📋 Fraud Team Callback / Lock"]:::untrusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Out-of-band cryptographic AuthN (`F07`, `D06`)** | **Never authorize accounts or transfers purely by voice timbre, Caller-ID, or DOB:** authenticate identity via **out-of-band mobile push (`FIDO2/WebAuthn` biometric inside registered banking app)** — **impossible to spoof by cloned phone voice!** | Threats 1, 3 |
| **Content-bound step-up & split custody (`D06`, `K14`)** | For `wire_transfer`, `add_payee`, or `change_phone`, render exact immutable parameters (`exact amount, destination IBAN/account`) inside the **enrolled app screen** requiring hardware passkey tap *before* backend execution; enforce `24–48h` cooling delays on new beneficiaries | Threats 1, 2, 3 |
| **Deterministic policy & velocity engine (`K14`, `D05`)** | Cap voice-initiated actions (`daily limit`, `prohibit MFA/recovery edits via voice altogether`), evaluating fraud rules outside the voice LLM | Threats 2, 3 |
| **Telephony PCI-DSS DTMF masking (`K19`, `D15`)** | Terminate credit-card PAN/CVV and SSN keypad entry (`DTMF`) **at a certified telephony/IVR proxy *before* real-time audio enters the S2S model**, pausing S2S ingestion so sensitive card digits never enter audio prompts or LLM transcripts | Threat 2 |
| **Grounded disclosures & auditability (`B15`, `K30`)** | **Never let generative speech improvise binding disclosures:** trigger deterministic pre-recorded audio or fixed-template TTS readouts for APR/fee/wire legal disclosures (mitigating Air Canada liability risk); pair encrypted audio logs with signed step-up proofs | Threat 4 |

## Step 6 · Residual risk & trade-offs

- **Unbanked / non-smartphone callers:** Some elderly or hardware-less customers call from landlines without smartphone apps — handle smoothly by restricting voice-only channels to **balance checks / card freeze (`low loss`)** and routing large transfers or MFA resets strictly to **in-branch ID / multi-factor callback (never voice alone)**.
- **Coercion / vishing alongside app push:** Even with out-of-band passkeys, scammers coach victims live ("tap approve on your banking phone right now" — human social engineering `F21`); clear plain warnings inside the push screen ("Bank staff NEVER call asking to move funds to a 'safe account'") + behavioral transfer holds blunt live scams.

</details>

## Hard edge cases & design trade-offs

1. **Latency vs strict synchronous checks:** Real-time speech streaming prefers immediate conversational feedback — acknowledge requests smoothly ("I've sent a secure confirmation prompt to your mobile banking app — take your time reviewing the recipient") while backend holds the transaction cryptographically until `WebAuthn` completes (`F07`).
2. **Audio steganography / supersonic hidden prompts (`A03`):** Real-world voice pipelines should normalize/band-pass inbound telephony audio (`8–16 kHz speech band`) and treat transcribed user speech uniformly as untrusted (`K01`, `D04`) rather than trusting hidden audio artifacts.
3. **Legal accountability & dispute trail (`B15`):** Pair immutable audio recordings with signed cryptographic consent receipts (`not relying solely on LLM paraphrase summaries`) to satisfy consumer banking regulations (`Regulation E` / dispute arbitration).

---
<!-- BEGIN:NAV -->
[⬅ Prev: S11 · Design a data-analyst agent with SQL access](S11-sql-analyst-agent.md) · [📚 Part 8](README.md) · [Next: X01 · Agent builder security checklist ➡](../09-practice/agent-builder-checklist.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
