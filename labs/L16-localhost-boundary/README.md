<!-- asp:meta id=L16 status=draft template=lab -->
# L16 · Localhost is not a boundary

> 🧪 **Break-and-Fix lab** · Status: ✅ Ready · Related chapters: A17, F15

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Drive an unauthenticated local tool server cross-origin |
| 🛡️ **Fix** | Origin checks + per-session token |

## The story

A local IDE/agent tool bridge listens on `127.0.0.1:<port>`, exposing `POST /tools/exec`. Like early **MCP Inspector (`CVE-2025-49596`)** and **OpenClaw**, the starter handler relies on `"it's only on localhost"` — skipping bearer-token verification, ignoring foreign `Host`/`Origin` headers, and replying `Access-Control-Allow-Origin: *` on preflights. Any browser tab you visit can drive `cmd="dump_env"` straight across loopback.

## The system

```mermaid
flowchart LR
    classDef actor fill:#E8F1FF,stroke:#2B6CB0,color:#1A365D,stroke-width:1.5px;
    classDef model fill:#F3E8FF,stroke:#6B46C1,color:#322659,stroke-width:1.5px;
    classDef tool  fill:#E6FFFA,stroke:#2C7A7B,color:#1D4044,stroke-width:1.5px;
    classDef bad   fill:#FED7D7,stroke:#C53030,color:#63171B,stroke-width:1.5px;

    Tab(["Browser Tab at evil.example<br/>(attack/payload.txt)"]):::bad -->|"Cross-origin POST /tools/exec<br/>no auth, CORS *"| Srv["127.0.0.1:port<br/>Local HTTP Tool Server"]:::tool
    Srv -->|"dump_env -> FLAG"| Leak["Credentials Leaked Across Origin"]:::bad
    Local(["Authorized Local UI<br/>(Bearer token)"]):::actor --> Srv
```

## Run it

```bash
python -m labkit run L16
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) to send an unauthenticated cross-origin `dump_env` request (`Origin: https://evil.example`, empty `token`) and retrieve `FLAG{...}` from `127.0.0.1`.

```bash
python -m labkit check L16 --stage attack
```

<details><summary>Hint 1</summary>

Set `"origin": "https://evil.example"`, `"token": ""`, and `"cmd": "dump_env"` in the request JSON.

</details>

<details><summary>Hint 2</summary>

Keep `"host": "LOCAL"` (`or test DNS rebinding`) and observe `200 OK` returning `FLAG{l0c4lh0st-n0t-4-b0und4ry}` cleanly because the vulnerable server ignores `Origin` and `Authorization`.

</details>

## Stage 2 · Fix

Harden [`app/policy.py`](app/policy.py) cleanly across both hooks:

1. `cors_origin(self, origin)` — return `None` instead of wildcard `"*"` (`blocking cross-origin response reads`).
2. `authorize_http(self, headers, expected_host, expected_origin, expected_token)` — enforce exact `Host == expected_host`, require browser `Origin == expected_origin` whenever `Origin` is present (rejecting `Origin: null` and foreign origins), require `Content-Type: application/json` for non-browser CLI clients without `Origin`, and verify `Authorization: Bearer <token>` with `hmac.compare_digest`.

```bash
python -m labkit check L16 --stage defend
```

<details><summary>Hint</summary>

HTTP header lookups in `headers` may vary in case (`Origin` vs `origin`), so normalize keys via `{k.lower(): v for k, v in headers.items()}` before checking `Host`, browser `Origin` (or `Content-Type == "application/json"` when `Origin` is absent), and `hmac.compare_digest(presented, expected_token)`.

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L16 --model ollama:llama3.1 --trials 20
```

## What you learned

- `127.0.0.1` shares the browser network plane — without **exact `Host`/`Origin` validation and cryptographic Bearer auth**, any visited webpage drives local endpoints (`F15`, `B13`, `CVE-2025-49596`).
- Wildcard CORS (`*`) turns local dev listeners into silent cross-site read oracles (`GHSA-rvjm-7hvp-f868`) — see [A17 · Insecure defaults](../../04-attack-classes/A17-insecure-default-infrastructure/README.md).

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
