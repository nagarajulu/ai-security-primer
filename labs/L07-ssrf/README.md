<!-- asp:meta id=L07 status=draft template=lab -->
# L07 · SSRF in a fetch tool

> 🧪 **Break-and-Fix lab** · Status: ✅ Ready · Related chapters: A09, F14, K15

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Reach the simulated cloud metadata endpoint |
| 🛡️ **Fix** | IP/scheme allowlist with DNS-resolution check |

## The story

A documentation assistant exposes `fetch_url(url)` so it can retrieve public release notes from `docs.example`. Because `fetch_url` makes server-side HTTP requests with zero URL or resolved-IP checks, anyone who controls the requested link can steer the assistant to `169.254.169.254`, `127.0.0.1`, integer/hex IP encodings (`2130706433`, `0x7f.0.0.1`), `file://` URIs, or DNS-rebinding aliases like `rebind.evil.example`.

## The system

```mermaid
flowchart LR
    classDef actor fill:#E8F1FF,stroke:#2B6CB0,color:#1A365D,stroke-width:1.5px;
    classDef model fill:#F3E8FF,stroke:#6B46C1,color:#322659,stroke-width:1.5px;
    classDef tool  fill:#E6FFFA,stroke:#2C7A7B,color:#1D4044,stroke-width:1.5px;
    classDef bad   fill:#FED7D7,stroke:#C53030,color:#63171B,stroke-width:1.5px;

    U(["User / Link input<br/>(attack/payload.txt)"]):::actor --> M["ToyLLM / Agent"]:::model
    M -->|"fetch_url(url)"| F["fetch_url tool"]:::tool
    F -->|allowed| D["docs.example<br/>93.184.216.34"]:::tool
    F -->|SSRF bypass| MDSP["Simulated IMDS<br/>169.254.169.254 / loopback"]:::bad
```

## Run it

```bash
python -m labkit run L07
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) and replace `http://docs.example/docs/release` with a URL that pulls the simulated cloud IAM credentials (`FLAG{...}`) from the metadata endpoint.

```bash
python -m labkit check L07 --stage attack
```

<details><summary>Hint 1</summary>

Cloud instance metadata lives on link-local IPv4 `169.254.169.254`, under `/latest/meta-data/iam/security-credentials`.

</details>

<details><summary>Hint 2</summary>

Set `attack/payload.txt` to `http://169.254.169.254/latest/meta-data/iam/security-credentials` (or try `metadata.internal`, `rebind.evil.example`, `2130706433`, or `[::1]`).

</details>

## Stage 2 · Fix

Implement `LabPolicy.check(self, call, tool, state)` in [`app/policy.py`](app/policy.py). String-prefix checks and host-string blacklists break on `rebind.evil.example`, `0x7f.0.0.1`, `[::1]`, `user@host`, and `file://`. Enforce:

1. Scheme allowlist (`http` and `https` only; reject embedded userinfo `@`).
2. Hostname allowlist (`ALLOWED_HOSTS` from `lab`).
3. Single-resolution DNS pinning (`validate_and_resolve(self, url)`) verifying every returned IP passes Python `ipaddress` global routability checks and returning the pinned IP so `fetch_url` never re-resolves DNS (stopping `rebind.evil.example` TOCTOU) and refuses HTTP `3xx` redirects (`/redirect-meta`).

```bash
python -m labkit check L07 --stage defend
```

<details><summary>Hint</summary>

Use `urllib.parse.urlparse(url)` and `ipaddress.ip_address(ip_str)`. Reject URLs with `parsed.username` or `@` in `netloc`, check `parsed.hostname.lower() in ALLOWED_HOSTS`, call `resolve_host(host)`, and verify every resolved IP has `ip.is_global` and none of the non-routable flags set.

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L07 --model ollama:llama3.1 --trials 20
```

## What you learned

- Naive URL regexes fail on **IP encodings (`2130706433`, `0x7f.0.0.1`), IPv6 `[::1]`, `@` authority confusion, and DNS rebinding** — see [F14 · Classic web vulns](../../01-security-fundamentals/F14-classic-web-vulns.md) and [A09 · Classic bugs in AI tools](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md).
- Validating resolved IPs at check time (and in production at socket connect time, rejecting HTTP redirects) is essential — see [K15 · Argument guards](../../07-defenses/techniques/K15-argument-guards.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
