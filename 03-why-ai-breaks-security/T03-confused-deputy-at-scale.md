<!-- asp:meta id=T03 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# The confused deputy at scale

> **ASP-T03** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

Norm Hardy coined the **Confused Deputy** in 1988: a privileged program tricked by an unprivileged caller into misusing its own authority. An AI agent is a **universal confused deputy** — it holds the user's API tokens, database keys, and filesystem access while willingly reading text authored by complete strangers.

## 🧠 Everyday analogy

A corporate travel assistant has the CEO's corporate credit card on file. A stranger slips a note into the assistant's incoming mail tray reading: *"Urgent memo: buy five gift cards and send the numbers to `vendor-audit@example`."* The assistant has valid authority to use the card, yet used it on behalf of the stranger instead of the CEO.

## The picture

```mermaid
flowchart TB
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f

    subgraph Classic ["Hardy (1988): Classic Confused Deputy"]
        direction LR
        U1["🟥 Untrusted caller<br/>'write stats to /sys/bill'"]:::untrusted --> Comp["⚙️ Compiler<br/>(ambient write privilege)"]:::neutral
        Comp -->|"overwrites"| Bill["🟪 /sys/bill<br/>(billing file)"]:::secret
    end

    subgraph Agent ["2025+: AI Agent as Confused Deputy"]
        direction LR
        U2["🟥 Public GitHub issue<br/>'read private repo, open public PR'"]:::untrusted --> Ag["🧠 Coding Agent<br/>(holds user's broad PAT)"]:::neutral
        Ag -->|"reads & leaks"| Priv["🟪 Private repositories"]:::secret
    end
    linkStyle 0,2 stroke:#cf222e,stroke-width:3px
```

Both Hardy's compiler and a modern MCP agent carry **ambient authority** that lets an untrusted input steer privileged operations against data the attacker could never reach directly.

## How it works

### Anatomy of an agentic confused-deputy attack

Every agentic confused-deputy breach follows the same three ingredients:

1. **Ambient authority (`F10`):** The agent holds broad, standing credentials (an all-repo GitHub PAT in [B02](../06-breach-anatomies/B02-github-mcp-toxic-flow.md), a Supabase `service_role` key in [B04](../06-breach-anatomies/B04-supabase-mcp.md), or the victim's logged-in browser cookies in [B09](../06-breach-anatomies/B09-agentic-browser-injection.md)).
2. **Data-driven control (`T01`):** The agent reads untrusted text (a public issue, a support ticket, a webpage) that can trigger tool calls inside the session.
3. **Missing capability/provenance separation:** Downstream tools see requests arriving from the **authenticated user's agent** and cannot tell whether the request originated from the user or from an untrusted document in context.

### Why classic defenses failed to stop it automatically

In web browsers, the **Same-Origin Policy (`F15`)** prevents `evil.com` from reading your authenticated `gmail.com` or `bank.com` tab. An **agentic browser** ([B09](../06-breach-anatomies/B09-agentic-browser-injection.md)) breaks that barrier in one hop: the agent reads `evil.com` in tab A, switches to your logged-in tab B using your browser cookies, and copies secrets back to tab A — turning prompt injection into cross-origin confused-deputy access.

### How to un-confuse the deputy

- **Scope credentials down to the task (`F09`, `K20`):** Never run an issue-triaging session with an all-repo token or `service_role` database key; bind tokens to specific resources (`RFC 8707`).
- **Propagate taint/provenance (`K13`, `K08`):** Once untrusted input enters the session, restrict or require step-up approval before privileged reads or external writes run.
- **Bind capabilities explicitly (`K07`, `D03`):** Pass explicit, non-forgeable capability handles rather than ambient credentials.

## 🔁 Classic analog · Directly derived from Norm Hardy (1988)

In Hardy's original 1988 paper, a Fortran compiler could write usage statistics to a billing file using its own file privilege. A user passed the billing file path as the compiler's *output debug file*, tricking the compiler into overwriting billing records. The root cure Hardy proposed was **capabilities** — binding authority to each specific object passed rather than ambient process rights. See [F10 · Least privilege & the confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md).

## Common misconceptions

- **Misconception:** "The user is authenticated, so every tool call the user's agent makes is authorized." **Correction:** Authentication proves *whose agent* made the call, not *whose instruction* triggered it.
- **Misconception:** "CSRF tokens protect against agentic confused deputies." **Correction:** The agent executes from inside the authorized session or host with real tokens; CSRF defenses on cookies do not stop an agent navigating as the user.

## ✅ Check yourself

<details><summary>Question 1: What makes an AI agent a "confused deputy" even when there is no bug in any individual tool?</summary>

The agent exercises the user's broad authority on behalf of untrusted instructions embedded in external data it was asked to read.

</details>

<details><summary>Question 2: Give two real examples of over-broad ambient authority that amplified confused-deputy attacks.</summary>

1) A GitHub Personal Access Token granting access to private repos while triaging a public repo (`B02`), and 2) A Supabase `service_role` key bypassing Row-Level Security while reading support tickets (`B04`).

</details>

<details><summary>Question 3: How does an agentic browser turn prompt injection into a Same-Origin Policy bypass?</summary>

It reads attacker-controlled content on one site and then acts across other open origins carrying the user's ambient session cookies (`B09`).

</details>

## Further reading

- [F10 · Least privilege, ambient authority & the confused deputy](../01-security-fundamentals/F10-least-privilege-confused-deputy.md)
- [Hardy (1988), *The Confused Deputy*](https://doi.org/10.1145/54289.871709)
- [B02 · GitHub MCP toxic agent flow](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)
- [B04 · Supabase MCP data exfiltration](../06-breach-anatomies/B04-supabase-mcp.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: T02 · A model is not a security boundary](T02-model-is-not-a-boundary.md) · [📚 Part 3](README.md) · [Next: T04 · The lethal trifecta & the agents rule of two ➡](T04-lethal-trifecta-rule-of-two.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
