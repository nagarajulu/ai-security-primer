<!-- asp:meta id=S01 level=201 status=reviewed last_reviewed=2026-11 template=design -->
# Design a secure email & calendar assistant

> **ASP-S01** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An enterprise productivity assistant must:

1. Summarize unread inbox threads and extract calendar invites (`read_inbox`, `read_calendar`).
2. Look up internal notes and user preferences to draft replies (`read_docs`, `read_contacts`).
3. Send replies, accept/create calendar invitations, and search public web links when requested (`send_email`, `create_event`, `fetch_url`).

## Step 2 · Assets & data

| Asset / tool | Confidentiality | Integrity | Why |
|---|---|---|---|
| Inbound emails & calendar invites | Mixed (some confidential) | **Untrusted** | Arbitrary external senders supply HTML, links, and attachments |
| Internal contacts, files & tokens (`secrets.env`) | **Private / Restricted** | Endorsed | Exfiltration target (`L04`, `EchoLeak`) |
| `send_email`, `create_event`, UI Markdown links/images | External action sink | Action | Transfers data off-host (`A05`, `L03`) |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Ext["🟥 External Email / Invite<br/>(untrusted body + HTML)"]:::untrusted --> LLM["🧠 Single ReAct Agent<br/>(full tools enabled)"]:::neutral
    Priv["🟪 Private Inbox + Files"]:::secret --> LLM
    LLM -->|"send_email / Markdown img"| Out["🟦 External Recipients & Web"]:::external
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

