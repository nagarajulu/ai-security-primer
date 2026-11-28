# Security policy

## Supported scope & safety guarantee

This repository contains educational security documentation (`*.md`), intentionally vulnerable **local-only** Break-and-Fix lab scenarios (`labs/L00`–`L21`), and stdlib harness/build scripts (`labs/labkit/`, `scripts/`). All labs bind strictly to loopback (`127.0.0.1`), use offline mocks, and contain synthetic `FLAG{...}` strings rather than real credentials or live exploits.

## Reporting a problem with this repository

- **Lab escape or unintended host side effects** (e.g., code binding beyond `127.0.0.1`, accessing paths outside the temporary lab sandbox, or calling unsafe OS deserialization): please report it privately via GitHub's **"Report a vulnerability"** button on the Security tab.
- **Unsafe or non-defanged content** (e.g., active malicious payloads or unredacted sensitive material): please report privately the same way for prompt removal.
- **Technical / factual errors or broken citations**: open a standard GitHub Issue using the *Correction* template or submit a pull request per [CONTRIBUTING.md](CONTRIBUTING.md).

## Response expectations & safe harbor

- **Best-effort volunteer response:** Maintainers aim to acknowledge private vulnerability reports within **7 days** and coordinate fixes promptly, though this open educational project carries no formal commercial SLA.
- **Safe harbor:** We welcome good-faith security research conducted locally on your own copy of this repository (`pytest`/`unittest`, static analysis, browser preview hardening) without public harm or automated issue spam.

## Reporting vulnerabilities in third-party products

This repository is **not** a disclosure venue for undisclosed or unpatched third-party vulnerabilities. Report external flaws directly to the affected vendor under their security policy or bug bounty program, and follow our [responsible-disclosure policy](CONTRIBUTING.md#responsible-disclosure-policy). Once publicly disclosed and documented in primary advisories, verified case studies may be proposed cleanly for the [incident atlas](06-breach-anatomies/incident-atlas.md).
