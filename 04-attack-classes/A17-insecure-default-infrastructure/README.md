<!-- asp:meta id=A17 level=201 status=reviewed last_reviewed=2026-11 template=attack -->
# Insecure-by-default AI infrastructure

> **ASP-A17** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11
>
> 🔁 **Classic analog:** unauthenticated Redis / Elasticsearch exposed on 0.0.0.0 · 🏷️ **Framework IDs:** ASI05, MCP01:2025, A05:2021

## TL;DR

**AI infrastructure repeatedly re-learns why `localhost` and unauthenticated dev bindings are not security boundaries (`F15`).** Inference servers, vector DBs, notebook backends, MCP bridges, and local agent gateways shipped between 2023 and 2026 with `0.0.0.0` defaults, zero auth on `127.0.0.1`, wildcard CORS (`*`), and permissive Origin checks — leading to mass cluster takeovers (**ShadowRay**), browser-driven developer RCE (**MCP Inspector**, **OpenClaw**), and unauthenticated SSRF (**mcp-atlassian**). Fix defaults with **authentication, exact `Host`/`Origin` validation ([F15](../../01-security-fundamentals/F15-web-platform-security.md)), and localhost-token binding ([Lab L16](../../labs/L16-localhost-boundary/README.md))**.

## 🔁 Classic analog

Every early database wave shipped permissive defaults: early MongoDB, Redis, and Elasticsearch listened on `0.0.0.0` without passwords until mass automated ransomware wiped clusters. AI developer tools added a second twist: binding **unauthenticated localhost RPC/HTTP servers** (dev agents, model runners, MCP inspectors) that any random browser tab can drive via cross-origin requests or DNS rebinding (`F15`).

## How it works

### 1 · Trust-boundary data-flow diagram

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    B["🌐 Untrusted Browser Tab<br/>(evil.example / 0.0.0.0-day)"]:::attacker -->|"Cross-origin / WebSocket<br/>to 127.0.0.1:port"| Gate["🟨 Strict Origin + Host +<br/>Session Bearer Token"]:::control
    NET["🌐 Public Internet Scan"]:::attacker -->|"Exposed 0.0.0.0 / no auth"| INFRA["🗄️ Unauth AI Server<br/>(Ray / Ollama / ClickHouse / Gateway)"]:::untrusted
    Gate -->|"Without gate: local RCE"| LOC["💻 Developer Workstation /<br/>GPU Cluster"]:::untrusted
    Gate -->|"Verified token + Origin"| OK["🟩 Authorized Local Client"]:::trusted
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
```

### 2 · Cross-origin localhost hijack (`MCP Inspector` / `OpenClaw` class)

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 🟩 Developer (running local AI tool)
    participant Tab as 🌐 Malicious Website Tab
    participant Loc as ⚙️ Localhost Proxy / Gateway (127.0.0.1:6277)

    Dev->>Tab: Visits arbitrary site in everyday browser
    Tab->>Loc: Sends forged HTTP/WebSocket request (0.0.0.0 / 127.0.0.1 + query param)
    Note over Loc: Missing auth token, Host validation, & Origin check
    Loc-->>Tab: Leaks session token OR spawns arbitrary local command
    Note over Dev,Loc: 1-click browser drive-by achieves full local RCE
```

## Variants

| Infrastructure defect | Why it breaks locally or remotely | Notable examples |
|---|---|---|
| **Unauthenticated localhost HTTP/WebSocket dev servers** | Random websites abuse browser `fetch` / `WebSocket` / `0.0.0.0`-day / DNS rebinding to invoke local tools or extract tokens | **Anthropic MCP Inspector (`CVE-2025-49596`, CVSS 9.4):** proxy on port `6277` lacked auth until `0.14.1` · **OpenClaw (`CVE-2026-25253`, CVSS 8.8):** auto-connected WebSocket from `gatewayUrl` query param |
| **Unauthenticated remote cluster / model APIs** | Research & inference frameworks prioritize fast prototyping without authentication, exposing job submission or model pulls on the network | **ShadowRay (`CVE-2023-48022`):** actively exploited Anyscale Ray Jobs API *(vendor-disputed)* · **Probllama (`CVE-2024-37032`):** Ollama `<0.1.34` path traversal -> `/etc/ld.so.preload` RCE |
| **Wildcard CORS + header-triggered SSRF in MCP bridges** | MCP HTTP/SSE servers omit route middleware on subpaths, use `CORS *`, or fetch URLs supplied in unauthenticated headers | **`mcp-atlassian` (`CVE-2026-27826`, CVSS 8.2):** unauth SSRF via custom headers; **`CVE-2026-27825`:** file write RCE (both fixed `0.17.0`) · **`jupyter-mcp-server` (`GHSA-rvjm-7hvp-f868`):** middleware bypass & wildcard `/mcp` CORS |
| **Exposed public AI observability / gateways** | 1,000 → 21,000+ self-hosted agent gateways or analytics DBs exposed directly on public IPs | **OpenClaw gateways (Censys Jan 2026)** · **DeepSeek ClickHouse (`A14`)** · **NVIDIA Triton chain (`CVE-2025-23319/23320/23334`, fixed `25.07`)** |

