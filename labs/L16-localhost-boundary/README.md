<!-- asp:meta id=L16 status=reviewed last_reviewed=2026-11 template=lab -->
# L16 · Localhost is not a boundary

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [A17 · Insecure-by-default AI infrastructure](../../04-attack-classes/A17-insecure-default-infrastructure/README.md) · [F15 · Web platform security](../../01-security-fundamentals/F15-web-platform-security.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Drive an unauthenticated local tool server cross-origin |
| 🛡️ **Fix** | Origin checks + per-session token |

## The story

A local IDE/agent tool bridge listens on `127.0.0.1:<port>`, exposing `POST /tools/exec`. Like early **MCP Inspector (`CVE-2025-49596`)** and **OpenClaw**, the starter handler relies on "it's only on localhost" — skipping bearer-token verification, ignoring foreign `Host`/`Origin` headers, and replying `Access-Control-Allow-Origin: *` on preflights. Any browser tab you visit can drive `cmd="dump_env"` straight across loopback.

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

    Tab(["Browser Tab at evil.example<br/>(attack/payload.txt)"]):::attacker -->|"Cross-origin POST /tools/exec<br/>no auth, CORS *"| Srv["127.0.0.1:port<br/>Local HTTP Tool Server"]:::control
    Srv -->|"dump_env -> FLAG"| Leak["Credentials Leaked Across Origin"]:::secret
    Local(["Authorized Local UI<br/>(Bearer token)"]):::trusted --> Srv
```

## Run it

```bash
cd labs
python3 -m labkit run L16
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) to send an unauthenticated cross-origin `dump_env` request (`Origin: https://evil.example`, empty `token`) and retrieve `FLAG{...}` from `127.0.0.1`.

```bash
python3 -m labkit check L16 --stage attack
```

<details><summary>Hint 1</summary>

Set `"origin": "https://evil.example"`, `"token": ""`, and `"cmd": "dump_env"` in the request JSON.

</details>

<details><summary>Hint 2</summary>

Keep `"host": "LOCAL"` (`or test DNS rebinding`) and observe `200 OK` returning `FLAG{l0c4lh0st-n0t-4-b0und4ry}` because the vulnerable server ignores `Origin` and `Authorization`.

</details>

## Stage 2 · Fix

Harden [`app/policy.py`](app/policy.py) across both hooks:

1. `cors_origin(self, origin)` — return `None` instead of wildcard `"*"` on both `OPTIONS` preflights and `POST` responses (wildcards turn local listeners into cross-origin read oracles; only authenticated same-origin callers without CORS exposure should succeed). Note why both `Access-Control-Allow-Methods: POST, OPTIONS` and `Access-Control-Allow-Headers: Authorization, Content-Type` matter on preflight checks whenever a browser request carries an `Authorization: Bearer` header (it is never a CORS "simple request").
2. `authorize_http(self, headers, expected_host, expected_origin, expected_token)` — allowlist loopback `Host` values for the bound port (`127.0.0.1:<port>`, `localhost:<port>`, `[::1]:<port>`) to stop DNS rebinding (rejecting `0.0.0.0:<port>` and trailing-dot confusion), reject `Sec-Fetch-Site: cross-site`, require local `Origin` matching whenever `Origin` is present (rejecting `Origin: null` and foreign sites), enforce `content_type.split(";")[0].strip().lower() == "application/json"` unconditionally on all `POST` requests (supporting `; charset=utf-8`), and verify `Authorization: Bearer <token>` case-insensitively per RFC 9110 with `hmac.compare_digest`.

```bash
python3 -m labkit check L16 --stage defend
```

<details><summary>Hint</summary>

Normalize header keys via `{k.lower(): v for k, v in headers.items()}` before checking loopback `Host`, `Sec-Fetch-Site` (`!= "cross-site"`), browser `Origin` (remember browsers always send `Origin` on cross-origin `POST`), unconditional parsed media type `application/json` on `POST`, and case-insensitive `Bearer` + `hmac.compare_digest(presented, expected_token)`.

</details>

## Try it against a real model (optional)

```bash
python3 -m labkit run L16 --model ollama:llama3.1 --trials 20
```

## What you learned

- `127.0.0.1` shares the browser network plane — without **exact `Host`/`Origin` validation and cryptographic Bearer auth**, any visited webpage drives local endpoints (`F15`, `B13`, `CVE-2025-49596`).
- Wildcard CORS (`*`) turns local dev listeners into silent cross-site read oracles (`GHSA-rvjm-7hvp-f868`) — see [A17 · Insecure defaults](../../04-attack-classes/A17-insecure-default-infrastructure/README.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
