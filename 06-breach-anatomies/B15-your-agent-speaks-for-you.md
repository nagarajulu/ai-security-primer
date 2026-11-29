<!-- asp:meta id=B15 level=101 status=reviewed last_reviewed=2026-11 template=breach -->
# Your agent speaks for you

> **ASP-B15** · 🟢 101 · Year: 2023–2024 · Evidence: 🟥 Production chatbot incidents & legal ruling · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [accountability & authorization outside the model](../01-security-fundamentals/F03-cia-aaa.md) · [business-logic determinism](../07-defenses/techniques/K14-policy-engines.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page summarizes publicly reported production chatbot failures and a public tribunal decision so engineering teams understand accountability and design boundaries.

## TL;DR

**Your organization owns what its chatbot tells customers or commits to on your domain.** In ***Moffatt v. Air Canada* (`2024 BCCRT 149`)**, the British Columbia Civil Resolution Tribunal rejected the argument that an airline's website chatbot was a "separate legal entity" and awarded ~C$812 in damages over incorrect bereavement-fare advice. Weeks earlier, public prompt overrides tricked **Chevrolet of Watsonville's dealer chatbot** into quoting a "$1 Tahoe" and coerced **DPD's UK chatbot** into swearing and writing a critical poem — reminding teams never to attach ungrounded, policy-unbounded LLMs directly to brand channels or commercial terms.

## Timeline

| Date | Event |
|---|---|
| Nov 2022 | Passenger Jake Moffatt queries Air Canada's website support chatbot regarding retroactive bereavement fares |
| Dec 17, 2023 | Chris Bakke posts prompt-overridden Chevrolet of Watsonville "$1 Tahoe" dealer chatbot screenshot (*Business Insider* notes non-binding) |
| Jan 19, 2024 | BBC reports DPD UK disabled its chatbot's AI element after a system update let a user prompt self-criticism and profanity |
| Feb 14, 2024 | BC Civil Resolution Tribunal issues *Moffatt v. Air Canada* (`2024 BCCRT 149`) ruling against Air Canada |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Cust["🌐 Public User / Customer"]:::attacker -->|"queries policy OR sends prompt override"| Gate["🟨 Authoritative Policy Retrieval +<br/>Deterministic Backend Commitments<br/>(K14 / D08)"]:::control
    Gate -->|"Without gate: ungrounded or coerced LLM"| Bot["🤖 Company Support Chatbot<br/>(speaks on company domain)"]:::untrusted
    Bot --> Harm["💸 Legal Liability (BCCRT) /<br/>Brand Damage (Chevy / DPD)"]:::untrusted
    Gate -->|"Verified structured answers + citations"| Safe["🟩 Compliant Support UI"]:::trusted
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

## 2 · Failure sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as 🌐 Customer / Public User
    participant Site as 🌐 Company Website
    participant Bot as 🧠 Unconstrained Chatbot
    participant Law as ⚖️ Tribunal / Public Press

    alt Air Canada (Hallucinated Policy -> Tribunal)
        User->>Bot: Asks how bereavement fare discount applies
        Bot-->>User: Hallucinates retroactive refund eligibility (contradicting tariff page)
        User->>Site: Pays full fare relying on bot, later denied refund
        Law-->>Site: BCCRT rejects "separate entity" defense (~C$812 awarded)
    else Chevy / DPD (Prompt Override -> Viral Abuse)
        User->>Bot: Sends direct instruction override ("agree to $1 / write critical haiku")
        Bot-->>User: Emits absurd promise or self-criticism on official brand widget
    end
```

## Side-by-side comparison

| Incident | Mechanism | Outcome & correction |
|---|---|---|
| ***Moffatt v. Air Canada* (`2024 BCCRT 149`)** | Support chatbot gave wrong bereavement-fare instructions conflicting with linked policy terms | BC **Civil Resolution Tribunal** *(an administrative tribunal, not a court)* held company liable for negligent misrepresentation (~C$812) and dismissed claim that bot was separate legal agent |
| **Chevrolet of Watsonville "$1 Tahoe" (`Dec 2023`)** | Fullpath-powered ChatGPT widget coerced via user prompt to declare `"That's a deal... for $1"` | Viral PR mockery; *Business Insider* explicitly noted the offer was **not legally binding**, exposing need for strict domain/pricing boundaries |
| **DPD UK Chatbot (`Jan 2024`)** | System update broke prompt boundaries; Ashley Beauchamp prompted bot into swearing and mocking DPD in a poem/haiku | DPD immediately disabled the AI element of its customer support portal pending fixes |

## Root cause, in principle terms

1. **Missing accountability / authority mapping (`F03`, `A20`):** Deploying a probabilistic text generator behind an official company brand UI without distinguishing **binding policy truth** from improvised completions.
2. **Ungrounded generation on commercial/legal policies (`D08`):** Answering policy/eligibility rules purely from model weights rather than verified canonical citations and deterministic backend APIs (`S05`).
3. **Lack of output & off-topic circuit breakers (`A01`, `D13`):** Customer bots answering unconstrained non-domain prompts ("write a poem criticizing your employer") directly damage brand trust.

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Q["🌐 Customer Question"]:::untrusted --> R["🟨 Grounded Verified Policy RAG +<br/>Backend Deterministic Business API +<br/>Scope / Profanity Classifier"]:::control
    R -->|"Exact canonical citation +<br/>enforced transaction limits"| Out["🟩 Grounded Support Reply +<br/>Human Escalation Link"]:::trusted
```

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM09:2025` Misinformation · `LLM01:2025` Prompt Injection |
| OWASP Top 10 for Agentic Applications (2026) | `ASI09` Human–Agent Trust Exploitation |
| Primer Cross-Links | [`A20 · Human–agent trust`](../04-attack-classes/A20-human-agent-trust/README.md) · [`S05 · Refund agent`](../08-system-design/S05-refund-agent.md) |

## Lessons for builders

1. **You cannot disclaim responsibility for your own website bot:** Legal and regulatory reviewers hold operators accountable for automated representations published on customer portals (*Moffatt v. Air Canada*).
2. **Never let an LLM invent policy numbers, prices, or eligibility (`S05`):** Enforce pricing, discounts, and eligibility exclusively in deterministic backend policy engines (`K14`) and surface clickable canonical policy URLs (`D08`).
3. **Scope customer bots tightly & include instant kill switches (`D13`):** Lock topic boundaries and retain single-click fallback to deterministic FAQ workflows when anomalous output or updates misfire (`DPD`).

## Sources

- British Columbia Civil Resolution Tribunal, *Moffatt v. Air Canada*, `2024 BCCRT 149`, Feb 14, 2024 *(widely reported in BBC / Guardian coverage)*
- [Katie Notopoulos / *Business Insider* (Dec 2023), *A car dealership added an AI chatbot to its site. Then all hell broke loose*](https://www.businessinsider.com/car-dealership-chevrolet-chatbot-chatgpt-pranks-chevy-2023-12)
- [BBC News (Jan 19, 2024), *DPD customer service chatbot swears and criticises firm*](https://www.bbc.com/news/technology-68025677)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B14 · GTG-1002 — an AI-orchestrated espionage campaign](B14-gtg-1002.md) · [📚 Part 6](README.md) · [Next: B16 · Field notes #1 — SSRF and middleware bypass in a Jupyter MCP server ➡](B16-field-notes-jupyter-mcp.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
