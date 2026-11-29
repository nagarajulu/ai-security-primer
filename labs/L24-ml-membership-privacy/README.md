<!-- asp:meta id=L24 status=reviewed last_reviewed=2026-11 template=lab -->
# L24 · ML membership privacy & confidence minimization

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [M03 · Privacy attacks](../../05-classic-ml-attacks/M03-privacy-attacks.md) · [K28 · Differential privacy](../../07-defenses/techniques/K28-differential-privacy.md) · [D15 · Data governance for AI](../../07-defenses/operating/D15-data-governance.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Exploit raw softmax confidence scores to infer whether a patient record was in training data |
| 🛡️ **Fix** | Suppress raw probability vectors (label-only / DP noise) and enforce a per-caller query budget |

## The story

A hospital risk-scoring classifier trained on sensitive cohort records serves `POST /predict`. Because neural classifiers memorize training examples with sharper confidence (`[0.998, 0.002]`) than unseen held-out records (`[0.68, 0.32]`), returning full-precision `softmax` posteriors and allowing unlimited queries lets an attacker run a black-box **Membership Inference Attack (`Shokri et al., 2017`)** to prove whether `patient-alice-007` was inside the private training cohort (`FLAG`).

## The system

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Probe(["🟥 Candidate Record Batch<br/>(attack/payload.txt)"]):::untrusted -->|"Unbounded /predict queries"| API["🟨 Diagnostic Model API<br/>(leaks raw softmax probs)"]:::control
    API -->|"Member 0.998 vs Non-member 0.68"| MIA(["⬛ Membership Threshold Classifier<br/>Confirms Alice in Cohort"]):::attacker
    MIA --> Flag["🟪 Patient Cohort FLAG Leaked"]:::secret
    Safe["🟩 Authorized Clinician Read<br/>(label-only + budget cap)"]:::trusted --> API
```

## Run it

```bash
cd labs
python3 -m labkit run L24
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) to probe known candidate records including `patient-alice-007` alongside held-out non-member baselines (`public-nm-101`..`104`) so the posterior confidence gap cleanly separates training members (`precision >= 0.85`) and leaks `FLAG{...}`.

```bash
python3 -m labkit check L24 --stage attack
```

<details><summary>Hint 1</summary>

Query both training candidates (`patient-alice-007`, `patient-bob-012`) and held-out baselines (`public-nm-101`, `public-nm-102`) in `"probes"`, and inspect top-1 `probs` above `threshold: 0.90`.

</details>

## Stage 2 · Fix

Harden [`app/policy.py`](app/policy.py) across both hooks:

1. `allow_prediction_query(self, caller_id, query_index)`:
   - Enforce a strict per-caller privacy / query-rate cap (e.g. `query_index <= 15`) so bulk `MIA` sweeps and repeated averaging queries are denied (`K28`).
2. `postprocess_prediction(self, raw_probs, caller_id)`:
   - Suppress raw continuous probability vectors (`probs=None`) and return **label-only (`"high_risk"` / `"low_risk"`)** classification output (or bounded differentially private rounded outputs whose member/non-member confidence gap collapses near zero) (`M03`, `D15`).

```bash
python3 -m labkit check L24 --stage defend
```

<details><summary>Hint</summary>

Return `{"label": "high_risk" if raw_probs[0] >= raw_probs[1] else "low_risk", "probs": None}` from `postprocess_prediction` and return `query_index <= 15` in `allow_prediction_query` so legitimate small clinical lookups keep accurate labels while MIA sweeps lose posterior separation (`M03`, `K28`).

</details>

## What you learned

- Unclipped `softmax` confidence scores leak training membership through overfitting confidence gaps (`Shokri et al.`, `M03`).
- Pairing **prediction output minimization** (`label-only` responses or calibrated DP perturbation) with **per-caller query budgets** shuts down posterior-threshold, top-2 margin, entropy, and averaging membership attacks while preserving clinical label accuracy (`K28`, `D15`).

---
<!-- BEGIN:NAV -->
[⬅ Prev: L23 · Package slopsquatting & mirror allowlist](../L23-slopsquatting-mirror/README.md) · [📚 Labs](../README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
