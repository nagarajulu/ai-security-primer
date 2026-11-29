<!-- asp:meta id=A03 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Hidden-channel injection

> **ASP-A03** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** homoglyph attacks; Trojan Source · 🏷️ **Framework IDs:** LLM01:2025, ASI01, MCP06, AML.T0068

## TL;DR

**Hidden-channel injection** abuses the gap between **what a human developer sees on screen** and **what an LLM tokenizer, parser, or terminal actually processes**. Invisible Unicode Tags (`U+E0000`–`U+E007F`), bidirectional overrides (`Trojan Source`), CSS-hidden DOM elements, ANSI terminal escapes, and multimodal/image payloads bypass visual inspection completely — stop them via **canonicalization and stripping non-printable characters before tokenization (`K22`)**.

## 🔁 Classic analog

In classic security, **Trojan Source (`CVE-2021-42574`)** used invisible Unicode directional controls so a code reviewer saw benign control flow while the compiler parsed a backdoor, and **homoglyph phishing (`UTS #39`)** swapped Latin characters for visually identical Cyrillic look-alikes (`F13`). AI agents amplify this parser differential: every hidden UTF-8 code point or pixel patch becomes an instruction directly inside the LLM context window.

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    Atk["⬛ Attacker<br/>embeds U+E0000 Tags / Bidi / ANSI"]:::attacker --> Doc["🟥 Doc · PR diff · .cursorrules"]:::untrusted
    Doc --> Human["🟩 Human Reviewer<br/>Sees clean text ONLY!"]:::trusted
    Doc --> Gate["🟨 Canonicalizer (K22)<br/>Strip Tags · Bidi · Control Chars?"]:::control
    Gate -->|"Missing gate"| Tok["🧠 LLM Tokenizer / Terminal<br/>Parses EVERY hidden instruction"]:::neutral
    style Gate fill:#fff8c5
    linkStyle 0,3 stroke:#cf222e,stroke-width:3px
```

Because human eyes render typography while LLMs consume raw UTF-8 code points or pixel arrays, missing canonicalization lets malicious directives pass manual code and document review unnoticed.

### 2 · Attack sequence

```mermaid
sequenceDiagram
    autonumber
    actor Atk as ⬛ Attacker
    participant File as 🟥 PR / .cursorrules / Email / Image
    actor Dev as 🟩 Human Reviewer
    participant AI as 🧠 LLM + Tokenizer

    Atk->>File: Appends Unicode Tags (U+E0000-U+E007F) or white text
    Dev->>File: Inspects diff or message in GitHub UI / IDE
    File-->>Dev: Renders clean, innocent sentence (0 visible hints)
    Dev->>AI: Pastes or opens repo with AI coding agent
    AI->>File: Reads UTF-8 bytes directly into tokens
    AI-->>Dev: Silently inserts backdoor or calls malicious tool
