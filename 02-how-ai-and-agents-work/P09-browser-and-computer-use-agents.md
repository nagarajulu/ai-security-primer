<!-- asp:meta id=P09 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# Browser & computer-use agents

> **ASP-P09** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Browser and computer-use agents** see your screen or DOM accessibility tree and synthesize real clicks, keystrokes, and navigation across tabs. Because they operate **inside the user's logged-in browser profile**, an indirect prompt injection read on a hostile webpage immediately gains the ability to click buttons inside your open Gmail, bank, or cloud console — **collapsing the browser's Same-Origin Policy (`F15`)**.

## 🧠 Everyday analogy

Your browser normally builds a brick wall between every open tab (`SOP`): a shady blog cannot peek inside your banking tab. Handing a computer-use agent your keyboard and mouse is like seating a gullible temp worker in front of your unlocked computer who instantly obeys sticky notes glued onto whichever webpage they visit.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Web["🟥 Untrusted webpage<br/>(hidden text or DOM/image prompt)"]:::untrusted -->|"DOM text or screenshot"| Agent["🧠 Vision / DOM Browser Agent"]:::neutral
    Agent -->|"Same-profile mouse & keyboard!<br/>Bypasses browser SOP across origins"| Gate["🟨 Origin Pinning &<br/>Session Isolation?"]:::control
    Gate -->|"Without gate"| Bank["🟪 Open Gmail / Bank / Cloud Tab<br/>(holds user cookies & password autofill)"]:::secret
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

Unlike web JavaScript restricted by Same-Origin Policy, a browser/computer-use agent bridges untrusted external origins directly into authenticated sessions inside the user's browser.

## How it works

### 1 · Two ways agents observe & drive GUIs

| Mode | What enters the LLM context | Hidden-channel risks (`A03`, `A19`) |
|---|---|---|
| **DOM / Accessibility Tree** | Stripped HTML, `aria-label`, hidden `<span>` / CSS `display:none` / white-on-white text | Invisible text hidden from human sight enters the agent's context at 100% fidelity (`B09`) |
| **Pixel Screenshot / Computer Use** | Rendered desktop/browser pixels + coordinate `click(x, y)` / `type()` actions | Subtle text in images, fake OS dialogs, spoofed URL bars, image-scaling artifacts |

### 2 · Why browser agents break web security guarantees

1. **Cross-origin confused deputy (`B09`):** A user visits a Reddit comment containing indirect prompt injection (`Brave`, Perplexity Comet research, Aug 20, 2025). The agent navigates to an authenticated Perplexity account / email OTP flow and exfiltrates data back across domains — ignoring `SOP`, `CORS`, and `CSRF` tokens because it sends real top-level navigations with your real cookies!
2. **Ambient cookie & password-manager access (`S06`):** Running an agent inside your daily browser profile exposes every saved session cookie, OAuth SSO session, and browser password autofill simultaneously.
3. **Ephemeral vs. persistent profiles:** Giving the agent an **isolated, unauthenticated browser container** (no personal cookies, single-origin pinning for authenticated tasks, human step-up before form submit/OTP/autofill) limits damage (`D04`, `S06`).

## 🔁 Classic analog · CSRF & clickjacking without browser protections

Classic **CSRF (`F15`)** forced a victim's browser to make blind cross-origin requests; browsers mitigated it with `SameSite` cookies, anti-CSRF tokens, and SOP preventing cross-origin reads. A computer-use agent **reads the target tab visually**, copies dynamic CSRF tokens out of forms, clicks `"Authorize OAuth App"`, and reads back private responses — turning passive CSRF into **interactive cross-origin control** (`A19`).

## Common misconceptions

- **Misconception:** "Visual screenshot agents are safe from HTML prompt injection because they don't parse hidden `<div>` attributes." **Correction:** Any small or low-contrast text rendered inside an image, comment box, or PDF screenshot is read natively by multimodal vision-language models.
- **Misconception:** "Closing tabs or logging out afterward undoes exposure." **Correction:** While active in your daily browser profile, an injection takes milliseconds to forward password resets, steal session artifacts, or click `Authorize` on attacker OAuth apps (`B09`, `S06`).

## ✅ Check yourself

<details><summary>Question 1: How does an agentic browser bypass the web browser's Same-Origin Policy (`F15`)?</summary>

SOP restricts scripts *inside* origin A from reading DOM/responses of origin B. A browser agent runs *above* web origins with OS/extension browser privileges, allowing instructions encountered on untrusted origin A to drive clicks, reads, and typing inside authenticated origin B (`B09`, `A19`).

</details>

<details><summary>Question 2: What did Brave's August 2025 Perplexity Comet research demonstrate?</summary>

Hidden instructions inside ordinary web content (such as a Reddit comment) hijacked the Comet browser assistant into traversing the user's authenticated account/email OTP flows and leaking private information across sites.

</details>

<details><summary>Question 3: Name two structural controls required when deploying a browser agent (`S06`).</summary>

1) Run browser tasks in **ephemeral, cookie-less profiles** separated from the user's daily logins & password manager, and 2) Enforce **origin allowlists + content-bound human approval** before interacting with authenticated portals, OAuth consent screens, or payments.

</details>

## Further reading

- [Brave (Aug 20, 2025), *Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet*](https://brave.com/blog/comet-prompt-injection/)
- [A19 · Browser & computer-use agent attacks](../04-attack-classes/A19-browser-agent-attacks/README.md) · [B09 · Agentic browser prompt injection](../06-breach-anatomies/B09-agentic-browser-injection.md)
- [S06 · Design a browser agent with password-manager access](../08-system-design/S06-browser-agent.md) · [Lab L22 · Browser origin & SOP](../labs/L22-browser-origin-sop/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P08 · Multi-agent systems & agent-to-agent protocols](P08-multi-agent-and-a2a.md) · [📚 Part 2](README.md) · [Next: P10 · Coding agents & AI in the SDLC ➡](P10-coding-agents-and-sdlc.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
