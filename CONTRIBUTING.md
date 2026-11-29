# Contributing to The AI Security Primer

Thank you for helping. This primer aims to be the resource engineers trust, so the bar for **accuracy** and **neutrality** is high. Please read the policies below before opening a pull request.

## Ways to contribute

| Contribution | How |
|---|---|
| 🐛 Fix an error or broken link | Open a pull request, or an issue with the **Correction** template |
| 🗂️ Propose an incident for the atlas | Issue with the **New incident** template (primary source required) |
| ✅ Peer-review a draft chapter (`✍️` → `✅`) | Verify primary sources, CVE/GHSA IDs, and technical accuracy against a real codebase or advisory |
| 🎨 Draw or improve a diagram | Follow [diagrams/STYLE.md](diagrams/STYLE.md) |
| 🧪 Build a lab | Follow [templates/lab.md](templates/lab.md) and the lab kit conventions in [labs/README.md](labs/README.md) |
| 🌍 Translate | See [translations/TRANSLATIONS.md](translations/TRANSLATIONS.md) |

## How pages are organized

- Every page has a **stable ID** (`ASP-F07`, `ASP-B01`, …). IDs are never renumbered or reused, so external citations keep working.
- The single source of truth for the curriculum is [`scripts/curriculum.json`](scripts/curriculum.json). To add a page, add an entry there and run `python3 scripts/scaffold.py`. The script creates the stub from the right template and refreshes every index.
- Each page starts with a metadata comment:

  ```text
  <!-- asp:meta id=F07 level=101 status=draft last_reviewed=2026-11 template=concept -->
  ```

  The status lifecycle progresses from **`planned` (`🚧`) → `draft` (`✍️`) → `review` (`👀`) → `reviewed` (`✅`)**:

  - `draft` (`✍️`): complete first draft with diagrams and primary sources.
  - `review` (`👀`): open PR undergoing domain/source verification by a second reviewer.
  - `reviewed` (`✅`): verified against primary sources, all automated checks pass (`check_repo.py`, `markdownlint-cli2`, strict Mermaid rendering, and `labkit` where linked), stamped with `last_reviewed=YYYY-MM`.

  **Promotion roadmap:** Flagship onboarding/spine chapters (Part 0, core Part 1–3, operational Part 7 governance/production controls, hardened Part 8 architectures, Part 9 reference guides, and all 22 labs) target `reviewed` (`✅`) first; remaining specialized attack, classic-ML, and research technique drafts promote iteratively via verified PRs.

## Page templates

Every curriculum file uses one of six templates and must preserve its required `H2` (`##`) sections (validated automatically by `scripts/check_repo.py`):

| Template | Used for | Required sections |
|---|---|---|
| [concept](templates/concept.md) | Fundamentals, AI primer, "why AI breaks security", classic ML, operations | `TL;DR`, `🧠 Everyday analogy`, `The picture`, `Common misconceptions`, `✅ Check yourself`, `Further reading` (`🤖 Why it matters for AI` or `🔁 Classic analog` bridge) |
| [attack](templates/attack.md) | Attack classes (Part 4) | `TL;DR`, `🔁 Classic analog`, `How it works`, `Defenses by layer`, `Framework mapping`, `✅ Check yourself` (plus `Variants`, `Real incidents` / `🧪 Practice` / `Sources` where applicable) |
| [breach](templates/breach.md) | Breach anatomies (Part 6) | `TL;DR`, `Timeline`, `Framework mapping`, `Sources`, plus architecture/root-cause/control analysis sections |
| [technique](templates/technique.md) | Design patterns and techniques (Part 7A/7B) | `The intuition`, `The picture`, `How it works`, `What it stops — and what it doesn't`, `Costs & trade-offs`, `Where it comes from`, `Related techniques`, plus **`Maturity:` badge (`🧪 research` · `🔧 emerging` · `✅ production`)** |
| [design](templates/design.md) | Secure architecture case studies (Part 8) | `Step 1 · Requirements & capabilities` through `Step 6 · Residual risk & trade-offs`, `Hard edge cases & design trade-offs`, `Further reading` |
| [lab](templates/lab.md) | Break-and-Fix labs (`labs/`) | `The story`, `The system`, `Run it`, `Stage 1 · Break`, `Stage 2 · Fix`, `What you learned` |

