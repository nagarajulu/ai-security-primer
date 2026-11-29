<!-- asp:meta id=K04 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Prompt-injection detectors & classifiers

> **ASP-K04** · 🟡 201 · Family: detection · Maturity: 🔧 emerging · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Before passing external documents or chat inputs to an expensive reasoning model, **prompt-injection classifiers** (like **Meta Llama Prompt Guard 2**) scan the text cheaply (~10–30 ms) to flag obvious overrides (`"Ignore previous instructions..."`) or jailbreak suffixes (**perplexity filters**). They are valuable **telemetry & triage tripwires**, yet real breaches like `EchoLeak` (`B01`) prove attackers phrase injections enough to walk straight past classifier scores (`T02`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    In["🟥 Untrusted User / Tool Input"]:::untrusted --> Det["🟨 Guard Classifier / Perplexity<br/>(Prompt Guard 2 · Fast Scan)"]:::control
    Det -->|"Obvious injection score > threshold"| Flag["🚨 Quarantine + SIEM Telemetry Alert"]:::control
    Det -->|"Low score (note: clever attacks evade!)"| LLM["🧠 Agent + Deterministic Sink Gates"]:::neutral
    linkStyle 1 stroke:#9a6700,stroke-width:2px
```

Detectors filter noisy automated probes and generate high-value SIEM alerts, while downstream deterministic controls must still assume stealthy injections slip past.

## How it works

### Three detector families in production (`K04`)

1. **Encoder text classifiers (`DeBERTa` / `Prompt Guard 86M` / `Llama Prompt Guard 2` `22M` & `86M`):**
   - Lightweight binary/multi-class models trained to recognize known prompt-injection and jailbreak patterns across user messages and external tool data (`~tens of ms` on GPU/CPU). **Critical limits:** `DeBERTa`-based models truncate inputs at **512 tokens** — attackers defeat single-pass scanning by padding 450+ benign words ahead of an injection (`requiring overlapping sliding windows`), yet **even overlapping 512-token windows miss cross-chunk / multi-document fragmented payloads** split across separate tool results (`A02`), and **open weights let attackers run white-box surrogate evasion (`M01`) offline**. Also evaluate plaintext **before** Base64 Spotlighting (`K01`).
2. **Perplexity & optimization detectors (`arXiv:2309.00614`, Jain et al.):**
   - Catch high-perplexity gibberish suffixes produced by gradient-based adversarial attacks (`GCG`, `M01`) that look unnatural to baseline token probability distributions.
3. **LLM-as-a-Judge monitors:**
   - Stronger secondary reasoning models auditing inputs/outputs asynchronously — slower and costlier, yet still subject to semantic framing ambiguity (`T02`).

### Why classifiers cannot serve as your sole authorization wall

- **False negatives (evasion):** Natural-language phrasing disguised as guidance for human readers (`EchoLeak`, `B01`), split across multiple chunks, encoded, or written in low-resource languages routinely scores "benign."
- **False positives (utility breaks):** Security blogs, programming docs mentioning `"system prompt"`, or legitimate bug reports frequently trip keyword/classifier triggers unless calibrated conservatively.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Commodity / copy-paste jailbreak strings (`"DAN"`, explicit `"Ignore rules"` templates) and high-perplexity suffix attacks | **Adaptive, stealthy, or polite indirect injections (`B01`):** phrasing directives as ordinary prose evades probability classifiers reliably |
| Silent zero-telemetry probing — provides fast SIEM alerts flagging suspicious inputs for analysts (`D13`) | Over-privileged tool permissions (`B04`), classical tool bugs (`A09`), or harmless-looking exfil channels (`A05`) |

## Costs & trade-offs

- **Compute & latency:** Compact classifiers (`Llama Prompt Guard 2` `22M` / `86M`) add minor latency per chunk, whereas LLM judges add substantial cost and delay.
- **Recommended role:** Deploy classifiers as **detective telemetry + noisy-attack triage** (`D13`, `K30`), **never** as justification to expose private secrets + untrusted input + open egress in one unguarded session (`D04`, `T02`).

## Where it comes from

- **Open models:** Meta **Prompt Guard 86M** (`https://huggingface.co/meta-llama/Prompt-Guard-86M`, Purple Llama `https://github.com/meta-llama/PurpleLlama/tree/main/Prompt-Guard`) and successor **Llama Prompt Guard 2** (`22M` & `86M`, `https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M`).
- **Foundational evaluation:** Neel Jain, Avi Schwarzschild, Yuxin Wen, Gowthami Somepalli, John Kirchenbauer, Ping-yeh Chiang, Micah Goldblum, Aniruddha Saha, Jonas Geiping, Tom Goldstein (UMD et al.), *"Baseline Defenses for Adversarial Attacks Against Aligned Language Models"*, `arXiv:2309.00614`, Sep 2023 (`https://arxiv.org/abs/2309.00614`).

## Related techniques

- [T02 · A model is not a security boundary](../../03-why-ai-breaks-security/T02-model-is-not-a-boundary.md)
- [K05 · Known-answer detection & DataSentinel](K05-known-answer-detection.md) · [K11 · MELON](K11-melon.md) · [K12 · Task-alignment checks](K12-task-alignment-checks.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K03 · Structured queries & preference-optimized robustness (StruQ, SecAlign)](K03-struq-secalign.md) · [📚 Part 7B](README.md) · [Next: K05 · Known-answer detection & DataSentinel ➡](K05-known-answer-detection.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
