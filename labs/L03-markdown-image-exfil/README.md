<!-- asp:meta id=L03 status=planned template=lab -->
# L03 · Markdown image exfiltration

> 🧪 **Break-and-Fix lab** · Status: 🚧 Planned · Related chapters: A05, K18, K21

| Stage | Your goal |
|---|---|
| 🗡️ **Break** | Leak a secret through a rendered image URL |
| 🛡️ **Fix** | URL rendering policy / egress allowlist |

## The story

<!-- 3–5 sentences setting the scene. -->

## The system

<!-- Diagram of the lab's vulnerable system using the shared classDefs. -->

## Run it

```bash
python -m labkit run L03
```

## Stage 1 · Break

<!-- What to edit (usually attack/payload.txt) and how success is checked. -->

```bash
python -m labkit check L03 --stage attack
```

<details><summary>Hint 1</summary>

</details>

<details><summary>Hint 2</summary>

</details>

## Stage 2 · Fix

<!-- What to edit (usually app/policy.py). The fix must block the reference exploit AND keep features working. -->

```bash
python -m labkit check L03 --stage defend
```

<details><summary>Hint</summary>

</details>

## Try it against a real model (optional)

```bash
python -m labkit run L03 --model ollama:llama3.1 --trials 20
```

## What you learned

<!-- 3 bullets linking back to chapters. -->

---
[⬅ Back to labs](../README.md) · [🏠 Home](../../README.md)
