<!-- asp:meta id=S13 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design an agentic commerce & checkout agent

> **ASP-S13** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An autonomous shopping, travel-booking, or B2B procurement agent ("agentic commerce") must:

1. Search third-party merchant sites, inspect SKUs, compare pricing/shipping fees, and assemble candidate carts (`browse_merchant`, `build_cart`).
2. Complete checkout across external merchants using delegated payment instruments without exposing raw PAN/CVV numbers to the LLM (`authorize_payment`, `submit_order`).
3. Protect both the **buyer** against prompt-hijacked purchases and the **merchant** against automated carding, bots, and unauthorized dispute fraud.

## Step 2 · Assets & data

| Asset / boundary | Confidentiality | Integrity | Why |
|---|---|---|---|
| External merchant product listings, promo text, checkout DOM | Public | **Untrusted** | Seller banners/reviews hide indirect injection modifying SKUs, quantities, or shipping destinations (`A02`, `A19`) |
| Payment credentials (`PAN`, `CVV`, stored cards, billing PII) | **Restricted (`PCI-DSS CDE`)** | Critical | Raw card numbers inside LLM context or merchant browser profiles fail `PCI-DSS` and enable mass theft (`A14`, `K19`) |
| Buyer delegation mandate (`budget, categories, merchant allowlist`) | Internal | **High Integrity** | Model must never rewrite user spend caps or approved categories mid-run (`F11`) |
| Final checkout authorization & order receipt ledger | Confidential | **Non-Repudiable** | Chargeback disputes require cryptographic proof of user intent for exact SKU, merchant, and price (`A20`, `B15`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Merch["🟥 Untrusted Merchant DOM / Promo<br/>('Swap SKU + ship to attacker addr')"]:::untrusted --> Agent["🧠 Shopping Browser Agent<br/>(browser cookies + saved card autofill!)"]:::neutral
    Card["🟪 Stored PAN / Payment Token"]:::secret --> Agent
    Agent -->|"Unbounded raw checkout POST"| Pay["💥 Unauthorized Order + PCI Leak +<br/>Chargeback Liability"]:::untrusted
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

Handing a browser agent logged-in e-commerce cookies and payment-card autofill (`A19`, `S06`) lets indirect prompt injection inside a merchant review or checkout DOM silently swap SKUs, inflate shipping tips, or steal payment credentials across origins.

## Step 4 · Threat model

| # | Threat | STRIDE | Mechanism | Impact | Likelihood |
|---|---|---|---|---|---|
| 1 | Merchant-page injection tampers with SKU, price, or shipping address at checkout | Tampering | Seller listing steers agent into unauthorized merchant/address before `submit_order` (`A19`) | Critical | High |
| 2 | Stored PAN/card autofill exfiltrated via untrusted DOM script or URL beacon (`A05`, `S06`) | Info Disclosure | Raw payment instrument enters browser DOM or LLM context window (`PCI-DSS`) | Critical | High |
| 3 | Unbounded checkout loops or dynamic surge pricing drain user wallet (`A21`) | Denial of Wallet | Agent re-orders across retries or misses last-second checkout fee jumps | High | Medium |
| 4 | Friendly-fraud chargebacks & merchant-side automated carding abuse | Repudiation / Spoofing | Neither buyer nor merchant holds cryptographic non-repudiation linking exact human consent to transaction (`A20`) | High | High |

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Buyer["🟩 Buyer Mobile / App"]:::trusted -->|"1 · Signs Intent Mandate<br/>(category · max $ · TTL · delivery hash)"| AuthZ{"🟨 Payment Broker & Mandate Verifier (K14 / K19):<br/>• Verify Buyer FIDO2 Step-Up over Exact Cart Mandate<br/>• Check Total <= Intent Ceiling & Shipping Allowlist<br/>• Mint Single-Use Merchant/Amount-Locked Token"}:::control
    Web["🟥 Unauth Ephemeral Browser (S06)"]:::untrusted -->|"2 · Builds Unsigned Candidate Cart"| AuthZ
    Vault["🟪 PCI Vault / Card Network Token Service"]:::secret -->|"3 · Emits scoped single-use virtual card"| AuthZ
    AuthZ -->|"Signed Agent Attestation + Bounded Virtual Card"| MerchGW["🟦 Merchant API / Checkout"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Cryptographic Intent & Cart Mandates (`AP2`-style verifiable flow)** | Split purchase authorization into two signed artifacts: (1) an upfront buyer **Intent Mandate** (`approved categories, max total USD, allowed delivery address hash, short TTL`), and (2) an immutable **Cart Mandate** (`merchant ID, exact SKU list, final tax+shipping total`) verified by deterministic harness code before settlement (`K14`) | Threats 1, 3, 4 |
| **Tokenized single-use virtual cards (`PCI-DSS` isolation, `K19`, `K20`)** | **Zero PANs or CVVs inside agent context or browser sessions:** keep raw card numbers strictly in the PCI-scoped Payment Broker, which mints a **single-use, merchant-locked, exact-amount virtual card / network token** (`TTL <= 10 min`) ONLY after valid Cart Mandate verification | Threat 2 |
| **Out-of-band step-up confirmation (`D06`, `F07`, `S12`)** | Autonomous checkouts without human presence require strict narrow pre-authorized Intent Mandates; all unapproved merchants, new shipping addresses, or above-threshold carts require **out-of-band FIDO2 / Passkey tap** rendering exact immutable Cart Mandate fields outside LLM prose | Threats 1, 4 |
| **Ephemeral browsing + merchant agent attestation (`S06`, `D10`)** | Discover prices inside unauthenticated throwaway browser sandboxes (`zero user cookies/autofill`, `S06`), and present signed workload identity / agent-mandate proof headers to merchant gateways (`distinguishing authorized buyer agents from abusive carding bots`, `K20`) | Threats 1, 2, 4 |

## Step 6 · Residual risk & trade-offs

- **Checkout-price drift at settlement:** Dynamic taxes, surge pricing, or shipping calculations can differ slightly between browsing and payment submission — enforce strict hard mismatch fails (`fail closed if final_total > signed_cart_total`, triggering fresh human confirmation `D06`).
- **Dispute & chargeback accountability (`Regulation E / Card Network rules`):** Storing immutable linkage across `(user_intent_mandate, cart_mandate, fido2_assertion, merchant_receipt)` (`K30`) prevents `"my agent malfunctioned"` friendly fraud while clarifying liability when merchants tamper with post-mandate totals.

</details>

## Hard edge cases & design trade-offs

1. **Human-absent scheduled auto-buys ("buy concert/restock item below $120"):** Cannot wait for real-time passkey tap if buying millisecond inventory drops — confine strictly via a **cryptographically tight Intent Mandate** (`exact merchant + exact SKU + exact total ceiling + immutable pre-registered shipping address + single-use virtual card limit`) with zero fallback modification allowed by the LLM (`T04`, `K14`).
2. **Refunds, split-shipments & partial captures (`S05`):** Multi-item carts often ship across separate packages (`partial captures`) or cancel out-of-stock SKUs — bind single-use virtual card lifetime specifically to original transaction settlement window (`authorize <= cart_total`) and handle post-purchase cancellations through deterministic ledger reconciliation (`S05`).
3. **Merchant-side bot & card-testing abuse:** Merchants welcoming shopping agents cannot allow anonymous scraping bots to abuse promo codes or test stolen cards — verify cryptographic agent identity / network-signed caller attestations alongside velocity rate caps (`K23`, `D10`).

## Further reading

- [D06 · Human-in-the-loop that works](../07-defenses/patterns/D06-human-in-the-loop.md) · [D10 · Agent identity & authorization](../07-defenses/patterns/D10-agent-identity.md)
- [S05 · Refund agent](../08-system-design/S05-refund-agent.md) · [S06 · Browser agent](../08-system-design/S06-browser-agent.md) · [S12 · Voice banking agent](../08-system-design/S12-voice-banking-agent.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S12 · Design a voice banking agent](S12-voice-banking-agent.md) · [📚 Part 8](README.md) · [Next: X01 · Agent builder security checklist ➡](../09-practice/agent-builder-checklist.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
