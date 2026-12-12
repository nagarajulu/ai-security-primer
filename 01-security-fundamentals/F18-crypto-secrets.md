<!-- asp:meta id=F18 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Cryptography & secrets essentials

> **ASP-F18** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Engineers routinely confuse **encoding**, **hashing**, **encryption**, and **signing** — and then store API keys inside `.env` files, agent environments, or system prompts where prompt injection steals them effortlessly. Good secrets hygiene pairs **cryptographic verification** (pins and signatures) with **short-lived, brokered credentials kept outside the model context**.

## 🧠 Everyday analogy

- **Encoding (Base64):** Translating a note into Morse code — anyone can decode it instantly (no secrecy).
- **Hashing (SHA-256):** A tamper-evident wax fingerprint — you cannot reconstruct the letter from the hash, yet changing one comma produces a completely different fingerprint.
- **Encryption (AES / TLS):** Locking the note inside a safe only keyholders can open (confidentiality).
- **Signing / HMAC:** An unforgeable stamp proving who sent the letter and that nobody altered it in transit (authenticity + integrity).

> **Plain-English key terms (`101`):** A **`KMS` (Key Management Service)** or **`HSM`** is a managed vault that generates and protects master keys (`so your Python app never holds the root key in .env`). **`Envelope encryption`** means encrypting large files with a disposable per-file key and locking that small key with `KMS`. A **`SAS token`** (`Azure`) or **`service_role` key** (`Supabase`) is a pre-signed pass — if set with no expiry or full admin rights, anyone who steals that string holds the keys until revoked (`B04`).

## The picture

### 1 · Sign vs. verify flow (integrity & origin proof)

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Sign["🟩 Publisher signs artifact / schema<br/>Hash + Private signing key"]:::trusted --> Bundle["⬜ Artifact + Signature / Hash"]:::neutral
    Bundle --> Ver["🟨 Client verifies BEFORE execution<br/>Check public key / pinned SHA-256"]:::control
    Ver -->|"Valid signature"| Allow["🟩 Run trusted tool or model"]:::trusted
    Ver -->|"Hash mismatch (tampered)"| Block["🛡️ Reject & alert"]:::control
```

Signing and cryptographic pinning ensure that neither a supply-chain proxy nor an MCP rug-pull server can silently alter instructions or weights after approval.

### 2 · Short-lived secret lifecycle (keeping secrets outside the LLM)

```mermaid
sequenceDiagram
    autonumber
    actor Agent as 🧠 Agent / Harness
    participant Broker as 🟨 Secret Broker / KMS
    participant API as 🟦 Downstream API

    Note over Agent,Broker: Agent holds NO long-lived API keys
    Agent->>Broker: Requests action using short-lived capability / OAuth handle
    Broker->>Broker: Verifies policy + injects credential in HTTP header
    Broker->>API: Calls API with short-lived scoped token
    API-->>Broker: Returns API data (scrubbed of auth headers)
    Broker-->>Agent: Returns sanitized response only
```

Putting a deterministic secret broker or KMS proxy between the model and external APIs guarantees that even full context leakage (`A04`, `A14`) cannot spill raw API keys or database credentials.

## How it works

### 1 · Picking the right cryptographic primitive

| Primitive | Security goal | Common AI misuse | Right pattern |
|---|---|---|---|
| **Base64 / URL encoding** | Transport formatting only | Hiding secrets or "defanging" payloads via Base64 | Never treat encoding as protection; attackers & LLMs decode Base64 natively (`A01`, `A03`) |
| **Cryptographic hash (SHA-256)** | Tamper detection, digest pinning | Using non-cryptographic hashes or hashing unsalted passwords | Hash-pin MCP tool descriptions (`K16`) and model lockfiles (`K25`) |
| **Encryption (TLS, AES-GCM, Envelope KMS)** | Confidentiality in transit & at rest | Shipping unencrypted `http://` local bridges or omitting TLS verification | Enforce TLS everywhere + KMS envelope keys (`KMS` protects data keys that encrypt payloads) |
| **MAC / Digital Signatures (HMAC, Ed25519, Sigstore)** | Authenticity + integrity | Unsigned MCP registries, unsigned `pickle` weights, unverified prompts | Sign model weights (`K25`) and tool manifests (`K16`) before loading |

### 2 · Five rules for secrets in AI applications

