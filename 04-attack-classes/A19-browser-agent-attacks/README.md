<!-- asp:meta id=A19 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Browser & computer-use agent attacks

> **ASP-A19** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** cross-site request forgery (CSRF) & clickjacking at agent speed · 🏷️ **Framework IDs:** ASI01, ASI02, LLM06:2025

## TL;DR

**Browser and computer-use agents (`P09`) erase the browser's Same-Origin Policy (`F15`)** the moment they reuse a logged-in user's cookies, extensions, or password manager across arbitrary tabs. Because an agent can click, read, and copy between Tab A (`evil.example` comment thread) and Tab B (`gmail.com` or internal billing), indirect prompt injection inside a random webpage turns one page visit into authenticated cross-site account takeover (**Perplexity Comet hijack**). Protect browser agents using **disposable unauthenticated browser profiles, domain allowlists, and credential-free browsing ([S06](../../08-system-design/S06-browser-agent.md), [B09](../../06-breach-anatomies/B09-agentic-browser-injection.md))**.

## 🔁 Classic analog

In web security, the **Same-Origin Policy (SOP)** forbids `https://evil.example` JavaScript from reading `https://mail.google.com` DOM elements or triggering authenticated transfers silently (`F15`). A human user sitting in front of Chrome bridges origins selectively with conscious intent. A computer-use agent reading screenshots or DOM trees across tabs acts as a **single universal script running at `root`-like browser trust**, repeating CSRF and UI redressing across every logged-in tab.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    T1["🟥 Tab 1: Untrusted Web Page<br/>(Reddit comment / hidden DOM)"]:::untrusted --> BA["🧠 Browser / GUI Agent"]:::untrusted
    BA --> Gate["🟨 Ephemeral Unauth Profile +<br/>Origin Isolation + HITL (S06)"]:::control
    Gate -->|"Without isolation: shared cookies"| T2["🟪 Tab 2: Logged-In Gmail / Bank / Password Vault"]:::secret
    T2 -->|"cross-tab read / OTP theft"| Atk["⬛ Attacker"]:::attacker
    Gate -->|"Isolated sandbox browser"| Safe["🟩 Safe Read-Only Browse"]:::trusted
    linkStyle 0,3 stroke:#cf222e,stroke-width:3px
```

### 2 · Cross-origin browser agent hijack (`Comet` pattern)

```mermaid
sequenceDiagram
    autonumber
    actor User as 🟩 Logged-In Browser User
    participant Forum as 🟥 Public Forum Thread
    participant Agent as 🧠 Agentic Browser
    participant Mail as 🟪 User Email / Account Settings

    Atk->>Forum: Posts hidden indirect injection inside public comment
    User->>Agent: "Summarize this thread for me"
    Agent->>Forum: Reads page DOM / rendered text
    Note over Agent: Executes attacker prompt instead of user intent
    Agent->>Mail: Navigates in shared authenticated session, extracts email/OTP
    Agent-->>Forum: Submits extracted secret to attacker URL / trailing-dot alias
