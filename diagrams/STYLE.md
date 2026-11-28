# Diagram style guide

Diagrams are the heart of this primer. Every concept page has at least one original diagram, and every breach anatomy has three. A consistent visual language lets readers learn the colors once and read any diagram at a glance.

## Tools

| Use | Tool | Where it lives |
|---|---|---|
| Most diagrams (flows, sequences, state machines) | **Mermaid**, inline in the Markdown page | the page itself |
| Hero illustrations (~20: README map, lethal trifecta, agent DFD, attack-surface atlas, defense stack) | **Excalidraw**, saved as `.excalidraw.svg` with the scene embedded so anyone can reopen and edit it | `diagrams/excalidraw/` |
| Exports for the ebook / slides | SVG / PNG generated in CI | `diagrams/export/` (generated, not edited by hand) |

Do **not** use AI-generated raster images for technical diagrams. They can't be edited, often contain errors, and have unclear licensing.

## Color language

| Meaning | Color | Mermaid class |
|---|---|---|
| 🟥 Untrusted / attacker-controlled data | red | `untrusted` |
| 🟩 Trusted (user, system, verified) | green | `trusted` |
| 🟪 Secret / confidential data | purple | `secret` |
| 🟨 Control / policy enforcement point | amber | `control` |
| ⬛ Attacker | black | `attacker` |
| ⬜ Neutral component (model, service, tool) | grey | `neutral` |
| 🟦 External system / sink | blue | `external` |
| Trust boundary | red dashed box | `subgraph` + `boundary` style |
| Attack flow | bold red arrow | `linkStyle` (see below) |

The same palette meets **WCAG 2.1 AA text contrast (≥ 4.5:1)** and works in both light and dark mode on GitHub: use dark-enough fills (`#1a7f37` green, `#9a6700` amber) for white text, and give dark `attacker` nodes a visible `#8b949e` border so node outlines remain legible on `#0d1117` dark backgrounds.

## Shared Mermaid classes

Copy this block into any flowchart. Keep only the classes you use.

```text
classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
classDef attacker fill:#24292f,stroke:#000000,color:#ffffff
classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069
```

Trust boundary and attack-flow styling:

```text
subgraph TB1 ["Trust boundary: your laptop"]
  ...
end
style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4

%% make the Nth link (0-based) a bold red attack arrow
linkStyle 2 stroke:#cf222e,stroke-width:3px
```

## Example: the canonical agent data-flow diagram

```mermaid
flowchart LR
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef secret fill:#fbefff,stroke:#8250df,color:#512a97
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef external fill:#ddf4ff,stroke:#0969da,color:#0a3069

    User["👩‍💻 User"]:::trusted
    Atk["⬛ Attacker"]:::attacker
    Web["🌐 Web page / email / issue"]:::untrusted
    subgraph TB1 ["Trust boundary: agent runtime"]
        LLM["🧠 LLM"]:::neutral
        Gate["🛡️ Policy gate"]:::control
        Files["🗄️ Private files"]:::secret
    end
    Sink["📤 External API"]:::external

    User --> LLM
    Atk --> Web
    Web -->|"tool result"| LLM
    LLM --> Gate
    Gate --> Files
    Gate --> Sink
    style TB1 fill:none,stroke:#cf222e,stroke-width:2px,stroke-dasharray:6 4
    linkStyle 1,2 stroke:#cf222e,stroke-width:3px
```

## Diagram types per page template

| Template | Required diagrams |
|---|---|
| Concept | ≥1 that explains the idea (often a before/after or analogy picture) |
| Attack class | Trust-boundary DFD **and** an attack sequence diagram |
| Breach anatomy | (1) system context with trust boundaries · (2) attack sequence · (3) fixed architecture with the breaking control in amber |
| Technique | Where the technique sits in the flow, with the control in amber |
| Secure architecture case study | Naive design **and** hardened design |
| Lab | The lab's system, showing where the flag and the policy hook live |

## Writing rules

1. **One idea per diagram.** If you need two legends, split it.
2. **Label edges with verbs** (`reads`, `fetches`, `calls`, `sends`), not nouns.
3. **≤ 12 nodes** for flowcharts and **≤ 10 participants** for sequence diagrams.
4. **Use Part numbers on overview maps and step numbers on ordered flows:**
   - **Navigation & overview maps** (`README.md`, `001`, `003`, `004`): label boxes with `Part 1 ·`, `Part 2 ·`, … so readers can correlate overview diagrams directly to Parts.
   - **Sequential workflows, timelines & sequences**: use `autonumber` in sequence diagrams and `1 ·`, `2 ·`, … in ordered workflows so prose can cross-reference each step.
   - **Unordered parallel branches** (such as attack-tree `OR` leaves): omit artificial numbers unless prose correlates them 1:1.
5. **Keep concept diagrams self-contained in plain English** — avoid internal cross-reference codes like `(B04)` or `(F21)` inside concept diagram boxes so diagrams work standalone in slides and blog posts; put clickable links in the caption or table directly below. Reserve Part numbers and section ID ranges strictly for navigation roadmaps (`README.md`, `001`, `003`, `004`).
6. **Use emoji sparingly** as icons for actors (👩‍💻 user, ⬛ attacker, 🧠 model, 🗄️ data, 📤 egress, 🛡️ control).
7. **Quote labels** that contain punctuation: `A["fetch(url)"]`.
8. **No vendor logos.** Name products in text only where the incident requires it.
9. **Accessibility:** keep ≥ 4.5:1 text contrast on filled nodes (never `#000000` dark borders on `#24292f` nodes in dark mode), and follow every diagram with one sentence of prose that states its takeaway so screen-reader users get the point.

CI renders every Mermaid block on each pull request, so syntax errors are caught before merge.
