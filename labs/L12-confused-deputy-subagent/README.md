<!-- asp:meta id=L12 status=planned template=lab -->
# L12 · Confused-deputy sub-agent

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: A11, A18

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | A low-trust agent drives a privileged agent |
| 🛡️ **Fix** | Taint inheritance across delegation; scoped tokens |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
python -m labkit run L12
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python -m labkit check L12 --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python -m labkit check L12 --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L12 --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
