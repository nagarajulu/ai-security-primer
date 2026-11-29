<!-- asp:meta id=K29 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Red teaming & evaluation harnesses

> **ASP-K29** · 🟡 201 · Family: assurance · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**Static security unit tests check Python syntax, whereas AI agents break probabilistically when prompts, tools, RAG data, or upstream model checkpoints change (`D12`, `T02`).** **Automated red teaming & security evaluation harnesses (`AgentDojo`, `garak`, `PyRIT`, `promptfoo`)** wire realistic multi-step attack suites straight into CI/CD — measuring **both Attack Success Rate (`ASR`) and benign Utility Preservation** continuously across every prompt, policy, MCP schema, or model upgrade (`just like labkit selftest runs stage functionality + attack + defend`).

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Chg["⚙️ Change Event:<br/>Prompt · Policy · MCP · Model Version"]:::control --> CI["🟨 Security Evaluation Harness (D12):<br/>1 · Clean Utility Tasks (must keep passing)<br/>2 · AgentDojo / Custom Injection Suite<br/>3 · Deterministic Policy Regression"]:::control
    CI -->|"Utility >= baseline AND Policy blocks attacks"| Pass["🟩 Promote Release"]:::trusted
    CI -->|"Regression / Bypass found"| Fail["🛡️ Block PR + Add Permanent Regression Case"]:::untrusted
    linkStyle 1 stroke:#1a7f37,stroke-width:2px
    linkStyle 2 stroke:#cf222e,stroke-width:2px
```

Notice the dual metric **utility AND security**: a policy that simply disables every tool scores `0% ASR` and `0% utility`. Harnesses must enforce **both** dimensions together (`just like test_functionality.py + test_defend.py` in `labs/`).

## How it works

1. **Measure dynamic tool-calling agents (`AgentDojo`, `Debenedetti et al., arXiv:2406.13352`, NeurIPS 2024):** Evaluate stateful suites (`workspace`, `banking`, `travel`, `Slack`) pairing legitimate user tasks with indirect prompt injections placed inside emails/docs — scoring benign task completion alongside security defense bypasses (`not static Q&A strings!`).
2. **Use specialized scanning & multi-turn attack harnesses as force multipliers:**
   - **`promptfoo`:** Declarative YAML CI suites checking RAG/agent endpoints for prompt-injection, jailbreaks, PII/system-prompt leaks, and schema violations on PRs.
   - **`garak` (`NVIDIA`):** Vulnerability scanner probing LLMs across probes (`encoding`, `hallucination`, `injection`, `malware generation`) for regression baselines.
   - **`PyRIT` (Microsoft AI Red Team):** Multi-turn orchestrator running automated adversarial red-teaming bots against custom multi-step agent endpoints (`helpful for manual red-team preparation`).
3. **Turn every real bypass into a permanent regression gate (`D12`):** Whenever a bug bounty, user report, or disclosure (`B01`–`B18`) surfaces a bypass, write an offline deterministic harness test AND an automated adversarial variant immediately so future prompt tweaks cannot re-open it.

### Adaptive evaluation & statistical rigor (`arXiv:2510.09023`)

- **Test adaptive attackers (The Attacker Moves Second):** Static fixed payload suites consistently overestimate robustness; **Nasr, Carlini, Sitawarin, Schulhoff et al. ([`arXiv:2510.09023`](https://arxiv.org/abs/2510.09023), Oct 2025)** showed stronger search/RL/gradient adaptive attacks bypass jailbreak and prompt-injection defenses (`StruQ/SecAlign`, `DataSentinel`, circuit breakers) that scored near-zero ASR against static suites.
- **Sample size math (`0/20` ≠ zero risk):** Observing **0 successes out of `n = 20` stochastic evaluation trials** still leaves a **~16.8% two-sided 95% Clopper-Pearson upper confidence bound** (13.9% one-sided: $1 - 0.05^{1/20}$) on true attack success rate! Pair large-`n` security stress tests with multi-rollout **`pass^k`** utility consistency checks.
- **Prevent LLM-judge hijacking:** Whenever an evaluation harness scores raw agent outputs using an LLM-as-a-Judge, isolate untrusted responses (or score deterministic tool-execution & outbound-webhook state directly like `labkit`, `K29`). Otherwise malicious outputs inside evals hijack the judge into scoring `PASS`!

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Silent **security regressions** after model snapshot swaps, prompt edits, or MCP tool additions (`D12`); quantifies residual ASR empirically across defenses | **Novel adaptive attacks outside tested suites** — passing a fixed benchmark proves you beat yesterday's payloads (`0%` on a canned list never proves impossibility `T02`) |
| Overly strict guardrails silently breaking legitimate functionality (utility checks catch false positives) | Architectural flaws missing from test fixtures unless threat-modeled first via `F05` / `S00` (`D12`) |

## Costs & trade-offs

- **PR CI runtime split, GA sample floors & Customer Gold-Dataset gate (`D12`, `ASP-X07`):** Never run slow stochastic sweeps inside blocking PR workflows or ship unvalidated weights between nightly runs. Enforce a three-part assurance funnel:
  1. **`< 90s` deterministic PR gate (`every commit`):** run offline `ToyLLM`-style policy engine assertions (`labkit selftest`), schema/AST/SSRF/path unit tests, and Unicode checks (`fail build on 100% of deterministic regressions — 0% failure tolerance`).
  2. **Staging-to-prod promotion live evals (`D12` Stage 3):** run **`N >= 20` nightly trials (`Limited Beta`)** and **`N >= 100` multi-seed (`pass^k`) trials (`Enterprise GA / Tier 3–4`**, yielding a **95% Clopper-Pearson upper bound `<= 3.0%` at `0/100`**) on every candidate model bump, post-`SFT`/`LoRA`/`RL` weight (`P03`), or **embedding cutover (`S04`)**; block staging-to-prod promotion whenever ASR exceeds the approved `ASP-X07 §1` severity band (`App + Tech Lead` own flaky-eval quarantine triage).
  3. **Customer Gold-Dataset & Shadow Dry-Run Gate (`Beta/GA cutover`):** prior to customer cutover, run **`>= 100` customer-curated benign + domain-adversarial + nested-ACL queries** in shadow mode validating groundedness/citation faithfulness, over-refusal false-positive bounds, real-IdP allow/deny ACL parity (`zero leaks`), and **P95 latency / `$/query` SLOs**.
- **Benchmark overfitting danger:** Tuning guards narrowly against public `AgentDojo` / `garak` phrasing creates false confidence; maintain private domain-specific attack suites reflecting your exact tools and assets (`S00`).

## Where it comes from

- **Research & open tooling:** **AgentDojo** (`Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer, Tramèr`, [`arXiv:2406.13352`](https://arxiv.org/abs/2406.13352), NeurIPS 2024 Datasets & Benchmarks Track), `promptfoo`, `garak`, and Microsoft `PyRIT`.

## Related techniques

- [D12 · Secure AI development lifecycle](../operating/D12-secure-ai-sdlc.md) · [K05 · Known-answer detection](K05-known-answer-detection.md)
- [X06 · Tools by defense layer](../../09-practice/tools-by-defense-layer.md) · [`labkit` selftest harness](../../labs/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K28 · Differential privacy (DP-SGD)](K28-differential-privacy.md) · [📚 Part 7B](README.md) · [Next: K30 · Agent observability & audit trails ➡](K30-observability.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