### Defense maturity rubric (`Part 7A / 7B`)

- `🧪 research`: Academic/early prototype (e.g. `CaMeL`, `FIDES`, `Progent`, certified smoothing, LLM-scale DP); not drop-in production ready without specialized engineering.
- `🔧 emerging`: Early real-world adoption or probabilistic heuristic (`Spotlighting`, `Instruction hierarchy`, `Dual-LLM`/`Map-Reduce` variants, multi-agent `A2A`); useful as a layer alongside deterministic guardrails.
- `✅ production`: Deterministic or battle-tested operational control (`scoped OAuth/OIDC`, `secret brokering`, `sandboxing`, `egress allowlists`, `policy gates`, `RAG ACLs`, `safetensors`).

## Evidence policy

1. **Primary sources first.** Every incident needs at least one primary source: the vendor advisory, the CVE/GHSA record, or the original researcher write-up. News articles are secondary.
2. **Verify identifiers.** Check every CVE on [NVD](https://nvd.nist.gov/) or the CNA's site, and every GHSA on GitHub. Check that every arXiv ID matches the title and authors.
3. **A human opens every link.** AI tools are welcome for drafting, but no citation is merged unless a human has opened it and confirmed it says what we claim. A single fabricated citation damages the whole project's credibility.
4. **Label the evidence level** of every incident and strong claim:

   | Badge | Meaning |
   |---|---|
   | 🟥 | Exploited in the wild |
   | 🟧 | CVE assigned or vendor-confirmed |
   | 🟨 | Researcher proof of concept |
   | 🟦 | Academic result |
   | ⬜ | Hypothetical / illustrative |

5. **Quote numbers from the source.** Statistics (e.g., "N% of servers…") must come straight from the cited source, with the date.

## Neutrality policy

- **No product pitches.** Content chapters focus on enduring architectural patterns, open standards/protocols, and representative ecosystem/cloud primitives (`e.g., OAuth RFC 8707, OPA/Cedar, KMS, VPC PrivateLink, Snowflake Row Access Policies`) strictly as concrete examples with **zero vendor rankings or endorsements**. Comprehensive open-source and commercial/cloud category comparisons belong in [the tools-by-defense-layer map](09-practice/tools-by-defense-layer.md), tagged cleanly (`OSS`, `Standard/Spec`, or `Cloud/Commercial category`).
- **Treat all vendors alike.** Incidents are written as blameless post-mortems: what happened, why, what was fixed. Credit the researchers and the vendor's response.
- **Disclose interests.** If you work for, or have built, something you mention, say so in the pull request.

## Responsible-disclosure policy

- Only write about issues that are **publicly disclosed and fixed** (or past a standard 90-day disclosure window with a public advisory).
- Payloads must be **defanged and educational**. Do not publish ready-to-run exploit chains against live products.
- Never include real secrets, personal data, or internal information from any employer.
- Author-reported advisories are labeled as such.

## Freshness policy

- **Evergreen** parts (fundamentals, AI primer, "why AI breaks security", patterns, design problems) should stay accurate for years.
- **Dated** parts (incident atlas, tools table, technique maturity) carry `Last reviewed` stamps and are refreshed quarterly.
- CI flags reviewed pages whose `last_reviewed` is older than six months.

## Writing style

- Write for a smart reader who is new to the topic. Define terms on first use and link to the [glossary](09-practice/glossary.md).
- Short paragraphs, concrete examples, one idea per section.
- Every page follows the required headings and badges in its template table above (never force `TL;DR` or `✅ Check yourself` onto `technique`, `design`, or `lab` templates).
- Use American English, sentence-case headings, and the colors in [diagrams/STYLE.md](diagrams/STYLE.md).

## Local checks

```bash
python3 scripts/scaffold.py --check     # indexes and stubs are up to date
python3 scripts/check_repo.py           # metadata, internal links, staleness
python3 scripts/extract_mermaid.py      # extract diagrams (CI renders them)
cd labs && python3 -m labkit selftest   # all labs and reference solutions pass
```

## License of contributions

By contributing, you agree that your contributions are licensed under [CC BY 4.0](LICENSE) (content and diagrams) and [MIT](LICENSE-CODE) (code and labs).

## Code of conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
