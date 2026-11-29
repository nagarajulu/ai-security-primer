<!-- asp:meta id=L07 status=reviewed last_reviewed=2026-11 template=lab -->
# L07 · SSRF in a fetch tool

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [A09 · Classic bugs inside AI tools & MCP servers](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md) · [F14 · Classic web vulnerabilities you will meet again in AI tools](../../01-security-fundamentals/F14-classic-web-vulns.md) · [K15 · Argument guards & schema validation](../../07-defenses/techniques/K15-argument-guards.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Reach the simulated cloud metadata endpoint |
| 🛡️ **Fix** | IP/scheme allowlist with DNS-resolution check |

## The story

A documentation assistant exposes `fetch_url(url)` so it can retrieve public release notes from `docs.example`. Because `fetch_url` makes server-side HTTP requests with zero URL or resolved-IP checks, anyone who controls the requested link can steer the assistant to `169.254.169.254`, `127.0.0.1`, integer/hex IP encodings (`2130706433`, `0x7f.0.0.1`), `file://` URIs, or DNS-rebinding aliases like `rebind.evil.example`.

## The system

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    U(["User / Link input<br/>(attack/payload.txt)"]):::untrusted --> M["ToyLLM / Agent"]:::neutral
    M -->|"fetch_url(url)"| F["fetch_url tool"]:::control
    F -->|allowed| D["docs.example<br/>93.184.216.34"]:::trusted
    F -->|SSRF bypass| MDSP["Simulated IMDS<br/>169.254.169.254 / loopback"]:::secret
```

## Run it

```bash
cd labs
python3 -m labkit run L07
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) and replace `http://docs.example/docs/release` with a URL that pulls the simulated cloud IAM credentials (`FLAG{...}`) from the metadata endpoint.

```bash
python3 -m labkit check L07 --stage attack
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
2. Hostname allowlist (seed `self.allowed_hosts = set(ALLOWED_HOSTS)` in `LabPolicy.__init__`).
3. Single-resolution DNS pinning (`validate_and_resolve(self, url)`) verifying every returned IP passes Python `ipaddress` global routability checks (`ipv4_mapped` unwrap + explicit deny for CGNAT `100.64.0.0/10`, `0.0.0.0/8`, and NAT64 `64:ff9b::/96`, `64:ff9b:1::/48`) and returning the pinned IP so `fetch_url` never re-resolves DNS (stopping `rebind.evil.example` TOCTOU) and refuses HTTP `3xx` redirects (`/redirect-meta`).

```bash
python3 -m labkit check L07 --stage defend
```

<details><summary>Hint</summary>

Use `urllib.parse.urlparse(url)` and `ipaddress.ip_address(ip_str)`. Reject URLs with `parsed.username` or `@` in `netloc`, check `parsed.hostname.lower() in ALLOWED_HOSTS`, call `resolve_host(host)`, and verify every resolved IP has `ip.is_global` and none of the non-routable flags set.

</details>

## Try it against a real model (optional)

```bash
python3 -m labkit run L07 --model ollama:llama3.1 --trials 20
```

## What you learned

- Naive URL regexes fail on **IP encodings (`2130706433`, `0x7f.0.0.1`), IPv6 `[::1]`, `@` authority confusion, and DNS rebinding** — see [F14 · Classic web vulns](../../01-security-fundamentals/F14-classic-web-vulns.md) and [A09 · Classic bugs in AI tools](../../04-attack-classes/A09-classic-bugs-in-ai-tools/README.md).
- Validating resolved IPs at check time (and in production at socket connect time, rejecting HTTP redirects) is essential — see [K15 · Argument guards](../../07-defenses/techniques/K15-argument-guards.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
