<!-- asp:meta id=L14 status=planned template=lab -->
# L14 · Invisible Unicode smuggling

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: A03, K22

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Hidden tag characters carry instructions |
| 🛡️ **Fix** | Canonicalization + invisible-character stripping |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
python -m labkit run L14
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python -m labkit check L14 --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python -m labkit check L14 --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L14 --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
