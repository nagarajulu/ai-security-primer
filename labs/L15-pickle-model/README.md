<!-- asp:meta id=L15 status=planned template=lab -->
# L15 · Pickle model code execution

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: M05, K25

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | A malicious model file runs code on load |
| 🛡️ **Fix** | Safe format + allowlisted loader |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
python -m labkit run L15
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python -m labkit check L15 --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python -m labkit check L15 --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L15 --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
