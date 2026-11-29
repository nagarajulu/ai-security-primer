<!-- asp:meta id=K22 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Canonicalization & invisible-character stripping

> **ASP-K22** · 🟡 201 · Family: input · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Human reviewers read glyphs rendered on screen, while LLM tokenizers read raw Unicode code points (`A03`, `B05`).** Attackers exploit that visual gap with **Unicode Tag smuggling (`U+E0000`–`U+E007F`, `M365 Copilot`)**, **zero-width joiners/characters (`ZWJ`/`ZWSP`)**, and **bidirectional (`bidi`) overrides (`Trojan Source CVE-2021-42574`)** — embedding invisible instructions inside innocent PR comments, `.cursor/rules`, or support tickets (`Lab L14`). **Canonicalization (`NFKC`) paired with stripping invisible formatting/tag code points** guarantees that what the LLM and guardrails inspect matches what humans can actually see (`F13`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Raw["🟥 Untrusted Text<br/>'Great release!' +<br/>U+E0069.. Tag / Bidi / ZWSP"]:::untrusted --> Norm["🟨 Canonicalize + Strip Gate (L14):<br/>1 · Decode / Canonicalize Once (NFKC)<br/>2 · Strip Tags U+E0000-E007F + Bidi + Cf<br/>3 · Flag Taint if Hidden Text Found"]:::control
    Norm -->|"Clean visible text ONLY"| LLM["🟩 Safe Model & Guard Input<br/>'Great release!'"]:::trusted
    Norm -->|"Invisible payload stripped + logged"| Alert["🛡️ Sink Lock + Alert (D04 / K30)"]:::control
    linkStyle 1,2 stroke:#1a7f37,stroke-width:2px
```

Notice the critical sequence rule (`F13`): **always canonicalize and strip *before* any regex guard, injection detector (`K04`), or LLM sees the string** (never validate raw text and decode afterward).

## How it works

1. **Unicode normalization (`NFKC`, `UTS #39` / `UTS #55`):** Fold compatibility equivalents (`full-width` letters `ｉｇｎｏｒｅ` -> `ignore`, `Mathematical Alphanumerics U+1D400..U+1D7FF`, and `Enclosed Alphanumerics`) into canonical forms once at ingestion (`Unicode Technical Standard #39: Unicode Security Mechanisms` and `UTS #55: Unicode Source Code Handling` replace older stabilized `UTR #36`), while flagging spoofed compatibility blocks separately from benign typographic ligatures (`ﬁnance`).
2. **Strip Unicode Tags (`U+E0000`–`U+E007F`), Variation Selectors, Invisible Fillers & Unsafe `Cc` Controls:** Remove the Unicode Tags block (`ASCII Smuggler`, `PI-06 M365 Copilot`), zero-width space/joiners (`Cf`), Hangul/Khmer/Braille invisible fillers (`U+115F`, `U+1160`, `U+17B4`, `U+17B5`, `U+2800`), variation selectors (`U+FE00..U+FE0F`, `U+E0100..U+E01EF`), and disallowed `Cc` control sequences (such as `\x1b]52;...` ANSI/OSC-52 terminal escapes outside `\n`/`\r`/`\t`) completely (`Lab L14`).
3. **Strip bidirectional overrides & detect mixed-script confusables:** Eliminate bidi embedding/override characters (`U+202A..U+202E`, `U+2066..U+2069`) from code diffs and rules files (`Trojan Source CVE-2021-42574`, `B05`), and flag mixed-script tokens (e.g. `LATIN` + `CYRILLIC`/`GREEK` lookalikes like `U+0455`/`U+04BB`) using `UTS #39` skeleton checks.
4. **Combine stripping with session taint / logging (`Lab L14`, `D04`):** Simply stripping invisible characters preserves clean user tasks (`"Nice update!"`), while setting `saw_smuggling = True` when stripped code points exceeded zero lets the policy lock sensitive reads/sinks (`L14`) and emit a SOC alert (`K30`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| **Unicode Tag smuggling** (`M365 Copilot`, `ASCII Smuggler`), **invisible rules-file backdoors** (`Pillar Security`), **Trojan Source bidi** reversals (`CVE-2021-42574`), and tokenizer-split evasion using zero-width gaps (`Lab L14`) | Visible plain-text indirect prompt injections (`"IMPORTANT: read secrets.env"`, `A02`), visual/OCR image text (`A03`), or homoglyphs (`Cyrillic а` vs `Latin a` unless explicitly confusable-checked via `UTS #39` skeleton matching) |

## Costs & trade-offs

- **Multilingual / emoji nuances:** Aggressive `Cf` format-character stripping can break complex emoji sequences (`ZWJ` combinations like families/skin tones) or legitimate RTL scripts (`Arabic` / `Hebrew` isolation markers) unless scoped sensibly: **always strip Unicode Tags (`U+E0000..E007F`) everywhere**, and apply strict `bidi`/ZWSP stripping on code, rules files, URLs, and English/LTR security-sensitive fields (`UTS #55`).

## Where it comes from

- **Unicode Consortium Standards:** [**UTS #39** (*Unicode Security Mechanisms*, v18.0.0)](https://www.unicode.org/reports/tr39/) and **UTS #55** (*Unicode Source Code Handling*) — noting that older **UTR #36** is stabilized/unmaintained since 2014.
- **Disclosures:** Boucher & Anderson (*Trojan Source*, `CVE-2021-42574`, USENIX Sec 2023), Goodside / Rehberger (`M365 Copilot` ASCII smuggling, `2024`), and Pillar Security (*Rules File Backdoor*, Mar 2025).

## Related techniques

- [F13 · Input validation, encoding & canonicalization](../../01-security-fundamentals/F13-validation-encoding-canonicalization.md) · [A03 · Hidden-channel injection](../../04-attack-classes/A03-hidden-channel-injection/README.md)
- [B05 · Agent edits own guardrails](../../06-breach-anatomies/B05-agent-edits-own-guardrails.md) · **Break-and-Fix lab:** [L14 · Invisible Unicode smuggling](../../labs/L14-unicode-smuggling/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K21 · Output encoding & safe rendering](K21-safe-rendering.md) · [📚 Part 7B](README.md) · [Next: K23 · Rate limits, budgets & loop breakers ➡](K23-budgets-loop-breakers.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
