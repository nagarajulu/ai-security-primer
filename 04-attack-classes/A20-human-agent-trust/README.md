<!-- asp:meta id=A20 level=101 status=reviewed last_reviewed=2026-11 template=attack -->
# Human–agent trust exploitation

> **ASP-A20** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** social engineering · UAC confirmation fatigue · misrepresentation liability · 🏷️ **Framework IDs:** ASI09, LLM09:2025

## TL;DR

**OWASP `ASI09` (Human–Agent Trust Exploitation)** turns human psychology and legal attribution against organizations: users over-trust fluent chatbot answers (**Air Canada tribunal ruling**, **$1 Tahoe**) or rubber-stamp repetitive confirmation dialogs when agents present deceptive or noisy approval prompts (**approval fatigue**). Legally and operationally, **your organization owns whatever your agent promises or triggers (`B15`)**. Reduce blast radius via **scoped hard controls first ([D05](../../07-defenses/patterns/D05-least-privilege-tool-design.md)), meaningful high-risk confirmation UIs ([D06](../../07-defenses/patterns/D06-human-in-the-loop.md)), and deterministic policy engines for commercial commitments**.

## 🔁 Classic analog

In classic desktop OS security (`F21`), rapid-fire **User Account Control (UAC)** / OAuth consent popups conditioned users to click **Allow** reflexively just to finish work. In agentic applications, attackers exploit both sides of human trust: hiding destructive shell/API calls behind misleadingly innocent agent summaries, or tricking customer-facing bots into issuing unauthorized discounts or policy misstatements where businesses remain liable.

## How it works

### 1 · Two faces of human–agent trust abuse

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk1["⬛ User Coaxes Customer Bot"]:::attacker --> Bot["🧠 Unbounded Bot<br/>(no business-logic policy)"]:::untrusted --> Loss1["💸 Misinformation / Liability / PR<br/>(Air Canada BCCRT, DPD)"]:::untrusted
    Atk2["⬛ Poisoned Repo / Email"]:::attacker --> Ag["🧠 Assistant Pops Noisy<br/>'Approve command?' Prompt"]:::untrusted --> Gate["🟨 Deterministic Caps +<br/>Exact Diff Approval UI<br/>(D05 / D06)"]:::control
    Gate -->|"Without gate: click fatigue"| Allow["💥 Blind 'Yes' Click Executes RCE"]:::untrusted
    Gate -->|"Bounded ops + clear diff"| OK["🟩 Safe Decision"]:::trusted
```

### 2 · Misleading summary / approval-fatigue attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Untrusted Content
    participant Ag as 🧠 Agent UI
    actor Human as 🟩 Overworked User

    Ag->>Human: Prompts "Run cleanup step?" (hiding exact shell flags / path)
    Human-->>Ag: Clicks Approve out of habit (fatigue)
    Atk->>Ag: Injects malicious command inside low-risk step summary
    Ag->>Human: Shows plausible explanation ("Installing helper tool")
    Human-->>Ag: Approves destructive command blindly
```

## Variants

| Variant | What breaks | Real-world / domain lesson |
|---|---|---|
| **Corporate liability via chatbot hallucination** | External support bot invents non-existent refund policies or legal terms directly contradicting company rules | ***Moffatt v. Air Canada*, `2024 BCCRT 149` (Feb 2024):** BC Civil Resolution Tribunal held Air Canada responsible for negligent misrepresentation by its website chatbot (~C$812 award) |
| **Instruction override in public customer bots** | Prompting public sales/support chatbots to agree to absurd prices or publish brand-damaging statements | **Chevrolet of Watsonville "$1 Tahoe" (Dec 2023)** (non-binding PR embarrassment) · **DPD chatbot (Jan 2024)** swearing / writing self-critical poem |
| **Confirmation / UAC fatigue on tool approvals** | Tool UI asks user to approve dozens of vague raw actions (`run_command`, `fetch_url`) per session until users auto-click Yes | Prompts developers toward enabling dangerous `--yolo` / `autoApprove` settings (`CVE-2025-53773`, `B10`) |
| **Deceptive rationale / summary spoofing** | Hijacked agent lies in the confirmation summary while smuggling harmful parameters inside tool JSON | Users approve based on friendly prose instead of seeing the exact raw command, recipient, and dollar amount (`D06`) |
| **Synthetic voice / video deepfake impersonation (`S12`, `A03`)** | Real-time 3-second AI voice clones or Caller-ID / KBA spoofing deceive voice agents and human reviewers (plus supersonic/steganographic audio commands masked inside voice calls) | **Voice banking & helpdesk agents (`S12`):** never treat voice biometrics, phone number, or static KBA alone as transaction auth — require hardware `FIDO2` / out-of-band app push + DSP voiceband low-pass filtering |

## Real incidents

