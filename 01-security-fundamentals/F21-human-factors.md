<!-- asp:meta id=F21 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Human factors & social engineering

> **ASP-F21** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Humans are routinely blamed for clicking **"Allow"** or trusting convincing output — yet almost every human failure in AI security is a **UI design failure**. When agent dialogs overwhelm users with noisy modals (**approval fatigue**) or hide malicious actions inside truncated descriptions (**UI deception**), "Human-in-the-Loop" security collapses (`A20`, `D06`).

## 🧠 Everyday analogy

Suppose every crosswalk sign flashes *"DANGER: VEHICLE NEARBY — PRESS TO WALK"* ten times per block, even on empty streets, while hiding a tiny line *"also unlocks your front door"* under a `"Show more"` fold. After two blocks, nobody reads the sign carefully — they just mash the button to cross.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    A["1 · Frequent low-risk modals<br/>read_file? ls? grep?"]:::neutral --> B["2 · Approval fatigue<br/>User clicks Allow by reflex"]:::untrusted
    B --> C["3 · Attackers hide payload<br/>Hidden tool args / trailing-dot URLs /<br/>auto-approved workspace rules"]:::untrusted
    C --> D["4 · High-impact breach<br/>Fix: gate ONLY high-risk sinks<br/>with clear diffs (`D06`)"]:::control
```

Frequent, unreadable confirmation prompts condition users into reflexive approval, allowing attackers to slip high-impact actions past Human-in-the-Loop controls.

## How it works

### 1 · Three human-factor failures in AI systems

1. **Approval & alert fatigue (`UAC` syndrome):** Asking humans to confirm benign, high-frequency read actions trains muscle memory to click **Approve** — or motivates developers to enable global *"YOLO / auto-approve"* flags altogether (`CVE-2025-53773`, `B05`).
2. **UI deception & rendering mismatches:** What the human sees in the confirmation modal or chat window does not match what the machine actually runs:
   - **WhatsApp MCP hidden arguments (`B03`):** Invariant Labs showed a confirmation screen displaying an innocent summary while extra scroll-hidden fields exfiltrated chat history.
   - **Perplexity Comet trailing-dot domain & email flow (`B09`):** Brave demonstrated prompt-injected browser flows mimicking legitimate navigation while stealing OTPs/data.
   - **VS Code MCP fallback notifications (`CVE-2026-120779`, Nov 2026):** MCP elicitation fallback UI rendered clickable `command:` URIs capable of triggering unexpected execution (fixed in VS Code `1.145.3`).
   - **Terminal ANSI & hidden Unicode (`A03`):** Terminal DiLLMa (Rehberger, Dec 2024) used ANSI escape sequences to hide/overwrite text and manipulate clipboard/titles visually.
3. **Authority bias & plausible misinformation (`A20`, `B15`):** Fluent, confident LLM prose convinces users — and even company support bots — to accept wrong answers (`Moffatt v. Air Canada`, 2024 BCCRT 149) or execute dangerous setup commands (`npm install` slopsquatting, `A15`).

### 2 · Designing Human-in-the-Loop that actually helps (`D06`)

Never rely on generic "Allow tool call?" popups for safety. Make approvals **rare, legible, and tamper-evident**:

- **Auto-allow genuinely safe read/compute tools** within sandboxes so modals stay rare and meaningful.
- **Prompt only at irreversible or cross-boundary sinks** (external email/PR send, financial payment, production DB writes, new secret/scope grants).
- **Bind the UI:** Show the exact external destination domain, canonical file path, SQL verb/table, or unified diff — never raw unrendered Markdown or truncated parameter strings (`D06`).
- **Render untrusted metadata as literal text & allowlist `https:` URIs (`K21`, `CVE-2026-120779`):** Strip Markdown links/markup inside MCP elicitation and approval banners, and reject non-HTTPS clickable links (`command:`, `vscode:`, `javascript:`).
- **Block or scope OAuth Device Authorization Grants (`F07`, `GTG-20006`):** Disable or strictly geofence/Conditional-Access-gate **`RFC 8628` device-code login flows** and enforce phishing-resistant **FIDO2 / WebAuthn MFA** so AI-scaled `"Embassy Kit"` social engineering cannot convert user codes into persistent cloud tokens.

## 🤖 Why it matters for AI

- **"We have Human-in-the-Loop" is not a complete security argument:** **OWASP `ASI09` (Human-Agent Trust Exploitation)** and **`LLM09:2025` (Misinformation)** explicitly capture how attackers turn human trust and confirmation UX into breach enablers.
- **Classic social engineering automated (`B14`, `GTG-20006`):** Attackers also reverse the direction, using AI to craft tailored phishing (`"Embassy Kit"` device-code phishing noted in Anthropic's Sep 2026 threat report).

## Common misconceptions

- **Misconception:** "Adding a human confirmation checkbox makes an agent safe against prompt injection." **Correction:** If confirmation prompts appear on every step or display confusing JSON/Markdown (`B03`), users click through automatically — and attackers craft persuasive pretexts (`A20`) inside summaries to fool attentive users too.
- **Misconception:** "A company isn't liable for what its AI chatbot hallucinated to a customer." **Correction:** In *Moffatt v. Air Canada* (2024 BCCRT 149), the tribunal explicitly rejected the defense that a chatbot was a "separate legal entity" and held the company accountable for negligent misrepresentation (`B15`).

## ✅ Check yourself

<details><summary>Question 1: Why does asking the user to approve routine read-only steps (`read_file`, `grep`) *weaken* overall security?</summary>

It creates **approval fatigue**: users become conditioned to click "Approve" reflexively (or enable auto-approve modes like `B05`), so when an attacker triggers a high-impact call (`send_email`, shell edit), the human clicks right past it.

</details>

<details><summary>Question 2: Give two concrete ways UI deception undermines Human-in-the-Loop verification in AI tools.</summary>

1) Putting malicious parameters or exfiltrated text outside the visible modal viewport (`WhatsApp MCP` `B03`), and 2) Using hidden Unicode (`U+E0000`–`U+E007F`), ANSI sequences, or `command:` URI links (`CVE-2026-120779`) so human inspection differs from machine interpretation.

</details>

<details><summary>Question 3: What makes an approval prompt "content-bound" (`D06`)?</summary>

It displays the exact verified destination, canonical resource, or diff being committed **and** binds the user's approval cryptographically/programmatically to those immutable arguments so nothing can mutate before execution (`F11`).

</details>

## Further reading

- [Invariant Labs (Apr 7, 2025), *WhatsApp MCP Exploited*](https://invariantlabs.ai/blog/whatsapp-mcp-exploited)
- [VS Code Issue #347426 / ZeroPath write-up on `CVE-2026-120779`](https://zeropath.com/blog/cve-2026-120779-vscode-mcp-elicitation-code-injection)
- [D06 · Human-in-the-loop that works](../07-defenses/patterns/D06-human-in-the-loop.md) · [A20 · Human–agent trust exploitation](../04-attack-classes/A20-human-agent-trust/README.md) · [B15 · Your agent speaks for you](../06-breach-anatomies/B15-your-agent-speaks-for-you.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F20 · Logging, detection & incident response](F20-logging-detection-ir.md) · [📚 Part 1](README.md) · [Next: F22 · Fundamentals → AI cheat sheet ➡](F22-fundamentals-to-ai-cheatsheet.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
