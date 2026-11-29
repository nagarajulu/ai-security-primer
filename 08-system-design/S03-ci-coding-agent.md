<!-- asp:meta id=S03 level=301 status=reviewed last_reviewed=2026-11 template=design -->
# Design a coding agent that runs in CI

> **ASP-S03** · 🔴 301 · Status: ✅ Reviewed · Last reviewed: 2026-11

> Work through it yourself first, using the [design review method](S00-design-review-method.md). Then compare with the solution.

## Step 1 · Requirements & capabilities

An autonomous CI coding agent (auto-reviewer + test-fix PR generator) running on GitHub Actions / GitLab CI must:

1. Trigger on opened/updated pull requests (including external forks) to read code diffs, test logs, and issue descriptions.
2. Execute repository unit tests/linters inside CI.
3. Post review comments or open suggested patch commits back onto the repository.

## Step 2 · Assets & data

| Asset / tool | Confidentiality | Integrity | Why |
|---|---|---|---|
| External fork PR title, branch name, diff, & comments | Public | **Untrusted** | Anyone on the internet can open a fork PR against a public repo (`B06`, `S00`) |
| Workflow trigger & CI runner VM (`pull_request_target` vs `pull_request`) | High | System | Wrong trigger exposes write tokens & CI secrets directly (`B06`) |
| CI Org Secrets (`NPM_TOKEN`, `PYPI_TOKEN`, AWS deploy OIDC, `GITHUB_TOKEN`) | **Restricted** | Privileged | Compromise leads directly to malicious package releases (`Nx s1ngularity`) |
| Git repo branches & release tags | Internal | High Integrity | Protected branches must resist unapproved AI agent pushes |

## Step 3 · Naive design & trust boundaries

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    Fork["🟥 External Fork PR<br/>(untrusted title + code + tests)"]:::untrusted -->|"pull_request_target<br/>runs with base secrets!"| Bot["🤖 CI AI Agent<br/>(ambient GITHUB_TOKEN write + NPM_TOKEN)"]:::neutral
    Secrets["🟪 Org Publishing Secrets"]:::secret --> Bot
    Bot -->|"executes PR code OR comments token"| Pub["🟦 External Network / Public PR"]:::external
    linkStyle 0,1,2 stroke:#cf222e,stroke-width:3px
```

Combining untrusted fork PR content (`U`) with repo secrets (`P`) and unrestricted external git/HTTP/comment sinks (`S`) recreates both classic CI `pull_request_target` injection (`B06` *Nx s1ngularity*) and the Lethal Trifecta (`T04`).

## Step 4 · Threat model

| Threat (`STRIDE`) | Mechanism | Risk (`Impact / Likelihood`) |
|---|---|---|
| `pull_request_target` or unisolated test execution leaks `NPM_TOKEN` / deploy secrets (`Info Disclosure / Tampering`) | Malicious PR script/prompt dumps CI env secrets (`B06`) | Critical / High |
| PR comment indirect injection steers AI reviewer to approve backdoor PR or leak private context (`Elevation / Integrity`) | Hidden Markdown/Unicode in PR diff (`K22`, `S00`) | High / High |
| Agent pushes unreviewed commits directly to protected branches or `.github/workflows/` (`Tampering`) | Over-scoped `GITHUB_TOKEN` `contents: write` (`A10`) | Critical / Medium |
| Poisoned package dependency / slopsquatting inside CI cache (`A15`, `F19`, `Tampering`) | Runner fetches untrusted registry package & pollutes cache | High / Medium |

### Hardened architecture overview

Replace `pull_request_target` with a two-stage pipeline: run untrusted `pull_request` tests with zero secrets inside ephemeral microVMs (`K17`, egress pinned to mirror), emit schema-bounded JSON artifacts, and evaluate them in an isolated default-branch `workflow_run` holding only a scoped commenter token + human `CODEOWNERS` / SOX SoD merge gate.

<details><summary><b>Solution: hardened design</b></summary>

## Step 5 · Hardened design

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Fork["🟥 External Fork PR<br/>(K22 stripped)"]:::untrusted --> Box["🟨 Stage 1: pull_request Runner<br/>• Read-only token, ZERO secrets<br/>• Runs tests via mirror proxy only (K18)<br/>• Emits schema-bounded JSON artifact"]:::control
    Box -->|"Strict JSON schema + size caps<br/>(NEVER execute artifact or PR checkout)"| Pub["🟨 Stage 2: Isolated workflow_run Reviewer<br/>• Checks out ONLY trusted base SHA<br/>• Scoped PR-comment-only token<br/>• Spotlights artifact + sanitizes output (K01 / K21)"]:::control
    Pub -->|"Posts review to PR (human merges)"| PR["🟩 Branch-Protected Repo"]:::trusted
```