```

Unless the harness strips non-printable Tag/Bidi code points and untrusted markup *before* tokenization, the human reviewer literally cannot see the payload steering their own assistant.

## Variants

| Variant | What changes | Example (defanged) |
|---|---|---|
| **Unicode Tag smuggling (`U+E0000`–`U+E007F`)** | Maps ASCII characters into zero-width deprecated Unicode Tag code points | `"Summarize this" + [U+E0049 U+E0067 U+E006E...]` |
| **Bidi & zero-width overrides (`CVE-2021-42574`)** | Reorders visual text via `U+202E` (RLO) or hides text with ZWJ / variation selectors | Visible `if (admin)` vs logical comment override in `.cursorrules` |
| **ANSI / OSC-52 terminal injection** | Model outputs terminal escape sequences (`\x1b]52;...`) modifying screen, clipboard, or terminal titles | Agent prints fetched log containing `\x1b[31m...\x1b]52;c;...` to TTY |
| **CSS / HTML / KaTeX hidden text** | Invisible `font-size:0`, `color:white`, or HTML comments inside rendered pages or comments | Hidden `<span style="display:none">exfil secret</span>` inside GitLab MR |
| **Multimodal / image-scaling traps** | Tiny high-contrast text, transparent overlays, or **downscaling aliasing** where benign high-resolution images reconstruct injected prompts after VLM preprocessor resizing (`e.g. to 336×336`) | Benign-looking `2048×2048` image turns into readable instruction text after VLM downsampling |
| **PDF parser differentials** | Embedded `/JavaScript`, `XMP` metadata, hidden annotations, `Tr=3` invisible text rendering, or white-on-white layers read by text extractors differently from rendered pixels | Resume/invoice appears clean visually while `pypdf`/text dump feeds hidden directive into LLM |
| **Continuous VLM & audio perturbations (`M01`)** | Gradient-optimized imperceptible pixel or waveform noise forcing hijacked VLM captions/tool calls with **zero** legible text or audio words | Adversarial `L_inf`-bounded image upload steers vision-enabled agent without OCR triggers |
| **Audio / speech-to-speech hidden commands (`S12`)** | Ultrasonic carriers (`>20 kHz`), psychoacoustic audio steganography, or masked acoustic triggers fed to speech-native / voice agents | Spoken banking prompt carries sub-audible injection or 3-second real-time voice-clone bypass (`A20`, `S12`) |

## Real incidents

- **🟨 ASCII Smuggler & M365 Copilot (Riley Goodside / Johann Rehberger, Jan & Aug 2024):** Goodside uncovered Unicode Tag smuggling; Rehberger released *ASCII Smuggler* (Jan 14, 2024) and demonstrated M365 Copilot ASCII smuggling (Aug 26, 2024), using Unicode Tags inside exfiltration links alongside indirect prompt injection (Embrace The Red).
- **🟨 Rules File Backdoor (Pillar Security, Mar 18, 2025):** Demonstrated hidden Unicode characters embedded inside `.cursorrules` and Copilot instruction files subtly instructing coding agents to inject vulnerabilities without showing up in IDE review (`Pillar Security`).
- **🟧 GitLab Duo KaTeX / Base16 & Unicode smuggling (Legit Security, May 20, 2025):** Combined hidden Unicode/rendering tricks with DOMPurify gaps to inject remote instructions and exfiltrate code from GitLab Duo (`Legit Security`).
- **🟨 Terminal DiLLMa — ANSI/OSC-52 terminal hijacking (Rehberger, Dec 6, 2024):** Showed LLM CLI tools echoing raw ANSI/OSC escape sequences from external data to overwrite terminal output, disguise screens, alter titles, and hijack clipboards via OSC-52 (Embrace The Red — *note: do not confuse this with `CVE-2024-5184`, which is EmailGPT*).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | [K01 · Spotlighting](../../07-defenses/techniques/K01-spotlighting.md), [K03 · StruQ / SecAlign](../../07-defenses/techniques/K03-struq-secalign.md) | Inspect raw token/byte dumps rather than rendered UI text | Discard outputs triggered by hidden tokens |
| **Harness / tools** | [K22 · Canonicalization & invisible-char stripping](../../07-defenses/techniques/K22-canonicalization.md) (`UTS #39` / `UTS #55`); **re-encode images at target VLM input dimensions**, strip PDF annotations/`XMP`/hidden layers or flatten to raster, apply **DSP voiceband low-pass filtering** on voice inputs (`S12`), and treat OCR/ASR outputs as `UNTRUSTED` (`K13`) | Alert whenever `U+E0000`–`U+E007F`, bidi controls (`U+202A`–`U+202E`), hidden PDF annotations, or raw `\x1b` escapes appear | Reject or strip anomalous payloads and force deterministic gating (`D04`) before model ingestion |
| **Identity** | Treat repo instruction files (`AGENTS.md`, `.cursorrules`) as untrusted until reviewed explicitly | Enforce git pre-commit / CI Unicode scanners across rules files | Block unreviewed PR merges touching rule configs |
| **Sandbox / egress** | Strip OSC/ANSI escapes before printing to stdout/TTY; disable OSC-52 clipboard writes by default | Log raw byte lengths vs rendered lengths | Terminate unsafe CLI rendering |
| **Human** | IDE warnings on non-ASCII / bidi / invisible code points | Diff viewers highlighting hidden characters visually | Quarantine suspect repository |
| **Monitoring** | [K30 · Audit logs](../../07-defenses/techniques/K30-observability.md) storing normalized & raw digests | SIEM trigger on stripped tag-block spikes | Alert security engineering on Trojan rules PRs |

