# Page & Lab Templates

Every chapter and lab in this primer follows one of six standardized templates generated from [`scripts/curriculum.json`](../scripts/curriculum.json) by [`scripts/scaffold.py`](../scripts/scaffold.py):

| Template | Used for | Required sections & diagrams |
|---|---|---|
| [`concept.md`](concept.md) | Parts 0–3, 5, 7C, 9 (`concept`) | TL;DR → Everyday analogy → ≥1 Mermaid diagram → Mechanism → Classic/AI bridge → Misconceptions → Check yourself (`<details>`) → Sources |
| [`attack.md`](attack.md) | Part 4 attack classes (`attack`) | Classic analog → Trust-boundary DFD + attack sequence diagram → Variants → Real incidents (with evidence badges) → Defenses by layer → Framework IDs → Practice |
| [`breach.md`](breach.md) | Part 6 breach anatomies (`breach`) | Blameless post-mortem banner → Timeline → 3 Mermaid diagrams (context, attack sequence, breaking control) → Root cause → Lessons & sources |
| [`technique.md`](technique.md) | Part 7A patterns & Part 7B techniques (`technique`) | Intuition → Diagram (`control` in amber) → How it works → What it stops vs. misses → Costs & trade-offs → Primary citations |
| [`design.md`](design.md) | Part 8 architecture case studies (`design`) | Requirements & capabilities → Asset C/I table → Naive DFD → Threat enumeration → Collapsible hardened design (`<details>`) → Edge cases & residual risk |
| [`lab.md`](lab.md) | `labs/` Break-and-Fix exercises (`lab`) | Setup & Break (`Stage 1`) → Collapsible hint → Fix (`Stage 2`) → Optional real-model runs (`--model`) → Key takeaways |

See [`CONTRIBUTING.md`](../CONTRIBUTING.md) and [`diagrams/STYLE.md`](../diagrams/STYLE.md) before authoring new pages.

---
[🏠 Home](../README.md)