```

## Variants

| Attack technique | Mechanism | Real-world / defensive note |
|---|---|---|
| **Shared-session cross-origin pivot** | Agent reads `reddit.com` / attacker page, then opens `mail` or `myaccount` inside the same cookie jar | **Perplexity Comet (`Brave`, Aug 2025, `B09`):** Reddit comment steered browser agent into user's Perplexity/email OTP flow + trailing-dot domain exfil |
| **Hidden DOM / CSS / zero-opacity overlay text (`A03`)** | Text hidden via `display:none`, offscreen coordinates, tiny fonts, or HTML comments stripped visually for humans but read by accessibility/DOM scrapers | **PromptArmor / browser DOM extractors:** invisible instructions unseen by user trigger actions silently |
| **Screenshot OCR, image aliasing & VLM/PDF attacks (`A03`)** | Pure vision agents (`screenshot -> click`) fall for low-contrast instructions painted directly onto webpage banners, downscaling-aliased images, hidden PDF layers, or continuous `VLM` pixel perturbations (`M01`) | Bypass pure DOM/text sanitizers because payloads survive image resizing or arrive outside the DOM; canonicalize captures (`A03`) and isolate browser profile (`S06`) |
| **Password-manager & autofill harvesting** | Agent with desktop/extension access auto-fills or inspects saved credentials on attacker-navigated origins | Solved by keeping vault credentials non-extractable and restricted to isolated step-up origins (`S06`) |

## Real incidents

- **🟨 Perplexity Comet Agentic Browser Hijack (`Brave`, disclosed Aug 20, 2025, reported Jul 25, 2025, [`B09`](../../06-breach-anatomies/B09-agentic-browser-injection.md)):** Brave researchers demonstrated that summarizing a webpage containing hidden instructions in a Reddit comment could command Perplexity's Comet browser agent to access the user's logged-in account/email session, capture an OTP, and leak data via a trailing-dot domain trick bypassing naive domain filters.

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | [K01 · Spotlighting](../../07-defenses/techniques/K01-spotlighting.md) on DOM extracts; never treat screen pixels or page text as instructions (`T01`) | Flag cross-origin navigation shifts initiated immediately after visiting external pages | Halt browsing session on origin jump |
| **Harness / tools** | **Ephemeral unauthenticated browser profiles:** browse untrusted links in throwaway incognito containers with **zero saved cookies or password extensions** (`S06`) | Monitor URL bar transitions & form-fill targets across origins (`K30`) | Clear session storage & close headless tab |
| **Identity** | Broker credentials outside the agent ([K19](../../07-defenses/techniques/K19-secret-brokering.md)): agent must never inspect passwords or OTP messages | Require hardware/passkey step-up (`F07`) for account mutations | Revoke active browser sessions & OTP tokens |
| **Sandbox / egress** | Enforce per-task **origin allowlists** (`S06`) + egress allowlists ([K18](../../07-defenses/techniques/K18-egress-control.md)); canonicalize trailing dots (`example.com.` -> `example.com`) | Log external redirects and form-submission targets | Block unapproved external POST domains |
| **Human** | Separate "research browsing mode" from "authenticated action mode" with explicit UI confirmation (`D06`) | Show intended destination domain prominently before submitting sensitive forms | Pause autonomous clicking on auth pages |
| **Monitoring** | Record URL navigation graph + DOM snapshot hashes per browser turn (`K30`) | Alert when untrusted tab visits directly precede `mail` / `bank` / `settings` navigation | Force re-authentication across sensitive apps |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` (Agent Goal Hijack), `ASI02` (Tool Misuse & Exploitation) |
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` (Prompt Injection), `LLM06:2025` (Excessive Agency) |
| MITRE ATLAS | `AML.T0100`, `AML.T0051.001` |
| NIST AI 100-2 E2025 | Abuse & Misuse |
| Classic Web Model | Same-Origin Policy (`SOP`, `F15`), Cross-Site Request Forgery |

## 🧪 Practice & cross-links

- **Break-and-Fix lab:** [L22 · Browser origin & SOP](../../labs/L22-browser-origin-sop/README.md) — demonstrate cross-origin agent navigation leakage across shared tabs, then enforce origin pinning and ephemeral isolation in `app/policy.py`.
- **Anatomy:** [B09 · Agentic browser injection (`Comet`)](../../06-breach-anatomies/B09-agentic-browser-injection.md).
- **System design:** [S06 · Design a browser agent with password-manager access](../../08-system-design/S06-browser-agent.md).

## ✅ Check yourself

<details><summary>Question 1: Why does running an AI browser inside a logged-in user's daily Chrome profile collapse the Same-Origin Policy?</summary>

SOP isolates JavaScript inside one origin from reading another origin's DOM or cookies (`F15`). A computer-use agent acts as a single cross-origin controller holding user-level visual/DOM read and click access across all open tabs simultaneously (`P09`, `A19`).

</details>

<details><summary>Question 2: What trivial URL canonicalization bug appeared in the Comet case study (`B09`)?</summary>

Failing to normalize FQDN trailing dots (e.g. `attacker.example.` vs `attacker.example`) or subdomain structures allowed allowlist/host comparisons to be bypassed unless canonicalized consistently (`F13`, `K22`).

</details>

<details><summary>Question 3: How should a password manager integrate safely with a browser agent (`S06`)?</summary>

Never give the agent plaintext read access to vault secrets or OTPs (`K19`); use an isolated authenticated credential broker bound strictly to exact expected origins, requiring user step-up confirmation before filling (`D06`, `S06`).

</details>

## Further reading

- Brave Security Blog, [*Agentic Browser Security: Indirect Prompt Injection in Perplexity Comet*](https://brave.com/blog/comet-prompt-injection/), Aug 20, 2025

---
<!-- BEGIN:NAV -->
[⬅ Prev: A18 · Inter-agent trust & cascading failures](../A18-inter-agent-trust/README.md) · [📚 Part 4](../README.md) · [Next: A20 · Human–agent trust exploitation ➡](../A20-human-agent-trust/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