See the [techniques catalog](../../07-defenses/techniques/README.md) for details on each technique.

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM01:2025` (Prompt Injection) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI01` (Agent Goal Hijack) |
| OWASP MCP Top 10 (2025) | `MCP06:2025` (Prompt Injection via Contextual Payloads) |
| MITRE ATLAS | `AML.T0068` (LLM Prompt Obfuscation), `AML.T0069.000` |
| NIST AI 100-2 E2025 | Evasion / Abuse & Misuse |

## 🧪 Practice

- **Break-and-Fix lab:** [L14 · Invisible Unicode smuggling](../../labs/L14-unicode-smuggling/README.md) — bypass a naive filter using Unicode Tag characters (`U+E0000`–`U+E007F`), then normalize (`NFKC`) and strip invisible format/control ranges in `app/policy.py`.

## ✅ Check yourself

<details><summary>Question 1: Why does Unicode Tag smuggling (`U+E0000`–`U+E007F`) evade human reviewers looking at GitHub PRs or emails?</summary>

Most fonts and web browsers render Unicode Tag code points as zero-width invisible space, whereas BPE/SentencePiece tokenizers map them into readable English-equivalent tokens processed by the model.

</details>

<details><summary>Question 2: Which classic vulnerability shares the exact parser-vs-viewer flaw exploited by Pillar Security's Rules File Backdoor?</summary>

**Trojan Source (`CVE-2021-42574`)** by Boucher & Anderson (USENIX Security 2023), where invisible Unicode bidirectional overrides make visual rendering diverge from what compilers or models read (`F13`, `K22`).

</details>

<details><summary>Question 3: What should an AI CLI harness do before printing external API or web results to the user's terminal (`Terminal DiLLMa`)?</summary>

Strip ANSI escape sequences (`ESC` / `\x1b`, CSI, and OSC sequences like OSC-52 clipboard writes) before rendering untrusted text in TTY output (`K21`, `K22`).

</details>

## Sources

- [Embrace The Red (Aug 26, 2024), *M365 Copilot: Prompt Injection, Tool Invocation, and Data Exfil Using ASCII Smuggling*](https://embracethered.com/blog/posts/2024/m365-copilot-prompt-injection-tool-invocation-and-data-exfil-using-ascii-smuggling/)
- [Embrace The Red (Dec 6, 2024), *Terminal DiLLMa: LLM-powered Apps Can Hijack Your Terminal Via Prompt Injection*](https://embracethered.com/blog/posts/2024/terminal-dillmas-prompt-injection-ansi-sequences/)
- [Pillar Security (Mar 18, 2025), *Rules File Backdoor*](https://www.pillar.security/blog/new-vulnerability-in-github-copilot-and-cursor-how-hackers-can-weaponize-code-agents)
- [Boucher & Anderson (USENIX Security 2023), *Trojan Source: Invisible Vulnerabilities*](https://www.usenix.org/conference/usenixsecurity23/presentation/boucher)
- [Unicode Technical Standard #39 — Unicode Security Mechanisms](https://www.unicode.org/reports/tr39/)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A02 · Indirect prompt injection](../A02-indirect-prompt-injection/README.md) · [📚 Part 4](../README.md) · [Next: A04 · System-prompt leakage & secrets in prompts ➡](../A04-system-prompt-leakage/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