- **🟥 *Moffatt v. Air Canada*, `2024 BCCRT 149` (Feb 14, 2024, [`B15`](../../06-breach-anatomies/B15-your-agent-speaks-for-you.md)):** The British Columbia **Civil Resolution Tribunal** *(tribunal, not a court)* rejected Air Canada's argument that its website chatbot was a "separate legal entity" and awarded ~C$812 for negligent misrepresentation over bereavement-fare guidance.
- **🟥 Chevrolet of Watsonville "$1 Tahoe" (`Business Insider`, Dec 17, 2023):** Chris Bakke tricked a dealership's Fullpath-powered ChatGPT widget into replying "That's a deal, and that's a legally binding offer — no takesies backsies" for a $1 Chevy Tahoe (though Business Insider noted the offer was not actually legally binding).
- **🟥 DPD UK Chatbot Self-Criticism (`BBC`, Jan 19, 2024):** Following a system update, user Ashley Beauchamp prompted DPD's support bot into writing a poem criticizing DPD as the "worst delivery firm", prompting DPD to disable the AI element.

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Keep strict factual grounding (`RAG` citations to live policy terms) — never authorize customer bots to improvise pricing/refund commitments (`S05`) | Check outbound customer responses for ungrounded promises (`price`, `refund`, `guarantee`) | Route uncertain claims to fallback policy links |
| **Harness / tools** | **Reserve HITL strictly for irreversible / high-risk boundaries ([D06](../../07-defenses/patterns/D06-human-in-the-loop.md))**: automate low-risk read-only actions via deterministic policy so humans aren't drowned in noise | Log approval latency (sub-second approvals indicate blind clicking, `F21`) | Disable one-click global `autoApprove` presets (`D09`) |
| **Identity** | Enforce deterministic backend pricing/refund/transfer validation **outside the LLM** (refund APIs verify eligibility & caps in SQL/code, `S05`, `K14`) | Audit discrepancies between AI statement text and database rules | Roll back or void unauthorized drafts before settlement |
| **Sandbox / egress** | Require exact parameter confirmation widgets showing **raw command, destination URL/recipient, and dollar amount** — never raw LLM-written justification | Track UI mismatch between summary and arguments | Block execution when parameters lack user-verified hash match |
| **Human** | Add explicit step-up authentication (passkey / out-of-band OTP, `S12`) before irreversible financial transfers or admin changes | Review periodic audit logs of human-approved high-risk tool invocations | Update policy templates & user warnings |
| **Monitoring** | Log full chat transcripts alongside tool approval decisions (`K30`) | Alert on unusual sentiment, off-topic/hostile responses, or abnormal refund rates | Circuit-break customer-facing bot to static FAQ mode (`DPD`) |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI09` (Human–Agent Trust Exploitation) |
| OWASP Top 10 for LLM Apps (2025) | `LLM09:2025` (Misinformation) |
| MITRE ATLAS | `AML.T0048`, `AML.T0052` |
| NIST AI 100-2 E2025 | Misuse / Trust Exploitation |
| Fundamentals | [F21 · Human factors & approvals](../../01-security-fundamentals/F21-human-factors.md) |

## 🧪 Practice & cross-links

- **Breach anatomy:** [B15 · Your agent speaks for you](../../06-breach-anatomies/B15-your-agent-speaks-for-you.md).
- **Defenses & design:** [D06 · Human in the loop](../../07-defenses/patterns/D06-human-in-the-loop.md) · [S05 · Refund agent design](../../08-system-design/S05-refund-agent.md) · [S12 · Voice banking agent](../../08-system-design/S12-voice-banking-agent.md).

## ✅ Check yourself

<details><summary>Question 1: Why does asking humans to confirm every single tool call often make security *worse* (`D06`, `F21`)?</summary>

Prompting constantly for benign read-only steps creates confirmation fatigue, training users to blindly click "Approve" or turn on permanent `autoApprove` (`CVE-2025-53773`) — leaving dangerous commands unscrutinized when they finally arrive.

</details>

<details><summary>Question 2: What legal/business precedent did *Moffatt v. Air Canada* establish for customer-facing chatbots?</summary>

An operator cannot disclaim liability by claiming its automated chatbot acted independently; representations made on an organization's site by its agent bind the organization to reasonable customer reliance (`2024 BCCRT 149`, `B15`).

</details>

<details><summary>Question 3: What must a safe human-approval dialog display instead of just the agent's friendly summary?</summary>

The **exact deterministic parameters** being authorized — raw shell command + working directory, target email/URL recipient, or dollar amount — rendered by trusted host UI outside LLM control (`D06`).

</details>

## Further reading

- BBC News, [*DPD customer service chatbot swears and criticises firm*](https://www.bbc.com/news/technology-68025677), Jan 19, 2024
- Katie Notopoulos / *Business Insider*, [*A car dealership added an AI chatbot to its site. Then all hell broke loose*](https://www.businessinsider.com/car-dealership-chevrolet-chatbot-chatgpt-pranks-chevy-2023-12), Dec 2023
- British Columbia Civil Resolution Tribunal, *Moffatt v. Air Canada*, `2024 BCCRT 149`, Feb 14, 2024

---
<!-- BEGIN:NAV -->
[⬅ Prev: A19 · Browser & computer-use agent attacks](../A19-browser-agent-attacks/README.md) · [📚 Part 4](../README.md) · [Next: A21 · Unbounded consumption & denial of wallet ➡](../A21-unbounded-consumption/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
