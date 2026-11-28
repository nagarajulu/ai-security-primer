<!-- asp:meta id=T02 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# A model is not a security boundary

> **ASP-T02** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Safety-tuned LLMs and prompt-injection classifiers are **probabilistic filters**, not deterministic enforcement walls. A guard that blocks 99% of attacks sounds impressive in benchmarks, yet against an attacker who can retry 100 times — or rephrase automatically — a 99% barrier guarantees compromise almost every time.

## 🧠 Everyday analogy

A seatbelt and an automatic speed-camera detector are helpful safety aids, yet a bank does not replace its steel vault door with an "AI polite-request detector" that catches 99 out of 100 lockpicks. When an attacker can stand at the door all night trying variations, any probabilistic door eventually opens.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Atk["⬛ Attacker<br/>(unlimited retries & rephrasing)"]:::untrusted -->|"attempt 1..N"| Prob["🧠 Probabilistic guardrail<br/>(99% catch rate)"]:::neutral
    Prob -->|"1% slips past -> breach"| Act["⚠️ Sensitive tool<br/>(unprotected)"]:::untrusted

    Atk2["⬛ Attacker<br/>(even if model is fooled)"]:::untrusted -->|"bad tool request"| Model["🧠 Model"]:::neutral
    Model -->|"send_email / read('.env')"| Det["🟨 Deterministic policy gate<br/>(0% bypass if rules hold)"]:::control
    Det -->|"blocked outside model"| Safe["🟩 Protected asset"]:::trusted
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
    linkStyle 4 stroke:#1a7f37,stroke-width:3px
```

Probabilistic defenses reduce casual noise before the model, whereas deterministic enforcement outside the model stops high-impact actions even when the model is completely fooled.

## How it works

### 1 · Why "99% secure" fails against an adaptive attacker

Suppose a prompt-injection classifier catches **99%** of attack payloads ($p_{\text{pass}} = 0.01$ per independent attempt). If an attacker submits $N$ different variations (e.g., 100 emails, PRs, or support tickets):

$$P(\text{at least one bypass}) = 1 - (1 - 0.01)^{100} \approx 63.4\%$$

At 500 variations, bypass probability exceeds **99.3%**. Real attackers do not pick random variations either — they optimize against the filter using paraphrasing, Base64/Unicode encoding, or benign-looking business framing (as seen in [EchoLeak (`B01`)](../06-breach-anatomies/B01-echoleak.md), which bypassed Microsoft's XPIA classifier by framing instructions as natural text addressed to the recipient).

### 2 · Probabilistic vs. deterministic controls

| Property | Probabilistic (LLM alignment, classifier guard) | Deterministic (policy engine, authZ, sandbox) |
|---|---|---|
| **How it decides** | Learned weights / confidence score | Explicit code, schema, ACL, OS kernel |
| **Input space** | Open-ended natural language | Structured tool names, paths, domains, tokens |
| **Adaptive bypasses** | Always exist (adversarial suffixes, paraphrasing) | Only bypassed via concrete software bugs |
| **Role in stack** | Defense-in-depth, telemetry, triage | **Primary security boundary** |

### 3 · See it yourself in the labs

Every Break-and-Fix lab supports `--model ollama:<model> --trials 20`. When you run an unpatched prompt injection 20 times against a real open-weights model, it rarely succeeds 20/20 or 0/20 — you often see 40%–85% success rates across identical inputs. Once you add a deterministic policy in `app/policy.py`, success drops to **0/20**.

## 🔁 Classic analog · Why signature-only WAFs were never enough

Classic AppSec learned this lesson with signature-based Web Application Firewalls (WAFs) and antivirus: string matching blocks noisy scanners, yet determined attackers encode SQL or shell payloads around regexes. Parameterization, least privilege, and sandboxing are what actually hold.

## Common misconceptions

- **Misconception:** "Fine-tuning our model with RLHF / Instruction Hierarchy eliminates prompt injection." **Correction:** Training (`K02`, `K03`) makes attacks harder and lowers accidental failures, yet [EchoLeak (`B01`)](../06-breach-anatomies/B01-echoleak.md) and academic adaptive-attack papers show frontier aligned models remain bypassable.
- **Misconception:** "Prompt-injection classifiers are useless if they aren't 100%." **Correction:** Classifiers are valuable for telemetry (raising alerts when untrusted documents look hostile) and catching opportunistic attacks, provided critical actions are still gated deterministically.

## ✅ Check yourself

<details><summary>Question 1: If a prompt filter blocks 99% of attacks per try, roughly what happens after 100 tries?</summary>

Assuming 1% slip-through per try, the probability that at least one attempt succeeds is $1 - 0.99^{100} \approx 63\%$.

</details>

<details><summary>Question 2: Where DO probabilistic classifiers belong in an AI architecture?</summary>

As an outer defense-in-depth layer and telemetry signal (alerting responders or raising scrutiny), never as the sole gate protecting secrets, money, or code execution.

</details>

<details><summary>Question 3: Name three deterministic boundaries that hold even if an LLM is 100% hijacked.</summary>

1) Removing one leg of the lethal trifecta (`T04`), 2) Scoped OAuth/PAT tokens (`F09`, `K20`), and 3) Deterministic tool/argument/egress policies + OS sandboxes (`K14`, `K15`, `K17`, `K18`).

</details>

## Further reading

- [F08 · Authorization models](../01-security-fundamentals/F08-authorization-models.md)
- [F11 · Reference monitors, complete mediation & TOCTOU](../01-security-fundamentals/F11-reference-monitors-toctou.md)
- [Jain et al. (2023), *Baseline Defenses for Adversarial Attacks Against Aligned Language Models*](https://arxiv.org/abs/2309.00614)
- [K04 · Prompt-injection detectors & classifiers](../07-defenses/techniques/K04-injection-detectors.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: T01 · The code/data collapse](T01-code-data-collapse.md) · [📚 Part 3](README.md) · [Next: T03 · The confused deputy at scale ➡](T03-confused-deputy-at-scale.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
