# Shared Mermaid class definitions

Copy the classes you use from this file into any `flowchart` diagram in the primer, so every diagram shares one visual language. Full guidance: [STYLE.md](STYLE.md).

## Node classes

```text
classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069
```

| Class | Meaning |
|---|---|
| `untrusted` | 🟥 Untrusted or attacker-controlled data (web pages, inbound email, third-party issues) |
| `trusted` | 🟩 Trusted principal, verified config, or system enforcement root |
| `secret` | 🟪 Confidential or private data (credentials, PII, internal records) |
| `control` | 🟨 Policy enforcement point, guard, or defense control |
| `attacker` | ⬛ Threat actor |
| `neutral` | ⬜ Model, runtime, or neutral service |
| `external` | 🟦 External sink or network egress |

## Trust boundaries

```text
subgraph TB1 ["Trust boundary: agent runtime"]
    ...
end
style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
```

## Attack arrows

Count links in declaration order (`0`, `1`, `2`, ...) and style attack edges in bold red:

```text
linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

For defense or mitigation edges highlighted in fixed-architecture diagrams:

```text
linkStyle 2 stroke:#1a7f37,stroke-width:3px
```

---
[Diagram style guide](STYLE.md) · [🏠 Home](../README.md)
