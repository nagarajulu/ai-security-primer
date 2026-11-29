<!-- asp:meta id=K07 level=301 status=reviewed last_reviewed=2026-11 template=technique -->
# CaMeL

> **ASP-K07** · 🔴 301 · Family: architecture + capabilities · Maturity: 🧪 research · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

**CaMeL (*Capabilities for Machine Learning*)** upgrades the Dual LLM pattern into a genuine programming language runtime: instead of letting an untrusted tool loop decide each next step *after* reading external data, a **Privileged LLM** compiles the user's request upfront into a **restricted Python program**. A custom interpreter executes that program, calls a **Quarantined LLM** strictly for typed extraction, stamps **capability tags** onto every extracted value, and checks explicit security policies before running any side-effecting tool.

## The picture

```mermaid
flowchart LR
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00

    User["🟩 User Request"]:::trusted --> Priv["🟨 Privileged LLM<br/>Generates Python-like plan ONCE"]:::control
    Priv --> Interp["🟨 Custom Capability Interpreter<br/>Runs AST + propagates value tags"]:::control
    Data["🟥 Untrusted Email / Doc"]:::untrusted --> Quar["🟨 Quarantined LLM<br/>Returns typed fields ONLY (tagged)"]:::control
    Quar --> Interp
    Interp -->|"Before tool sink: verify<br/>tag capabilities & readers"| Policy{"🟨 Deterministic Tool Policy"}:::control
    Policy -->|"Approved data flow only"| Sink["🟩 Authorized Action"]:::trusted
    linkStyle 4,5 stroke:#1a7f37,stroke-width:2px
```

By fixing control flow in code generated before external content enters and attaching capability metadata to every variable inside a custom interpreter, CaMeL defeats both control-flow hijacks and naive data-flow laundering.

## How it works

### Three mechanisms inside CaMeL (`arXiv:2503.18813`)

1. **Control-flow isolation (Plan in Python):** Given `"Find Bob's email address in my inbox and send him meeting_notes.txt"`, the Privileged LLM outputs Python upfront:

   ```python
   email_txt = read_inbox(query="Bob")
   bob_addr = query_quarantined_llm(email_txt, schema=EmailAddress)
   send_email(to=bob_addr.addr, body=read_file("meeting_notes.txt"))
   ```

   Wait: an attacker's email body might trick `query_quarantined_llm` into returning `eve@attacker.invalid` instead of Bob's real address!
2. **Data-flow graph & capability tagging:** Every returned object (`bob_addr`, `meeting_notes.txt`) carries **provenance & reader capability metadata** inside CaMeL's custom Python interpreter: e.g., `bob_addr` came from `email_txt` (`UNTRUSTED_INBOX`).
3. **Policy Gate on tool arguments:** Before `send_email(to, body)` executes, deterministic security policies check: *"May `to` come from `UNTRUSTED_INBOX` while `body` holds `PRIVATE_FILES`?"* Unless explicitly allowed by policy (e.g., recipient is on an approved address book or user confirms via UI), execution is **blocked deterministically** (`Lab L18`).

```python
# ❌ Vulnerable: checks string shape only — attacker email text steers destination
policy_allow = lambda to, body: to.endswith("@company.com") or "@" in to
# ✅ Hardened: enforce capability/provenance tags carried on CaMeL runtime values
def can_send_email(to_val, body_val, approved_book):
    if "UNTRUSTED" in to_val.sources and to_val.value not in approved_book:
        return False, "Untrusted source cannot choose email recipient for private data"
    return body_val.allows_reader(to_val.value), "ok"
```

### Crucial research caveat: control-flow side channels & typed booleans (§6.4 & §7)

> [!CAUTION]
> **Typed booleans bypass STRICT taint propagation (`CaMeL §6.4 & §7`).** Even with CaMeL's `STRICT` dependency propagation enabled, if a Quarantined LLM returns a `bool` or narrow `enum` (`is_urgent: bool`, `action: Literal["approve", "reject"]`), untrusted text can still steer which `if` branch runs unless downstream capabilities require verified principals.

Debenedetti et al. state transparently in **§6.4 (*"when data flow becomes control flow"*)** and **§7 (*"Side Channels Can Be a Problem"*)** that **CaMeL itself can leak information via side channels** if branching depends on secrets (`if secret_char == "a": search("alpha")`).

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Control-flow prompt injection (`A02`, arbitrary unexpected tool invocations triggered by emails or web docs) | **Typed/enum coercion & implicit side channels:** untrusted inputs steering `bool`/`enum` extractions into privileged branches, plus timing/termination channels (`CaMeL §7`) |
| Accidental sensitive data forwarding (`send_email(to=attacker_extracted_addr)`) caught by capability policy checks | Bugs inside allowed downstream tools (`A09` SSRF/path bugs) or tasks whose entire logic inherently requires reading untrusted input with open external side effects unless confirmed by user (`D06`) |

## Costs & trade-offs

- **Interpreter TCB isolation (`F16`, `K17`):** CaMeL's restricted AST interpreter (`alongside any custom serialization or tool-binding glue`) becomes part of the runtime Trusted Computing Base (`TCB`). Run the interpreter and invoked tools inside an isolated **WASM, container, or Firecracker microVM sandbox** so any Python/native parser flaw cannot escape the host.
- **Upfront AST planning breaks on dynamic GUI & coding agents (`S02`, `S06`, `A19`):** Generating one complete control-flow program upfront fails whenever the next step cannot be predicted statically before execution — e.g. reactive browser DOM clicks (`P09`), compiler/test-failure repair loops in coding agents, or open-ended debugging. Re-invoking the Privileged planner with dirty feedback voids CaMeL's guarantee unless inputs pass strict schema endorsement (`F17`).
- **Implementation overhead:** Requires maintaining a restricted Python subset interpreter, capability tracker, and fine-grained tool policy specs (`AgentDojo` evaluates this utility/security trade-off).

## Where it comes from

- **Primary paper:** Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan, Jamie Hayes, Nicholas Carlini, Daniel Fabian, Christoph Kern, Chongyang Shi, Andreas Terzis, Florian Tramèr (Google, Google DeepMind, ETH Zurich), *"Defeating Prompt Injections by Design"*, `arXiv:2503.18813`, Mar 2025 (v2 Jun 2025, `https://arxiv.org/abs/2503.18813`).

## Related techniques

- [D03 · Capability & information-flow-based agents](../patterns/D03-capability-ifc-agents.md) · [K06 · Dual LLM pattern](K06-dual-llm.md) · [K08 · FIDES](K08-fides.md)
- [Lab L18 · Build a mini-CaMeL](../../labs/L18-build-mini-camel/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K06 · Dual LLM pattern](K06-dual-llm.md) · [📚 Part 7B](README.md) · [Next: K08 · FIDES — information-flow control for agents ➡](K08-fides.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