1. **Prompts are never secret storage (`A04`):** Putting `DISCOUNT_CODE`, `INTERNAL_API_KEY`, or internal admin passwords inside a system prompt violates `LLM07:2025` (*System Prompt Leakage*) and fails as soon as a user coaxes the model to repeat or translate it (`Lab L01`).
2. **Keep secrets out of agent environments (`K19`):** If an agent can run shell commands or inspect `.env`, it can leak environment variables. Inject credentials strictly at the **tool proxy / broker** boundary (`Lab L20`).
3. **Prefer short-lived scoped tokens over static keys (`K20`):** Long-lived static credentials turned routine incidents into wide compromises — `38 TB` exposed via an Azure SAS token valid until **2051** (Wiz / Microsoft AI research, Sep 2023), `60+` fine-tuned private LLMs exposed by a leaked xAI developer key for ~2 months (Krebs, May 2025), and `1.5M` API tokens exposed in Moltbook's public Supabase database (Wiz, Feb 2026).
4. **Separate tenants and rotate fast:** Enforce secret scanning in pre-commit + CI, and automate immediate rotation + node rebuilds upon suspected exposure.
5. **Hardware-back high-value signing and workstation keys:** Bind release signing, SSH (`FIDO2` `sk-ed25519` keys), and KMS root/envelope keys to **HSMs, TPMs, Secure Enclaves, or hardware security keys** so even local filesystem reads or compromised containers cannot extract raw private key material (`B06`, `S02`).

## 🤖 Why it matters for AI

- **Why MCP static secrets hurt twice:** When Cursor + Supabase MCP ran with a static `service_role` admin key (`B04`), one prompt injection bypassed every row-level policy and read private integration tokens directly.
- **Why signing unlocks TOCTOU defenses (`F11`):** Without cryptographic hashes (`SHA-256`) and publisher signatures pinned before runtime, neither tool definitions (`K16`) nor open-weight artifacts (`K25`) can be verified at execution time.
- **Post-quantum horizon (`F23`):** Classical asymmetric key exchange and signatures (`RSA`, `ECDSA`, `ECDH`) face future quantum breaks and active *Harvest Now, Decrypt Later* capture — see [F23 · Post-quantum cryptography & AI](F23-post-quantum-cryptography.md) for hybrid TLS (`RFC 10024`), `ML-KEM`/`ML-DSA`, and `2030`/`2035` migration timelines.

## Common misconceptions

- **Misconception:** "We encrypted secrets at rest inside `.env` on disk / Vault, so our agent is safe." **Correction:** Encryption at rest protects stolen hard drives; once your runtime injects the decrypted secret into `os.environ` or an LLM system prompt, any prompt injection or shell tool can read it in plaintext (`Lab L20`).
- **Misconception:** "Base64-encoding or obfuscating a system prompt hides internal API tokens from attackers." **Correction:** Encoding adds zero cryptographic security; modern LLMs fluently decode, reverse, or spell out prompt text on request (`Lab L01`).

## ✅ Check yourself

<details><summary>Question 1: Why does putting an API key or coupon code inside an LLM system prompt violate cryptography & secrets principles?</summary>

System prompts sit in the exact same text context (`T01`) that feeds responses back to the user (`LLM07:2025`), offering no confidentiality boundary. Secrets belong on server-side endpoints or inside external tool brokers (`K19`, `Lab L01`).

</details>

<details><summary>Question 2: How does hashing differ from digital signing when securing an MCP tool catalog or model file?</summary>

A bare SHA-256 hash detects accidental corruption or mutation **if** you obtained the expected hash safely, whereas a **digital signature** (verified against a trusted publisher's public key, e.g. Sigstore) also proves *who* published it and stops an intermediary from swapping both file and hash.

</details>

<details><summary>Question 3: What real-world consequence follows from issuing multi-decade SAS tokens or static superuser API keys to AI projects?</summary>

A single accidental repo commit, log leak, or prompt injection gives attackers durable administrative access (for example, Microsoft AI researchers' Azure SAS token valid until 2051 or Supabase `service_role` keys in `B04`), whereas short-lived, audience-scoped credentials (`K20`) expire quickly and bound blast radius.

</details>

## Further reading

- [F23 · Post-quantum cryptography & AI](F23-post-quantum-cryptography.md)
- [Wiz (Sep 2023), *38 Terabytes of Private Data Accidentally Exposed by Microsoft AI Researchers*](https://www.wiz.io/blog/38-terabytes-of-private-data-accidentally-exposed-by-microsoft-ai-researchers)
- [KrebsOnSecurity (May 2025), *xAI Dev Leaks API Key for Private SpaceX, Tesla LLMs*](https://krebsonsecurity.com/2025/05/xai-dev-leaks-api-key-for-private-spacex-tesla-llms/)
- [Wiz (Feb 2026), *Exposed Moltbook Database Reveals Millions of API Keys*](https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys)
- [Lab L01 · Chatbot jailbreak & prompt leak](../labs/L01-jailbreak-prompt-leak/README.md) · [Lab L20 · Secrets in context](../labs/L20-secrets-in-context/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F17 · Information-flow control, made intuitive](F17-information-flow-control.md) · [📚 Part 1](README.md) · [Next: F19 · Software supply-chain security ➡](F19-supply-chain.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
