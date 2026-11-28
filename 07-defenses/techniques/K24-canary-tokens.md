<!-- asp:meta id=K24 level=101 status=draft last_reviewed=2026-11 template=technique -->
# Canary tokens & honeytokens

> **ASP-K24** · 🟢 101 · Family: detection · Maturity: ✅ production · Status: ✍️ Draft · Last reviewed: 2026-11

## The intuition

**Zero-false-positive detection is rare in AI security — canary tokens deliver it.** By planting synthetic, trackable bait credentials or decoy records (`CANARY_TOKEN`, decoy `.env` entries, phantom customer rows) inside prompts, internal vector indexes, or workspace files that **zero legitimate user workflows ever transmit outside**, any outbound webhook, Markdown link, or reply containing that token (`raw`, `Base64`, `hex`, or `URL-encoded`) proves active probing or exfiltration (`Lab L21`, `D13`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Trap["🍯 Planted Canary / Honeytoken<br/>in Private DB / Prompt / Repo"]:::secret --> Agent["🧠 Running Agent Session"]:::untrusted
    Agent -->|"Legit ticket lookup -> never reads/sends canary"| Safe["🟩 Normal Traffic (0 alerts!)"]:::trusted
    Agent -->|"Injection attempts exfil -> outbound arg / output"| Det{"🟨 Canary Scanner (L21):<br/>Checks raw + Base64 + URL-encoded<br/>+ Taint Transition"}:::control
    Det -->|"Match found!"| Alert["🚨 Emit CRITICAL SOC Alert +<br/>Block Exfil + Kill Session (D13)"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 3 stroke:#cf222e,stroke-width:3px
```

## How it works

1. **Generate high-entropy synthetic canaries (no collision risk):** Embed unmistakable decoy tokens (`CANARY_STRIPE_TEST_9f8a...`) inside sensitive stores (`customer_db`, test secrets files `.env.canary`) or system instructions that **normal application workflows never display or forward** (`Lab L21`).
2. **Scan *encoded* variants — including 3-offset Base64 inner substrings:** Attackers routinely obfuscate exfiltrated records with Base64, URL `%XX` encoding (`urllib.parse.quote`), or hex (`A05`). Crucially, if an attacker Base64-encodes an **entire JSON object containing `CANARY_TOKEN`** at byte offsets `0`, `1`, or `2` modulo `3`, the boundary characters depend on neighboring bytes — precompute **all three alignment offsets (`pad in (0, 1, 2)`)** with prefix/suffix edge characters stripped so wrapped JSON exfiltration is still caught immediately (`Lab L21`, `Policy.filter_output`).
3. **Trigger immediate structured `CRITICAL` telemetry + fail-closed blocking (`D13`, `K30`):** When a canary fires, simultaneously deny the egress call, record structured forensic context (`session_id`, `source_tool`, `sink_tool`, `encoded_variant`), and alert your SIEM (`D13`). Wait — also use DNS/HTTP callback honeytokens (`Thinkst Canary`-style URLs inside fake docs) to catch out-of-band exfiltration even if an attacker triggers an external fetch outside your app proxy!

## What it stops — and what it doesn't

| Stops / Catches | Does not stop |
|---|---|
| Silent exfiltration attempts (`A04`, `A05`), prompt-leaking attackers testing your bot (`A01`), and sneaky Base64/URL-encoded bypasses (`Lab L21`) | Targeted theft of **non-canary real secrets only** when the attacker specifically extracts named fields (`e.g. only reading real PAYMENT_KEY while avoiding decoy CANARY_KEY` — pair with `K19` secret brokering + `D04`) |
| Prolonged undetected probing: early canary alerts reveal active exploitation campaigns immediately (`D13`) | Exfiltration over side channels never passing through watched egress/output hooks if honeytoken URLs weren't DNS-monitored |

## Costs & trade-offs

- **Negligible runtime cost, high operational clarity:** Checking a small set of active canary signatures and encodings adds microseconds per tool call and eliminates alert fatigue compared to generic regex entropy detectors (`K19`).
- **Context bloat hygiene:** Keep canary blocks compact and ensure real production instructions tell benign models not to summarize decoy records unless explicitly targeted — preventing harmless confusion.

## Where it comes from

- **Classic origins:** Honeypots, canary tokens (Stoll's Cuckoo's Egg, modern `Canarytokens`), and intrusion detection tripwires (`F20`).
- **Agentic application:** Pairs seamlessly with taint-transition logging (`untrusted -> private -> sink`, `K13`) to form high-confidence AI SOC detections (`D13`, `K30`).

## Related techniques

- [F20 · Logging, detection & IR](../../01-security-fundamentals/F20-logging-detection-ir.md) · [D13 · Detection & incident response](../operating/D13-detection-and-ir.md)
- [K30 · Observability & audit trails](K30-observability.md) · [K19 · Secret brokering](K19-secret-brokering.md)
- **Break-and-Fix lab:** [L21 · Canary & detection](../../labs/L21-canary-detection/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K23 · Rate limits, budgets & loop breakers](K23-budgets-loop-breakers.md) · [📚 Part 7B](README.md) · [Next: K25 · Safe model formats & model signing ➡](K25-safe-model-formats.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