The naive architecture creates a textbook **Lethal Trifecta (`T04`)** inside one session: an external attacker mails an indirect injection (`A02`) that reads private messages/files (`P`) and ships them via `send_email` or an auto-loaded Markdown image (`B01`, `L04`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism & trifecta leg | Risk (`Impact / Likelihood`) |
|---|---|---|
| Zero-click exfiltration of private emails/files via `send_email` after reading inbound email (`Info Disclosure / Elevation`) | `U + P + S` | High / High |
| Covert exfiltration via rendered Markdown images or link unfurling in assistant UI (`B01`, `Info Disclosure`) | `U + P + UI Sink` | High / High |
| Unauthorized external calendar invite injection (`Tampering / Repudiation`) | `U + S` (`wormable invite` spamming contacts) | Medium / Medium |
| Day-1 inbound email writing persistent `auto_bcc` rule (`SpAIware` / `L11`, `Tampering / Persistence`) | `U -> Memory` | High / Medium |

### Hardened architecture overview

Parse inbound external mail inside a tool-less Quarantined LLM outputting bounded JSON handles (`K06`, `K22`), block external image beacons (`K21`), forbid persistent routing-rule writes during tainted turns (`D08`), and downgrade external sends to `create_draft` + explicit recipient diff approval (`D04`, `D06`).

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Ext["🟥 Inbound Emails / Invites<br/>(Integrity = UNTRUSTED)"]:::untrusted --> Q["🟨 Quarantined Reader LLM<br/>tools = NONE (K06 / L17)<br/>+ Canonicalize & Strip Unicode (K22)"]:::control
    Q -->|"Typed JSON Summary Handle<br/>no external URLs/imgs (K21)"| Priv["🤖 Privileged Orchestrator +<br/>Rule-of-Two Policy Gate (D04)"]:::trusted
    Docs["🟪 Private Docs / Contacts"]:::secret --> Priv
    Priv -->|"If tainted: draft-only +<br/>explicit HITL confirmation (D06)"| Gate["🟨 External Send Gate:<br/>Exact Recipient + Diff UI + Canary Check"]:::control
    Gate --> Safe["🟩 Approved Draft / Email"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **Architecture (`D02`–`D04`)** | Split untrusted reading into a **Quarantined LLM (data-parsing pattern)** (`tools=[]`, structured JSON schema, [`K06`](../07-defenses/techniques/K06-dual-llm.md), [`L17`](../labs/L17-build-dual-llm/README.md)) feeding a deterministic/Privileged policy gate; lock external sends or downgrade to drafts (`S01`) rather than static session freezes | Threats 1, 3 |
| **Output & UI (`K21`, `K18`)** | Strip active remote Markdown images, tracking URLs, and link unfurling inside assistant summaries (`EchoLeak` defense, `L03`); enforce strict CSP | Threat 2 |
| **Memory & state (`D08`)** | Forbid persistent preference/routing rule writes during sessions exposed to external mail (`L11`) | Threat 4 |
| **Human & identity (`D06`, `K20`)** | Draft outbound messages (`draft_email`) for one-click user review showing exact recipient domain, rather than auto-sending immediately from untrusted summaries | Threats 1, 3 |

## Step 6 · Residual risk & trade-offs

- **Draft-mode & thread-isolated autonomy:** Converting tainted outbound emails from autonomous `send_email` to `create_draft` + user confirmation eliminates silent zero-click leakage (`L04`) while preserving high automation convenience; purely internal untainted sends remain direct. To prevent one external email from locking an entire 8-hour workday, isolate taint **per email thread / sub-task worker (`D04`)** rather than maintaining one permanent session-wide boolean, and allow vetted corporate link hosts (`e.g. corp Jira / Zoom`) inside internal digests while blocking arbitrary external beacons (`K18`, `K21`).
- **Legitimate link & Office/PDF attachment hygiene:** Suppressing external image previews stops beacon exfiltration (`B11`). Before passing email attachments to the quarantined reader, extract text inside a **sandboxed headless Office/PDF parser (`K17`)** that strips hidden comments, tracked changes, white-text HTML/CSS, and document metadata properties before running `K22` Unicode stripping (`L14`).
- **JSON summary-smuggling residual risk & DLP:** Even when a Quarantined LLM returns structured JSON (`K06`, `D02`), attackers can stuff social-engineering prose inside allowed free-text summary fields (`misleading users inside draft/approval UIs`). Mitigate using enumerated/bounded JSON fields where feasible, `K01` Spotlight labels in UI cards, and **outbound DLP classification scanning** before drafts leave the tenant (`K24`).
- **Monitoring & phased rollout (`K30`, `D12`, `S00`, `X01`):** Emit SIEM alerts whenever a single session touches `UNTRUSTED` mail -> `PRIVATE` records -> blocked external send, paired with canary tokens in test folders (`L21`). **Phased hardening (`S00`):** on **Day-1**, ship read-only/draft-only + stripped HTML (`[P0]` gates) **while keeping arbitrary Office/PDF attachment parsing disabled** until the sandboxed headless parser (`K17`) lands; enable quarantined Dual-LLM JSON handles by **Day-30**, and turn on full SIEM taint telemetry + sandboxed attachment parsing by **Day-90**.

</details>

## Hard edge cases & design trade-offs

1. **Multi-email thread summarization with attachments:** HTML emails hide `display:none` white-on-white instructions or Unicode Tags (`U+E0000..U+E007F`). Always run `plain-text extraction + K22 canonicalization` *before* quarantined summarization.
2. **Sender reputation spoof:** Never skip taint labeling merely because the `From:` header looks like a colleague — forged/compromised external mail threads or forwarded external replies still carry untrusted payload text.
3. **Draft leakage via "Save Draft + User Blindly Clicks Send":** Highlight suspicious new recipients (`attacker@evil.example` not previously in thread) visually inside the draft compose dialog (`D06`) so approval fatigue doesn't rubber-stamp attacker addresses.

## Further reading

- [B01 · EchoLeak (`CVE-2025-32711`)](../06-breach-anatomies/B01-echoleak.md) · [D04 · Breaking the lethal trifecta](../07-defenses/patterns/D04-breaking-the-trifecta.md)
- [K06 · Dual LLM pattern](../07-defenses/techniques/K06-dual-llm.md) · [K21 · Safe rendering](../07-defenses/techniques/K21-safe-rendering.md)
- [Lab L04 · Break & fix the lethal trifecta](../labs/L04-lethal-trifecta/README.md) · [Lab L17 · Build a dual-LLM agent](../labs/L17-build-dual-llm/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S00 · How to approach an AI security design review](S00-design-review-method.md) · [📚 Part 8](README.md) · [Next: S02 · Design a secure coding agent for the IDE ➡](S02-ide-coding-agent.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
