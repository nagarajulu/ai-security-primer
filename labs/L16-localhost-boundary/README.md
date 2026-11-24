<!-- asp:meta id=L16 status=planned template=lab -->
# L16 · Localhost is not a boundary

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: A17, F15

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Drive an unauthenticated local tool server cross-origin |
| 🛡️ **Fix** | Origin checks + per-session token |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
python -m labkit run L16
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python -m labkit check L16 --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python -m labkit check L16 --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L16 --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
