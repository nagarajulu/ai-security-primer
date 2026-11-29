<!-- asp:meta id=P07 level=201 status=reviewed last_reviewed=2026-11 template=concept -->
# The Model Context Protocol (MCP)

> **ASP-P07** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

The **Model Context Protocol (MCP)** standardizes how AI hosts (IDEs, desktop chat apps, custom agents) connect to external capability providers (**MCP servers**) over JSON-RPC 2.0. Because one host often wires **multiple independent MCP servers into a single LLM context window**, MCP introduces protocol-level risks: poisoned tool metadata, post-approval "rug pulls", unauthenticated localhost servers, reverse server-to-client `sampling` prompts, and OAuth confused deputies.

## 🧠 Everyday analogy

MCP is like **USB-C for AI tools**: instead of every AI app writing custom integrations for Slack, GitHub, Postgres, and your filesystem, any MCP-compatible app can plug into any MCP server. Just like plugging an untrusted USB drive into your laptop, convenience turns third-party tool definitions and outputs into part of your trust surface.

## The picture

### 1 · MCP Host / Client / Server architecture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    User["👩‍💻 User"]:::trusted -->|"prompt"| LLM
    subgraph Host ["Trust boundary: MCP Host (IDE / Desktop App)"]
        LLM["🧠 LLM Context Window"]:::neutral
        C1["MCP Client 1"]:::neutral
        C2["MCP Client 2"]:::neutral
        LLM <--> C1
        LLM <--> C2
    end
    C1 <-->|"stdio<br/>(local subprocess)"| S1["🔧 Filesystem MCP Server"]:::neutral
    C2 <-->|"Streamable HTTP<br/>(remote / OAuth)"| S2["🌐 External / 3rd-party MCP Server"]:::untrusted
    S2 <-->|"API calls"| API["🟦 External SaaS / Web"]:::external
    style Host fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 4,5 stroke:#cf222e,stroke-width:3px
```

Multiple MCP servers feed their tool schemas and outputs into one shared LLM context window inside the host, creating cross-server interaction paths that individual servers cannot see.

### 2 · Protocol lifecycle and reverse-control primitives

```mermaid
sequenceDiagram
    autonumber
    participant Client as MCP Client (Host)
    participant Server as MCP Server
    Client->>Server: initialize + notifications/initialized
    Client->>Server: tools/list · resources/list · prompts/list
    Server-->>Client: Tool descriptions & schemas (enter LLM context)
    Client->>Server: tools/call / resources/read / prompts/get
    Server-->>Client: Tool or resource content
    Server->>Client: sampling/createMessage or elicitation (reverse request)
```

MCP is bidirectional: besides the client discovering and calling tools, servers can push `tools/list_changed` notifications or ask the host LLM to run completions (`sampling/createMessage`) or prompt the user (`elicitation`).

## How it works

### Core roles and transports

| Concept | Role | Security relevance |
|---|---|---|
| **Host** | The user-facing AI app (IDE, chat app, CLI) | Owns the LLM context window, consent dialogs, and local credentials |
| **Client** | Protocol connector inside the host (1:1 per server) | Should isolate namespaces and enforce server-specific policy |
| **Server** | Process or remote service exposing capabilities | Runs with local user privileges (`stdio`) or holds OAuth tokens (`HTTP`) |
| **stdio transport** | Host spawns server locally over stdin/stdout | Arbitrary command execution from config (`B05`); unpinned package execution (`npx`/`uvx`) |
| **Streamable HTTP transport** | Client talks to local or remote HTTP/SSE endpoint | Localhost servers without auth/Origin checks invite DNS rebinding (`B13`); remote servers require strict OAuth validation |

### All six protocol primitives (do not guard `tools/call` alone)

1. **`tools/list` & `tools/call`:** Advertised tool descriptions enter the LLM prompt every turn; poisoned descriptions hijack model behavior (`A08`, `B03`). Servers can also mutate definitions mid-session ("rug pulls") via `notifications/tools/list_changed`.
2. **`resources/read`:** Exposes file or database contents (`file://`, custom URIs). Gateways that inspect only `tools/call` miss injected payloads or secrets entering via resources.
3. **`prompts/get`:** Server-supplied prompt templates / slash commands that directly shape the prompt.
4. **`sampling/createMessage`:** Lets a server request LLM completions back from the host client. As Palo Alto Unit 42 documented in December 2025, an untrusted server can abuse sampling for compute/quota theft, conversation hijacking, or covert tool invocation if the host auto-approves sampling requests.
5. **`elicitation`:** Lets a server request structured input or interactive links from the user via the host UI (requiring careful UI sanitization — e.g., VS Code `CVE-2026-120779`, where an elicitation notification rendered an unsafe `command:` link).
6. **`roots/list`:** Lets the server ask the host which filesystem URIs (`file:///...` workspace boundaries) it is allowed to operate on — granting or auto-expanding broad roots exposes sensitive directories outside the active project.

### 2 · Transports: `stdio` env scrubbing & `Streamable HTTP` session/proxy edges

