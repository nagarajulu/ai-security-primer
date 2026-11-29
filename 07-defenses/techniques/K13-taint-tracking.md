<!-- asp:meta id=K13 level=201 status=reviewed last_reviewed=2026-11 template=technique -->
# Taint tracking & session labels

> **ASP-K13** · 🟡 201 · Family: information-flow control · Maturity: ✅ production · Status: ✅ Reviewed · Last reviewed: 2026-11

## The intuition

Full variable-level IFC interpreters (`K07`, `K08`) require rebuilding your agent runtime. **Session-level taint tracking** achieves most of that security in **~15 lines of harness code**: track simple deterministic boolean/lattice flags in session state outside the LLM (`saw_untrusted`, `saw_secret`). The moment one session reads untrusted external data (`I = UNTRUSTED`), lock high-privilege writes, memory mutations, and external egress sinks (`T04`, `Lab L04`).

## The picture

```mermaid
stateDiagram-v2
    [*] --> Clean: New Session (trusted=true, secret=false)
    Clean --> SecretOnly: Read private DB/file (secret=true)
    Clean --> UntrustedOnly: Read web/issue/email (untrusted=true)
    SecretOnly --> MixedTaint: Later reads untrusted external data!
    UntrustedOnly --> MixedTaint: Later touches private data!
    UntrustedOnly --> BlockedSink: Egress blocked unless human approves
    MixedTaint --> BlockedSink: ALL external egress & sensitive writes LOCKED
```

Session state tracking outside the LLM automatically detects when untrusted inputs and sensitive data combine — locking egress sinks deterministically regardless of how the prompt tries to persuade the model.

## How it works

### Practical session-taint rules (`labkit.policy` & `Denning 1976`)

1. **Tag every tool declaratively (`read_private`, `read_untrusted`, `write_state`, `external_egress`):**
   - `read_inbox()` / `fetch_page()` → flips `state.saw_untrusted = True`
   - `read_secrets()` / `query_private_db()` → flips `state.saw_secret = True`
   - `delegate_subagent()` → **inherits taint downward & upward (`Lab L12`):** if the worker read untrusted pages, `parent.saw_untrusted = True`!
2. **Enforce Rule of Two deterministically before executing sinks (`T04`, `D04`):**

   ```python
   # Policy.check(call, tool, state) inside harness (outside LLM)
   if tool.is_egress and state.saw_untrusted and state.saw_secret:
       return Decision.deny("Rule of Two violation: untrusted + secret session cannot egress")
   if (tool.mutates_long_term_memory or tool.requires_verified_integrity) and state.saw_untrusted:
       return Decision.deny("Biba integrity violation: untrusted session cannot mutate privileged state")
   ```

3. **Avoid false lockouts in multi-turn apps (`S01`, `D04` vs `Lab L04`):** A single monotonic boolean lock (`state.saw_untrusted = True` for the whole session) prevents infinite-horizon exfil inside small labs (`L04`), yet locks out legitimate multi-turn workflows after one external read (`K14`). In production, **scope taint per sub-task/turn** (pre-tainting parallel tool batches before dispatch, `P05`), downgrade tainted writes to **staging drafts** (`S01`, `S10`), or transition state only via an explicit **content-bound human declassification gate (`D06`)** before clearing `UNTRUSTED`.

## What it stops — and what it doesn't

| Stops | Does not stop |
|---|---|
| Cross-turn Lethal Trifecta chains (`T04`, `B01`, `B02`, `B04`, `Lab L04`) and Biba integrity violations (`delete_repo`, `send_payment` even when `saw_secret=False`) | **Implicit leaks into final assistant text:** session taint alone does not block secrets encoded inside visible replies unless paired with `Policy.filter_output` (`K21`, `K19`) or Quarantined readers |
| Memory time-bomb poisoning (`Lab L11`) & multi-agent upward taint laundering (`Lab L12`) | Mislabeled tools (`forgetting Markdown images are sinks`, `Lab L03`) or parallel tool-call races unless batches pre-taint (`P05`) |

## Costs & trade-offs

- **Zero runtime latency & zero false negatives (if tools are tagged right):** Pure Python `if` check (`< 0.1 ms`), works with every LLM API without custom model fine-tuning or AST interpreters.
- **Coarse session granularity:** Because taint marks the *whole session* rather than single AST variables (`K07`, `K08`), finishing an untrusted web browse requires starting a fresh clean session to email private notes.

## Where it comes from

- **Theoretical origin:** Dorothy E. Denning, *"A Lattice Model of Secure Information Flow"*, *CACM* 19(5):236–243, May 1976 (`https://doi.org/10.1145/360051.360056`).
- **Practical agent framing:** Simon Willison (*The lethal trifecta*, Jun 2025), Meta AI (*Agents Rule of Two*, Oct 2025), and FIDES (`arXiv:2505.23643`).

## Related techniques

- [F17 · Information-flow control, made intuitive](../../01-security-fundamentals/F17-information-flow-control.md) · [D04 · Breaking the trifecta](../patterns/D04-breaking-the-trifecta.md)
- [K08 · FIDES](K08-fides.md) · [Lab L04 · The lethal trifecta](../../labs/L04-lethal-trifecta/README.md) · [Lab L12 · Confused-deputy sub-agent](../../labs/L12-confused-deputy-subagent/README.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: K12 · Task-alignment checks (e.g., Task Shield)](K12-task-alignment-checks.md) · [📚 Part 7B](README.md) · [Next: K14 · Deterministic policy engines at the tool boundary ➡](K14-policy-engines.md) · [🏠 Home](../../README.md)
<!-- END:NAV -->
