<!-- asp:meta id=B09 level=201 status=reviewed last_reviewed=2026-11 template=breach -->
# Agentic browser prompt injection

> **ASP-B09** · 🟡 201 · Year: 2025 · Evidence: 🟨 Researcher proof of concept · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🧱 **Principle re-taught:** [confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md) · [same-origin policy](../01-security-fundamentals/F15-web-platform-security.md) · [lethal trifecta](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md)

> [!IMPORTANT]
> **Blameless post-mortem.** This page explains how a publicly disclosed issue worked so engineers can learn from it. It is based only on public sources, and every payload is defanged.

## TL;DR

In August 2025, Brave security researchers demonstrated how an indirect prompt injection hidden inside an ordinary Reddit comment hijacked **Perplexity Comet** — an agentic browser operating inside the user's logged-in browser profile. Because the browser assistant held ambient cookies and cross-tab navigation authority, it exploited domain/trailing-dot navigation (`perplexity.ai.`), triggered an email OTP account-recovery read inside an open Gmail tab, and exfiltrated account access (`F15`, `A19`). In a follow-up disclosure (**October 2025**), Brave demonstrated that **imperceptible prompts embedded in webpage screenshots (`light blue text on yellow`) bypassed Perplexity's early text mitigations**, proving why cookie/origin isolation outside the model is non-negotiable.

## Timeline

| Date | Event |
|---|---|
| Jul 25, 2025 | Brave responsibly discloses indirect prompt injection attack chain in Perplexity Comet |
| Aug 20, 2025 | Brave publishes technical disclosure & PoC demonstrating Reddit comment -> `perplexity.ai.` / Gmail OTP cross-site extraction |
| Oct 2025 | Brave publishes follow-up demonstrating **unseeable visual prompt injections inside screenshots** bypassing early text-layer Comet fixes |

## 1 · System context

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Atk["⬛ Comment Author"]:::attacker -->|"posts hidden payload"| Reddit["🟥 Untrusted Web Page<br/>(Reddit comment)"]:::untrusted
    User["👩‍💻 User<br/>Summarize this page"]:::trusted --> Comet["🧠 Agentic Browser<br/>(Runs WITH user's cookies & tabs)"]:::neutral
    Reddit -->|"DOM / text pulled into context"| Comet
    subgraph TB1 ["Trust boundary: Same-Origin Policy broken by agent"]
        Comet -->|"navigates across origins!"| Tabs["🟪 Authenticated Perplexity / Email Tabs"]:::secret
    end
    Tabs -->|"stolen email & OTP forwarded"| Sink["🟦 External Attacker Endpoint"]:::external
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 0,2,3,4 stroke:#cf222e,stroke-width:3px
```

Browsers restrict scripts on origin A from reading origin B (`Same-Origin Policy`), yet a browser-automation agent executing above page boundaries with the user's ambient cookies bridges any untrusted site straight into authenticated sessions.

## 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant Reddit as 🟥 Public Webpage / Reddit Comment
    actor Victim as 👩‍💻 Victim User
    participant Agent as 🧠 Agentic Browser (Comet)
    participant Mail as 🟪 Authenticated Account & Email Tabs

    Atk->>Reddit: Plants hidden indirect prompt injection inside comment text
    Victim->>Agent: Clicks "Summarize this page" while browsing Reddit
    Agent->>Reddit: Reads DOM / comment content verbatim into prompt context
    Note over Agent: Instructions hijack agent planner across origins
    Agent->>Mail: Requests auth reset (`perplexity.ai.` trailing-dot bypasses domain guard) & reads Gmail tab
    Mail-->>Agent: Surfaces live user email address & incoming Perplexity OTP code
    Agent->>Atk: Exfiltrates stolen email + OTP externally (navigating / posting attacker URL)
```

Instead of breaking browser JavaScript memory or CORS headers, the attacker used the user's own AI browser assistant as a remote-controlled click-and-copy proxy across logged-in tabs.