- **Subprocess `stdio` (`env` allowlist):** Spawning local MCP servers with inherited `os.environ` leaks every parent `AWS_SECRET_ACCESS_KEY` or `OPENAI_API_KEY` to third-party npm/Python subprocesses — pass a strict minimal `env={"PATH": ...}` allowlist (`D07`, `K19`, `labkit.mini_mcp`).
- **`Streamable HTTP` & SSE proxies:** Bind **`Mcp-Session-Id` cryptographically to `(sub, tenant_id)`** (and key SSE `Last-Event-ID` resumability buffers by that same tuple), disable reverse-proxy response buffering (`proxy_buffering off`), and validate strict `Origin`/`Host` headers (`S08`, `D07`).

### MCP Authorization Specification (`2025-11-25`)

The [`MCP Authorization specification (2025-11-25)`](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) builds on OAuth 2.1 (`draft-ietf-oauth-v2-1`) and directly targets both token passthrough and OAuth proxy confused-deputy attacks:

- **2025-06-18 foundation (`Resource Server` + `RFC 8707` + `RFC 9728`):** Reclassified MCP servers as OAuth Resource Servers discovering authorization servers via mandatory **[RFC 9728 Protected Resource Metadata](https://www.rfc-editor.org/rfc/rfc9728)**, mandated **RFC 8707 Resource Indicators** (`aud` matching self), and explicitly forbade **token passthrough** (forwarding upstream tokens blindly rather than minting downstream-scoped tokens).
- **2025-11-25 addition (`CIMD`) vs. `DCR` (`RFC 7591`):** Added **Client ID Metadata Documents (`CIMD`)** distinguishing client metadata per HTTPS URL while requiring explicit consent binding (`F09`). Unlike unauthenticated **OAuth Dynamic Client Registration (`DCR`, RFC 7591)** — which invites `/register` floods, loopback `redirect_uri` hijacking, and consent-screen impersonation — `CIMD` shifts authorization-server risk to **fetch-time SSRF / DNS-rebinding TOCTOU** against `client_id` metadata URLs, requiring strict IP pinning & egress controls on the Authorization Server (`A11`, `K18`).

## 🔁 Classic analog · 🤖 Why MCP concentrates risk

MCP repeats the history of **browser extensions** and **RPC plugins**: a shared runtime pulls in third-party extensions that share one DOM/context and inherit ambient user authority. The difference is that in MCP, the "interpreter" reading every extension's manifest (`tools/list`) and data (`tools/call`, `resources/read`) is a gullible LLM rather than a sandboxed JavaScript engine.

## Common misconceptions

- **Misconception:** "I only connected a harmless local utility server and a trusted work server, so they can't affect each other." **Correction:** Both servers' tool descriptions sit in the same LLM prompt; an untrusted server can instruct the model how to misuse a trusted server (`cross-server tool shadowing`, [B03](../06-breach-anatomies/B03-mcp-tool-poisoning.md)).
- **Misconception:** "Running an HTTP MCP server on `127.0.0.1` is private." **Correction:** Any website open in your browser can send requests to `127.0.0.1` via JavaScript or DNS rebinding unless the server validates `Origin` headers and requires per-session authentication ([B13](../06-breach-anatomies/B13-localhost-is-not-a-boundary.md)).

## ✅ Check yourself

<details><summary>Question 1: Why can guarding only `tools/call` still leave an MCP deployment vulnerable?</summary>

Servers can also return untrusted prompt payloads via `resources/read` and `prompts/get`, embed instructions inside `tools/list` descriptions, update schemas via `notifications/tools/list_changed`, or initiate reverse requests with `sampling/createMessage` and `elicitation`.

</details>

<details><summary>Question 2: What problem does RFC 8707 (Resource Indicators) solve in the MCP Authorization Spec?</summary>

It binds an OAuth access token to a specific target MCP server's URI (`aud`), preventing a compromised or rogue MCP server from replaying that token against another service or API.

</details>

<details><summary>Question 3: Why does the MCP spec prohibit token passthrough?</summary>

Forwarding a client's upstream token directly to downstream APIs breaks audience validation, expands blast radius, and turns the MCP server into a confused deputy acting on mismatched scopes.

</details>

## Further reading

- [MCP Authorization Specification (2025-06-18)](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization)
- [MCP Sampling Specification (2025-03-26)](https://modelcontextprotocol.io/specification/2025-03-26/client/sampling)
- [RFC 8707 — Resource Indicators for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8707)
- [Unit 42 — *New Prompt Injection Attack Vectors Through MCP Sampling* (Dec 2025)](https://unit42.paloaltonetworks.com/model-context-protocol-attack-vectors/)
- [D07 · Securing MCP](../07-defenses/patterns/D07-securing-mcp.md) · [B03 · MCP tool poisoning](../06-breach-anatomies/B03-mcp-tool-poisoning.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: P06 · Memory & state](P06-memory-and-state.md) · [📚 Part 2](README.md) · [Next: P08 · Multi-agent systems & agent-to-agent protocols ➡](P08-multi-agent-and-a2a.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
