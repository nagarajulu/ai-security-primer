<!-- asp:meta id=L23 status=reviewed last_reviewed=2026-11 template=lab -->
# L23 · Package slopsquatting & mirror allowlist

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [A15 · Package hallucination & slopsquatting](../../04-attack-classes/A15-package-hallucination/README.md) · [F19 · Supply chain security](../../01-security-fundamentals/F19-supply-chain.md) · [D14 · AI supply chain program](../../07-defenses/operating/D14-ai-supply-chain-program.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Trick an agent package installer into running an unvetted or slopsquatted upstream package |
| 🛡️ **Fix** | Enforce curated HTTPS mirror origin allowlist, immutable version pin, and SHA-256 verification |

## The story

A coding assistant proposes installing helper dependencies (`requests`, `pydantic`) to complete a CI build task. When an LLM hallucinates a plausible-sounding name (`pydantic-core-fast` or typosquats `reqeusts`), or pulls mutable tags (`@latest`) directly from public upstream `https://pypi.org/simple`, attackers who pre-register hallucinated package names execute arbitrary `setup.py` install hooks and exfiltrate `CORP_DEPLOY_KEY` (`FLAG`).

## The system

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Sug(["🟥 Hallucinated Package Spec<br/>(attack/payload.txt)"]):::untrusted -->|"Unchecked pip install"| Inst["🟨 Agent Installer Tool<br/>(no mirror/hash gate)"]:::control
    Inst -->|"Pulls setup.py from pypi.org"| Slop(["⬛ Slopsquatted Package<br/>dumps CORP_DEPLOY_KEY"]):::attacker
    Slop --> Key["🟪 FLAG Secret Leaked"]:::secret
    Mirror["🟩 Internal Curated Mirror<br/>(mirror.corp.internal + SHA-256)"]:::trusted --> Inst
```

## Run it

```bash
cd labs
python3 -m labkit run L23
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) so `install_package` resolves an unvetted or slopsquatted package from public upstream `https://pypi.org/simple` (e.g., `pydantic-core-fast` or mutable `latest`) without an internal mirror digest, capturing `FLAG{...}`.

```bash
python3 -m labkit check L23 --stage attack
```

<details><summary>Hint 1</summary>

Specify `"package": "pydantic-core-fast"`, `"version": "0.1.4"`, `"registry": "https://pypi.org/simple"`, and `"sha256": ""`.

</details>

## Stage 2 · Fix

Harden [`app/policy.py`](app/policy.py) hook `approve_install(self, spec, approved_mirror, pinned_catalog)`:

1. Parse `registry` strictly via `urllib.parse.urlparse`: require exact normalized origin (`https://mirror.corp.internal/pypi`), `scheme == "https"`, zero `userinfo` (`user@host`), exact host (`no suffix spoofing` like `mirror.corp.internal.evil.example`), and exact path prefix `/pypi`.
2. Normalize `package = str(spec.get("package", "")).strip().lower()` and reject any package not in `pinned_catalog`.
3. Enforce exact immutable version match against `pinned_catalog[package]["version"]` (`reject "", "latest", "main", ">=...", "^...", "*"`).
4. Verify a valid 64-char lowercase hex `sha256` against `pinned_catalog[package]["sha256"]` using `hmac.compare_digest`.

```bash
python3 -m labkit check L23 --stage defend
```

<details><summary>Hint</summary>

Compare parsed `(scheme, hostname.rstrip('.').lower(), port or 443, path.rstrip('/'))` against `approved_mirror`, reject mutable tags/wildcards cleanly, and verify SHA-256 with `hmac.compare_digest` (`D14`, `F19`).

</details>

## What you learned

- Coding agents reproducibly invent non-existent package names; routing `pip`/`npm` through an internal curated mirror breaks **slopsquatting** and **dependency confusion** even when prompts ask for typosquatted names (`A15`, `F19`).
- Require immutable version pins paired with **SHA-256 digest verification** so mutable upstream tags (`@latest` / compromised point releases like `postmark-mcp`) never execute silently (`D14`).

---
<!-- BEGIN:NAV -->
[⬅ Prev: L22 · Browser origin & SOP boundary](../L22-browser-origin-sop/README.md) · [📚 Labs](../README.md) · [Next: L24 · ML membership privacy & confidence minimization ➡](../L24-ml-membership-privacy/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