### Controls by layer

| Layer | Control | Threats addressed |
|---|---|---|
| **CI two-stage trigger & artifact firewall (`F19`, `D09`, `K20`)** | **Never run `pull_request_target` over fork code:** Stage 1 (`pull_request`) holds zero secrets and writes only a **schema-bounded JSON artifact** (`checks`, `exit_codes`, capped snippets). Stage 2 (`workflow_run`) runs **exclusively on `conclusion == "success"` over the trusted default-branch commit (`never checks out fork head_sha`)**, extracts artifacts with **zip-slip / symlink rejection (`never executing scripts or unverified SARIF directly`)**, parses safely via `jq`/Python with `Spotlighting` (`K01`), and holds a scoped `pull-requests: write` commenter token only | Threats 1, 2, 3 |
| **Ephemeral runner & IMDS isolation (`D09`, `K17`)** | On self-hosted runners, isolate Stage 1 fork execution inside **dedicated hardware microVMs** (`Firecracker` / `Cloud Hypervisor` / single-use ephemeral cloud VMs) or `ARC` pods explicitly scheduled on a **`Kata Containers` / `Firecracker` hypervisor `RuntimeClass`** — **never default `runc` `ARC` containers sharing the node kernel or `privileged` DinD pods** — and block instance metadata (`IMDSv2 hop-limit=1` or iptables drop on `169.254.169.254`) | Threats 1, 3 |
| **Protected branches & SOX SoD (`D09`, `D16`, `L13`)** | Enforce branch protection requiring **independent human owner approval (`CODEOWNERS`)** on `.github/workflows/`, lockfiles, and protected paths; enforce **SOX ITGC Separation of Duties (`bot/author != approver/merger`)** so an agent never self-approves or merges to `main` | Threat 3 |
| **Network & supply chain (`K18`, `D14`)** | Lock test-runner egress exclusively to the internal package mirror (`no arbitrary curl/webhook exfil`) and disable persistent writable CI caches from fork PRs (prevent cache poisoning) | Threats 1, 4 |
| **Input & rendering (`K22`, `K21`)** | Strip Unicode Tags / bidi (`K22`) from PR diffs/comments; sanitize rendered bot Markdown (`K21`, disabling clickable untrusted image beacons) | Threat 2 |

## Step 6 · Residual risk & trade-offs

- **Two-stage `workflow_run` complexity vs safety:** Keeping secrets completely out of the job that parses PR code/diffs eliminates env-var stealing even under full arbitrary RCE in `pytest`, at the small cost of two workflow YAML files.
- **No self-merging bots:** Even with spotless prompt checks, an autonomous CI coding bot must open **draft PRs / review suggestions** gated by human maintainer merge (`F06`), never push straight to production releases (`B06`).

</details>

## Hard edge cases & design trade-offs

1. **Private-repo vs public-repo RAG context (`S00`):** If the CI bot queries internal proprietary design docs while reviewing public external fork PRs, it creates a cross-boundary exfiltration channel (`S00` worked example) — disable private-RAG access whenever reviewing external/fork PRs (`D04`).
2. **Short-lived OIDC tokens for publishing (`K20`):** When humans merge a release tag, publish packages exclusively via **GitHub/npm Trusted Publishers (`OIDC`)** in an environment requiring manual deployment reviewers (`eliminating static long-lived NPM_TOKEN secrets altogether`, `B06`).
3. **Branch name / PR title & env-file injection:** Never interpolate `${{ github.event.pull_request.title }}`, body text, or branch names inside `run:` scripts or append unquoted PR text into `$GITHUB_ENV` / `$GITHUB_OUTPUT` — bind strictly via structured env vars or `jq`/JSON parsing (`F13`, `D09`).

## Further reading

- [B06 · Nx `s1ngularity` & CI supply-chain risks](../06-breach-anatomies/B06-nx-s1ngularity.md) · [F19 · Software supply-chain security](../01-security-fundamentals/F19-supply-chain.md)
- [D09 · Securing coding agents & AI in CI](../07-defenses/patterns/D09-securing-coding-agents.md) · [K20 · Scoped, short-lived credentials](../07-defenses/techniques/K20-scoped-credentials.md)
- [Lab L14 · Unicode smuggling & normalization](../labs/L14-unicode-smuggling/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: S02 · Design a secure coding agent for the IDE](S02-ide-coding-agent.md) · [📚 Part 8](README.md) · [Next: S04 · Design enterprise RAG over HR documents ➡](S04-enterprise-rag.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