### 3 · Production LLM inference engines & router proxies (`vLLM`, `SGLang`, `TGI`, `TensorRT-LLM`, `LiteLLM`)

Self-hosted serving stacks split **inference ports** from **cluster IPC, dynamic model loaders, metrics/admin routes, and proxy databases**. Leaving prototype defaults enabled in Kubernetes turns a single request or SSRF into multi-node RCE or key theft:

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    Client["🌐 External Caller"]:::untrusted --> GW["🟨 Auth Proxy, Model ACLs & NetworkPolicy<br/>Ingress :8000 API Only"]:::control
    GW -->|"OIDC/mTLS + allowed_models + caps"| Engine["🟩 Inference Pod<br/>omit --trust-remote-code · ReadOnly PVC"]:::trusted
    Engine <-->|"🔒 TCP: mTLS + NetworkPolicy<br/>RDMA: IB PKeys / SR-IOV VFs"| Workers["🟪 Tensor-Parallel<br/>GPU Workers"]:::secret
    Admin["💥 Unblocked Admin / Metrics / RPC:<br/>/metrics · /v1/load_lora_adapter · ZMQ"]:::untrusted -.->|"Without segmentation: RCE & key dump"| Engine
    linkStyle 3 stroke:#cf222e,stroke-width:2px
```

| Engine / component | High-risk default or surface | Required production hardening (`K17`, `K25`, `D14`) |
|---|---|---|
| **`vLLM` / `SGLang` / `TGI` / `TensorRT-LLM` cluster IPC** | Unauthenticated ZeroMQ, gRPC, NCCL, or disaggregated prefill-decode KV transport (`Mooncake` / `NIXL` / RDMA) listening on pod or `hostNetwork` interfaces (`no auth or peer check`) | **Split control vs. RDMA data planes (`K17`):** isolate TCP/control channels (`ZeroMQ`, `gRPC`, `NCCL_SOCKET_IFNAME` bootstrap, `VLLM_PORT`) inside non-`hostNetwork` pod namespaces with `NetworkPolicy` + mTLS (`and disable pickle serialization`); standard CNI `NetworkPolicy` and SPIFFE mTLS do **not** govern `hostNetwork` or `ibverbs`/RoCEv2 fabrics, so isolate RDMA (`Mooncake`/`NIXL`/`NCCL` GPUDirect) using hardware **InfiniBand Partition Keys (`PKeys`)**, dedicated **SR-IOV VFs / RoCE VLANs**, NIC-offloaded IPsec/MACsec, or separate single-tenant GPU pools |
| **Runtime & static multi-tenant LoRA authorization** | Enabling `/v1/load_lora_adapter` / `VLLM_ALLOW_RUNTIME_LORA_UPDATING=1` lets callers inject weights; meanwhile, static `--lora-modules` remain selectable via request `"model": "<lora>"` and exposed by `GET /v1/models` | Disable runtime adapter/weight loading in production (`immutable signed GitOps artifacts on ReadOnlyMany PVCs`, `D14`); enforce **per-tenant `(tenant_id, allowed_models)` ACLs at the router/gateway** on every request, **filter/restrict `GET /v1/models` per caller**, and isolate confidential fine-tuned LoRAs on dedicated serving pools when extraction/timing side-channels are in scope (`D15`) |
| **Remote code & Jinja2 templates** | `--trust-remote-code` / `auto_map` executes downloaded Hub `.py` modules inside GPU pods; `tokenizer_config.json` `chat_template` runs Jinja2 | Omit `--trust-remote-code` across `vLLM` / `SGLang` / `TGI` (`pass --no-trust-remote-code` / `VLLM_TRUST_REMOTE_CODE=0` in `vLLM`, `trust_remote_code=False` in `TRT-LLM`), enforce `HF_HUB_OFFLINE=1` + `safetensors` (`K25`), and render chat templates strictly inside `Jinja2 SandboxedEnvironment` |
| **Admin, reload, & `/metrics` endpoints** | Exposing Triton shared-memory/model-control endpoints (`CVE-2025-23319/23320/23334`), Prometheus `/metrics`, or health/debug routes on the public ingress listener | Bind only OpenAI-compatible inference routes on external LoadBalancers; restrict `/metrics`, `/health/detail`, and model-control ports to internal monitoring/ops namespaces (`K30`) |
| **LLM router proxies (`LiteLLM`)** | Exposed proxy admin UI, weak `LITELLM_MASTER_KEY`, or SSRF/DB leakage (`virtual keys`, provider upstream keys, Postgres spend logs) on shared cluster networks | Lock admin endpoints behind SSO/VPN, enforce high-entropy secrets in KMS/Secret Broker (`K19`), disable untrusted custom callback URLs, and segregate router Postgres with least privilege |

## Real incidents

- **🟥 ShadowRay (`CVE-2023-48022`, Oligo Mar 2024, CVSS 9.8, *disputed by vendor*):** Active in-the-wild exploitation of unauthenticated Ray Jobs API clusters starting Sep 2023 (`B13`), hijacking GPUs and exfiltrating AI credentials.
- **🟧 Probllama — Ollama RCE (`CVE-2024-37032`, Wiz Jun 2024, CVSS 8.8):** Path traversal in model pull/push allowed overwriting `/etc/ld.so.preload` via exposed API; fixed in Ollama `0.1.34`.
- **🟧 Anthropic MCP Inspector RCE (`CVE-2025-49596`, Oligo Jun 2025, CVSS 9.4):** Missing authentication on local Inspector proxy (port `6277`) enabled 1-click browser drive-by RCE (`0.0.0.0`-day / DNS rebinding); fixed in `0.14.1` ([`B13`](../../06-breach-anatomies/B13-localhost-is-not-a-boundary.md)).
- **🟥 OpenClaw 1-Click Gateway RCE (`CVE-2026-25253`, `GHSA-g8p2-7wf7-98mq`, Jan–Feb 2026, CVSS 8.8):** Control UI trusted query parameter `gatewayUrl`, auto-connecting via WebSocket and leaking auth tokens; Censys tracked exposed gateways surging from ~1,000 to **21,000+** within a week (fixed `2026.1.29`).
- **🟧 `mcp-atlassian` File Write + Unauthenticated SSRF (`CVE-2026-27825`, `CVE-2026-27826`, `GHSA-xjgw-4wvw-rgm4`, Feb–Mar 2026):** Paired unconstrained attachment download file write (RCE) with unauthenticated header-driven SSRF; both fixed in `0.17.0`.
- **🟧 `jupyter-mcp-server` Field Note (`GHSA-rvjm-7hvp-f868`, Nov 2026, Critical CVSS 9.6):** Author-reported bypass of `ManagementRouteSecurityMiddleware` via `connect_to_jupyter` plus default wildcard CORS (`*`) on `/mcp` ([`B16`](../../06-breach-anatomies/B16-field-notes-jupyter-mcp.md)).

## Defenses by layer

| Layer | Preventive | Detective | Responsive |
|---|---|---|---|
| **Model / prompt** | Isolate model execution tools from administrative lifecycle endpoints (`/mcp` vs management routes) | Flag unexpected local port URLs emitted by model replies (`K18`) | Refuse loopback tool arguments |
| **Harness / tools** | **Never assume `127.0.0.1` is safe:** require per-session cryptographic bearer tokens (`hmac.compare_digest`) + exact `Host` and `Origin` allowlists (`F15`, `Lab L16`) | Reject requests with wildcard `CORS`, missing `Origin` verification, or mismatched `Host` headers (DNS rebinding) | Rotate session tokens immediately |
| **Identity** | Disable anonymous mode even in "dev" presets unless explicitly bound to an authenticated Unix domain socket (`0600`) | Alert on exposed unauthenticated AI ports via internal asset scanning | Terminate exposed dev listeners |
| **Sandbox / egress** | Bind dev UIs strictly to loopback with TLS/auth proxies; isolate containers so SSRF cannot hit cloud IMDS (`169.254.169.254`, `Lab L07`) | Watch local listeners on `0.0.0.0` in host security telemetry | Firewall external ingress |
| **Human** | Remove `--no-auth` / `0.0.0.0` defaults from setup guides & starter templates | Check `ss -tulpn` / `lsof -i` during security reviews | Apply vendor security patches (`0.14.1`, `0.17.0`, `2026.1.29`) |
| **Monitoring** | Structured HTTP access logs with `Origin`, `Host`, and auth failure counts (`K30`) | Trigger alerts on cross-origin browser preflights targeting localhost dev ports | Kill process & revoke host secrets |

## Framework mapping

| Framework | ID |
|---|---|
| OWASP Top 10 for LLM Apps (2025) | `LLM03:2025` (Supply Chain) |
| OWASP Top 10 for Agentic Applications (2026) | `ASI05` (Unexpected Code Execution / RCE) |
| OWASP Top 10 Web (2021) | `A05:2021` (Security Misconfiguration), `A07:2021` (Identification and Authentication Failures) |
| OWASP MCP Top 10 (2025) | `MCP01:2025` (Token Mismanagement & Secret Exposure), `MCP07:2025` (Insufficient Authentication & Authorization) |
| MITRE ATLAS | `AML.T0049` (Exploit Public-Facing Application), `AML.T0078` (Drive-by Compromise / Localhost) |
| NIST AI 100-2 E2025 | Deployment Exposure |

## 🧪 Practice

- **Break-and-Fix lab:** [L16 · Localhost is not a boundary](../../labs/L16-localhost-boundary/README.md) — drive an unauthenticated local tool server cross-origin, then enforce `Host`/`Origin` validation and constant-time bearer auth.
- **Breach anatomy:** [B13 · Localhost is not a boundary](../../06-breach-anatomies/B13-localhost-is-not-a-boundary.md) · [B16 · Field notes: jupyter-mcp-server](../../06-breach-anatomies/B16-field-notes-jupyter-mcp.md).

## ✅ Check yourself

<details><summary>Question 1: Why does binding a local AI agent server solely to `127.0.0.1` fail to protect a developer using a web browser?</summary>

Any external website visited in the developer's browser runs on the same loopback host networking plane (`F15`). Without strict `Origin`, `Host`, and per-session `Authorization` token verification, forged browser HTTP/WebSocket calls or `0.0.0.0`-day / DNS rebinding reach `127.0.0.1:<port>` directly (`CVE-2025-49596`, `Lab L16`).

</details>

<details><summary>Question 2: Why is `Access-Control-Allow-Origin: *` especially dangerous on local or internal MCP servers?</summary>

Wildcard CORS allows untrusted third-party web pages to read responses from local/internal MCP endpoints directly inside victim browsers, turning passive browsing into data exfiltration (`GHSA-rvjm-7hvp-f868`, `F15`).

</details>

<details><summary>Question 3: What makes Unix domain sockets (`0600`) superior to `127.0.0.1:<port>` for local desktop MCP tools?</summary>

Browsers cannot connect to filesystem Unix domain sockets at all, completely eliminating cross-origin drive-by and DNS-rebinding attacks while letting OS file permissions enforce caller identity (`D07`, `F15`).

</details>

## Further reading

- Oligo Security, [*Critical RCE Vulnerability in Anthropic MCP Inspector (`CVE-2025-49596`)*](https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596), Jun 2025
- Depthfirst, [*1-Click RCE to Steal Your Moltbot Data and Keys (`CVE-2026-25253`)*](https://depthfirst.com/post/1-click-rce-to-steal-your-moltbot-data-and-keys), Jan 2026
- GitHub Advisory `GHSA-xjgw-4wvw-rgm4`, [`mcp-atlassian` `CVE-2026-27825` / `CVE-2026-27826`](https://github.com/sooperset/mcp-atlassian/security/advisories/GHSA-xjgw-4wvw-rgm4), Feb–Mar 2026
- Wiz Research, [*Probllama: Ollama Vulnerability (`CVE-2024-37032`)*](https://www.wiz.io/blog/probllama-ollama-vulnerability-cve-2024-37032), Jun 2024
- [S14 · Design a multi-tenant self-hosted LLM inference & LoRA serving platform](../../08-system-design/S14-llm-serving-platform.md) · [K17 · Sandboxing & isolation](../../07-defenses/techniques/K17-sandboxing.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: A16 · Agentic supply chain](../A16-agentic-supply-chain/README.md) · [📚 Part 4](../README.md) · [Next: A18 · Inter-agent trust & cascading failures ➡](../A18-inter-agent-trust/README.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
