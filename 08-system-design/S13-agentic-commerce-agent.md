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

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| Merchant-page injection tampers with SKU, price, or shipping address (`Tampering`) | Seller listing steers agent into unauthorized merchant/address before `submit_order` (`A19`) | Critical / High |
| Stored PAN/card autofill exfiltrated via DOM script or URL beacon (`Info Disclosure`) | Raw payment instrument enters browser DOM or LLM context window (`PCI-DSS`) | Critical / High |
| Unbounded checkout loops or surge pricing drain wallet (`Denial of Wallet`) | Agent re-orders across retries or misses last-second fee jumps (`A21`) | High / Medium |
| Friendly-fraud chargebacks & merchant carding abuse (`Repudiation / Spoofing`) | Neither party holds cryptographic non-repudiation linking human consent to exact SKU (`A20`) | High / High |

### Hardened architecture overview

Browse in unauthenticated ephemeral sandboxes (`zero cookies/autofill`, `S06`), separate buyer spend bounds (**Intent Mandate**) from exact checkout state (**Cart Mandate**), isolate CDE-scoped raw PANs/virtual cards from non-CDE PSP/network payment tokens (`K19`, `K20`), isolate HTML fallback checkouts inside a non-LLM PCI runner, authenticate to merchants via `RFC 9421` signatures, handle `3DS2`/`SCA` via Delegated Auth or human handoff, and enforce `K23` checkout velocity/loop breakers + `D13` kill switches.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Buyer["🟩 Buyer Mobile / App"]:::trusted -->|"1 · Signs Intent Mandate<br/>Category · Max $ · TTL · Delivery"| AuthZ["🟨 Payment Broker & Verifier<br/>FIDO2 / 3DS2 · K23 Loop Cap"]:::control
    Web["🟥 Unauth Ephemeral Browser"]:::untrusted -->|"2 · Builds Unsigned Cart"| AuthZ
    Vault["🟪 PCI CDE Vault / Network"]:::secret -->|"3 · Mints PSP Token or Hands Off<br/>Virtual PAN to Non-LLM Worker"| AuthZ
    AuthZ -->|"RFC 9421 Sig + PSP Token / Runner"| MerchGW["🟦 Merchant API / Checkout"]:::trusted
```

### Controls by layer (`K14`, `K19`, `K20`, `K23`, `D06`, `S06`, `D10`)

| Layer & Threats | Hardened Control |
|---|---|
| **Signed Intent & Cart Mandates (`Threats 1, 3, 4`)** | Split authorization into an upfront **Intent Mandate** (`categories, max USD, delivery hash, TTL`) and an immutable **Cart Mandate** (`merchant, exact SKU list, final total`) verified outside the LLM before settlement (`K14`). |
| **PSP tokens vs. CDE-isolated virtual PAN runner (`Threat 2`)** | Never pass a 16-digit single-use virtual PAN/CVV (`still PCI-DSS v4.0 CDE-scoped`) through `S06` Playwright DOM snapshots or LLM traces: use **(a) AP2/ACP merchant-tokenized PSP/network tokens** natively, or **(b) HTML fallback checkout** inside a dedicated **non-LLM PCI checkout worker** sealed from DOM inspection (`K19`). |
| **Out-of-band FIDO2 & `3DS2`/`SCA` (`Threats 1, 4`)** | Support EMV **3-D Secure 2.x (`3DS2`) / PSD2 `SCA`** challenges via W3C **Secure Payment Confirmation (`SPC`) / FIDO2 Delegated Auth** exemptions, or deterministically abort/pause to a human out-of-band push rendering exact Cart Mandate totals (`never relay SMS/app OTPs into LLM context`, `D06`). |
| **Checkout budgets, loop breakers & bot attestation (`Threats 3, 4`)** | Enforce **`K23` per-session step caps, max checkout attempts (`<= 1` settled payment per Cart ID idempotency key), and rolling spend/velocity circuit breakers**; authenticate buyer agents to merchant WAFs via federated **`RFC 9421` HTTP Message Signatures + verified directory JWKS / card-network Trusted Agent Protocol** (`not` self-asserted headers, `D10`), plus **EU AI Act `Art. 50`** disclosure (`D16`). |

## Step 6 · Residual risk & trade-offs

- **Checkout-price drift, Reg Z disputes & operational readiness (`ASP-X07`, `D13`):** Fail closed whenever `final_total > signed_cart_total`, forcing fresh human confirmation (`D06`). Under US **Regulation Z** and card-network representment frameworks (**`Visa CE3.0`**), **transmit cryptographic mandate/FIDO2 proofs (`intent_mandate, cart_mandate, fido2_assertion, RFC 9421 signature, telemetry digest`) to the merchant/acquirer at authorization** rather than storing them solely inside the buyer broker. Wire **`D13` Tier-A/C kill switches** (revoking broker payment-token minting & `OBO` families in `<= 15m`) and **`K30` audit logs** (`no raw PANs`), gated by **`ASP-X07` Tier-3 GA LRR (`N >= 100` evals + Privacy/Legal + CISO sign-off)**.

</details>

## Hard edge cases & design trade-offs

1. **Human-absent scheduled auto-buys ("buy concert/restock item below $120"):** Confine strictly to merchants supporting tokenized AP2/SPC pre-delegation or issuer `3DS2` Merchant-Initiated / TRA exemptions under a **tight Intent Mandate** (`exact merchant + exact SKU + exact total ceiling + immutable pre-registered shipping address + single-use cap`). When an issuer still triggers interactive `3DS2`/`SCA`, deterministically pause and push to the buyer's phone rather than letting the agent bypass or scrape OTP challenges (`T04`, `K14`).
2. **Refunds, split-shipments & partial captures (`S05`):** Multi-item carts often ship across separate packages (`partial captures`) or cancel out-of-stock SKUs — bind single-use virtual card lifetime specifically to original transaction settlement window (`authorize <= cart_total`) and handle post-purchase cancellations through deterministic ledger reconciliation (`S05`).
3. **Merchant-side bot & card-testing abuse:** Merchants welcoming shopping agents cannot allow anonymous scraping bots to abuse promo codes or test stolen cards — verify cryptographic agent identity / network-signed caller attestations alongside velocity rate caps (`K23`, `D10`).

## Further reading

- [D06 · Human-in-the-loop that works](../07-defenses/patterns/D06-human-in-the-loop.md) · [D10 · Agent identity & authorization](../07-defenses/patterns/D10-agent-identity.md)
- [S05 · Refund agent](../08-system-design/S05-refund-agent.md) · [S06 · Browser agent](../08-system-design/S06-browser-agent.md) · [S12 · Voice banking agent](../08-system-design/S12-voice-banking-agent.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S12 · Design a voice banking agent](S12-voice-banking-agent.md) · [📚 Part 8](README.md) · [Next: S14 · Design a multi-tenant self-hosted LLM inference & LoRA serving platform ➡](S14-llm-serving-platform.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
