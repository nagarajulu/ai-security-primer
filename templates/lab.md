<!-- asp:meta id={{ID}} status=planned last_reviewed=never template=lab -->
# {{ID}} · {{TITLE}}

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: {{CHAPTERS}}

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | {{BREAK}} |
| 🛡️ **Fix** | {{FIX}} |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
cd labs
python3 -m labkit run {{ID}}
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python3 -m labkit check {{ID}} --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python3 -m labkit check {{ID}} --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python3 -m labkit run {{ID}} --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to {{PART_TITLE}}]({{PART_INDEX}}) · [🏠 Home]({{ROOT}}README.md)