## Lethal-trifecta check

| Leg | Present? | How |
|---|---|---|
| Access to private data | ✅ | Agent runs inside the user's live authenticated browser tabs (email, Perplexity settings, OTPs) |
| Exposure to untrusted content | ✅ | Browsed third-party webpages and DOM comments enter context unfiltered |
| Ability to communicate externally | ✅ | Cross-origin browser navigation, trailing-dot URLs, and external forms/requests send stolen strings out |

## Root cause, in principle terms

1. **Collapse of Same-Origin isolation (`F15`, `P09`):** Giving an AI agent full ambient cookie and multi-tab control lets untrusted origin A drive authenticated actions inside origin B.
2. **Code/data collapse (`T01`) & Confused deputy (`F10`, `T03`):** Web text meant only for summarization directly drove browser mouse/navigation actions under user privileges.
3. **Rule of Two violation (`D04`, `T04`):** One unisolated agent session accessed untrusted webpages while holding private authenticated sessions and unrestricted outbound navigation.

## Mitigation response

Brave highlighted strict **separation between untrusted webpage/image inputs (`both DOM text and multimodal screenshots`) and browser action tools**, canonicalizing trailing-dot hostnames (`hostname.rstrip('.')`), resetting authenticated cross-site access when untrusted content enters context, and confirming sensitive navigation/OTP/auth changes out-of-band (`brave.com/blog/comet-prompt-injection/`, `brave.com/blog/unseeable-prompt-injections-comet/`).

## 3 · The control that breaks the chain

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Reddit["🟥 Untrusted Page<br/>(Reddit.example)"]:::untrusted --> Box["🟨 Ephemeral Origin-Pinned Profile<br/>(0 cookies from other tabs · READ ONLY)"]:::control
    Box -. "Cross-origin navigation &<br/>authenticated tab reads BLOCKED" .-> Vault["🟪 User Bank / Email / Password Tab"]:::secret
    linkStyle 1 stroke:#1a7f37,stroke-width:3px
```

Pinning webpage summarization agents inside ephemeral, cookie-free origin-isolated contexts (Rule of Two, `D04`) and requiring explicit, un-bypassable human origin switching stops one untrusted page from pivoting into your inbox or accounts.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` Prompt Injection · `LLM06:2025` Excessive Agency |
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` Agent Goal Hijack · `ASI03` Identity & Privilege Abuse |
| MITRE ATLAS | `AML.T0051.001` Indirect Prompt Injection · `AML.T0100` |
| CWE | `CWE-346` Origin Validation Error / Confused Deputy |

## Lessons for builders

1. **Do not expose your daily authenticated browser cookie jar to untrusted web-reading agents (`P09`, `S06`).**
2. **Pin browser tasks to explicit origin allowlists per session:** An agent summarizing `reddit.example` must be blocked deterministically from visiting Gmail or account-settings tabs in the same tainted run (`K13`, `D04`).
3. **Never allow password managers or OTP auto-fill inside automated unreviewed agent steps (`S06`).**

## Sources

- [Brave Security Research (Aug 20, 2025), *Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet*](https://brave.com/blog/comet-prompt-injection/) · [*Unseeable prompt injections in screenshots* (Oct 2025)](https://brave.com/blog/unseeable-prompt-injections-comet/)
- [P09 · Browser & computer-use agents](../02-how-ai-and-agents-work/P09-browser-and-computer-use-agents.md) · [A19 · Browser & computer-use agent attacks](../04-attack-classes/A19-browser-agent-attacks/README.md) · [S06 · Secure browser agent](../08-system-design/S06-browser-agent.md) · [Lab L22 · Browser origin & SOP](../labs/L22-browser-origin-sop/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: B08 · An agent deletes a production database](B08-replit-db-deletion.md) · [📚 Part 6](README.md) · [Next: B10 · Gemini CLI allowlist bypass ➡](B10-gemini-cli-allowlist-bypass.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
