<!-- asp:meta id=F10 level=101 status=reviewed last_reviewed=2026-11 template=concept -->
# Least privilege, ambient authority & the confused deputy

> **ASP-F10** · 🟢 101 · Status: ✅ Reviewed · Last reviewed: 2026-11

## TL;DR

**Least privilege** means granting only the minimum permissions needed for the current task. When a program instead carries standing permissions (**ambient authority**) and acts on inputs from an untrusted caller, it becomes a **confused deputy** — exercising its own high privilege on behalf of an attacker who has none.

## 🧠 Everyday analogy

Suppose a building guard has a master key to every office (**ambient authority**). A visitor walks up and says, *"I dropped my notebook inside the Payroll Office, could you grab it for me?"* The guard isn't malicious — they just have the key and didn't verify whether the visitor is allowed into Payroll. The visitor is the attacker; the guard is the **confused deputy**.

## The picture

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97

    subgraph Bad ["Ambient authority -> Confused deputy"]
        direction LR
        Visitor["🟥 Untrusted input"]:::untrusted -->|"names target path / repo"| Dep["🧠 Privileged deputy<br/>(all-access key)"]:::control -->|"accesses"| Sec["🟪 Protected asset"]:::secret
    end

    subgraph Good ["Explicit least-privilege capabilities"]
        direction LR
        Visitor2["🟥 Untrusted input"]:::untrusted -->|"cannot select outside scope"| Gate["🟨 Scoped token<br/>(single task/repo only)"]:::control -->|"only permitted object"| Safe["✅ Bounded asset"]:::control
    end
    linkStyle 0,1 stroke:#cf222e,stroke-width:3px
    linkStyle 2,3 stroke:#1a7f37,stroke-width:2px
```

Replacing a single all-powerful ambient key with task-scoped capabilities prevents untrusted inputs from reaching unrelated confidential assets.

## How it works

### Norm Hardy's 1988 story

In 1988, operating-systems architect Norm Hardy described a real bug on the KeyKOS system:

1. A Fortran compiler (`COMP`) had special permission to write accounting records to a billing file (`/sys/bill`).
2. Users could pass a `-debug <filename>` argument telling `COMP` where to write compilation diagnostics.
3. A clever user passed `-debug /sys/bill` — causing `COMP` to overwrite the billing records using its own **ambient authority**.
4. **Why checks failed:** Checking "is `COMP` allowed to write `/sys/bill`?" returned `YES`! The compiler had permission, yet exercised it on behalf of an unprivileged caller.

### Hardy's cure: split authority into capabilities

Rather than granting `COMP` standing rights by identity (who am I?), pass explicit **capability objects** (here is a handle to ONLY the output file the caller actually owns). Without a handle to `/sys/bill`, `COMP` cannot overwrite it even if tricked.

### Applying least privilege systematically

| Dimension | Over-broad default | Least-privilege design |
|---|---|---|
| **Token scope** | Classic PAT covering all personal & org repos | Fine-grained token pinned to 1 repo, read-only (`B02`) |
| **Database role** | `service_role` bypassing Row-Level Security | Dedicated DB role enforcing RLS + read-only transactions (`B04`) |
| **Tool surface** | Generic `run_sql(query)` or `bash(cmd)` | Narrow typed actions (`get_order_status(order_id)`) (`D05`) |
| **Lifetime** | Non-expiring `.env` secret | Short-lived session token scoped to one task (`K20`) |

## 🤖 Why it matters for AI

- **Every tool-using agent is a deputy (`T03`):** The agent possesses credentials, file access, and network access while consuming untrusted inputs from emails, GitHub issues, web pages, and MCP tools.
- **Concrete breaches:**
  - In [B02 (GitHub MCP)](../06-breach-anatomies/B02-github-mcp-toxic-flow.md), a broad GitHub PAT turned an issue on a public repo into exfiltration of private repositories.
  - In [B04 (Supabase MCP)](../06-breach-anatomies/B04-supabase-mcp.md), `service_role` bypassed Row-Level Security so a support ticket could dump `integration_tokens`.

## Common misconceptions

- **Misconception:** "The user gave the agent permission, so least privilege doesn't apply." **Correction:** Users authorize the *task* ("triage this issue"), not *everything their account can touch* ("read private salary repos"). Scope permissions to the task.
- **Misconception:** "Checking *whose* API key is used stops confused deputies." **Correction:** Confused deputies occur *because* the legitimate key is checked — the key belongs to a privileged entity acting on untrusted instructions.

## ✅ Check yourself

<details><summary>Question 1: In Hardy's 1988 compiler example, why didn't standard file permissions stop the billing file overwrite?</summary>

Because the operating system checked whether the *compiler* was authorized to write the billing file (it was!), instead of checking whether the *caller's argument* carried authority to write that file.

</details>

<details><summary>Question 2: Define "ambient authority" in one sentence.</summary>

Ambient authority is permission a program or agent holds globally simply because of its identity or environment, usable on any target regardless of which input triggered the request.

</details>

<details><summary>Question 3: How would you apply least privilege to an agent summarizing public GitHub issues?</summary>

Give it a read-only token scoped strictly to that single public repository (never private repos, never write permissions to open PRs unless explicitly separated).

</details>

## Further reading

- [Norm Hardy (1988), *The Confused Deputy*](https://doi.org/10.1145/54289.871709)
- [T03 · The confused deputy at scale](../03-why-ai-breaks-security/T03-confused-deputy-at-scale.md)
- [B02 · GitHub MCP toxic agent flow](../06-breach-anatomies/B02-github-mcp-toxic-flow.md)
- [D05 · Least-privilege tool design](../07-defenses/patterns/D05-least-privilege-tool-design.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F09 · OAuth 2.x & OIDC for humans and machines](F09-oauth-oidc.md) · [📚 Part 1](README.md) · [Next: F11 · Reference monitors, complete mediation & TOCTOU ➡](F11-reference-monitors-toctou.md) · [🏠 Home](../README.md)
<!-- END:NAV -->
