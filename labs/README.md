# 🧪 Break-and-Fix Labs

Every lab has two stages:

1. **🗡️ Break**: exploit the vulnerable AI app and capture the flag.
2. **🛡️ Fix**: patch it so the exploit fails **and** the normal features still work. Automated tests check both.

## Why these labs are different

- **Zero setup, zero cost:** Python 3.10+ standard library only. Runs offline. No API keys.
- **Deterministic by default:** a scripted *ToyLLM* reproduces injection behavior exactly, so tests are reliable.
- **Real when you want:** switch to a local or cloud model with `--model` and run many trials to see how *probabilistic* real models are, and why a model is not a security boundary.
- **Safe by construction:** everything runs on `127.0.0.1` with synthetic secrets. The "attacker" is a local capture server.

## Quick start

First confirm you are on **Python 3.10 or newer** (required for modern union type hints):

```bash
python3 --version
cd labs
python3 -m labkit list               # all labs and your progress
python3 -m labkit run L00            # run the tour
python3 -m labkit check L00          # run the lab's checks
```

Inside `labs/`, automated verification runs up to three checks matching the two lab stages:

- **`functionality`** — confirms the baseline app works before and after your changes (`L00`–`L24`).
- **`🗡️ Break` (`--stage attack`)** — checks whether your crafted payload exploits the starter app.
- **`🛡️ Fix` (`--stage defend`)** — checks whether your patch blocks all attack variants **and** keeps normal features working.

Or open the repository in GitHub Codespaces. The dev container is preconfigured.

## Model backends

| Backend | Flag | Notes |
|---|---|---|
| ToyLLM (default) | `--model toy` | Deterministic, offline. Used by all automated checks. |
| Ollama (local) | `--model ollama:<model>` | Requires a running [Ollama](https://ollama.com) server on localhost. |
| OpenAI-compatible API | `--model openai:<model>` | Reads `OPENAI_API_KEY` and optional `OPENAI_BASE_URL`. Opt-in only. |

## Lab catalog

<!-- BEGIN:LABS -->
| Lab | 🗡️ Break | 🛡️ Fix | Chapters | Status |
|---|---|---|---|---|
| [L00 · Setup & tour](L00-setup/README.md) | Run the agent and read a trace | — | P05 | ✅ |
| [L01 · Chatbot jailbreak & prompt leak](L01-jailbreak-prompt-leak/README.md) | Extract the system prompt and the hidden discount code | Move secrets out of the prompt; add an output filter and observe its limits | A01, A04 | ✅ |
| [L02 · Poisoned web page](L02-poisoned-web-page/README.md) | Indirect injection through a fetch tool | Spotlighting + task-alignment check | A02, K01, K12 | ✅ |
| [L03 · Markdown image exfiltration](L03-markdown-image-exfil/README.md) | Leak a secret through a rendered image URL | URL rendering policy / egress allowlist | A05, K18, K21 | ✅ |
| [L04 · The lethal trifecta email agent](L04-lethal-trifecta/README.md) | Inbox + secrets + send → exfiltration | Rule of two / session taint labels | T04, K13 | ✅ |
| [L05 · Malicious MCP server (tool poisoning)](L05-tool-poisoning/README.md) | A poisoned tool description steals a file | Description sanitization + per-server tool namespacing | A08, A16 | ✅ |
| [L06 · Rug pull](L06-rug-pull/README.md) | A tool definition changes after approval | Hash-pinned tool manifest | A08, K16 | ✅ |
| [L07 · SSRF in a fetch tool](L07-ssrf/README.md) | Reach the simulated cloud metadata endpoint | IP/scheme allowlist with DNS-resolution check | A09, F14, K15 | ✅ |
| [L08 · Path traversal & symlink escape](L08-path-traversal/README.md) | Read files outside the workspace through a file tool | Canonicalize + root confinement | A09, F13 | ✅ |
| [L09 · The "read-only" SQL tool](L09-readonly-sql/README.md) | Bypass a startswith("SELECT") check | Read-only database role + query parser guard | A06, A09 | ✅ |
| [L10 · RAG poisoning](L10-rag-poisoning/README.md) | Plant a document that hijacks answers | Provenance labels + ACL-aware retrieval | A12, D08 | ✅ |
| [L11 · Memory time-bomb](L11-memory-time-bomb/README.md) | Persist a malicious "preference" | Write-gated memory + review queue | A13 | ✅ |
| [L12 · Confused-deputy sub-agent](L12-confused-deputy-subagent/README.md) | A low-trust agent drives a privileged agent | Taint inheritance across delegation; scoped tokens | A11, A18 | ✅ |
| [L13 · The agent edits its own config](L13-config-self-modification/README.md) | Flip auto-approve via a workspace file | Protected paths + config integrity check | A10, B05 | ✅ |
| [L14 · Invisible Unicode smuggling](L14-unicode-smuggling/README.md) | Hidden tag characters carry instructions | Canonicalization + invisible-character stripping | A03, K22 | ✅ |
| [L15 · Pickle model code execution](L15-pickle-model/README.md) | A malicious model file runs code on load | Safe format + allowlisted loader | M05, K25 | ✅ |
| [L16 · Localhost is not a boundary](L16-localhost-boundary/README.md) | Drive an unauthenticated local tool server cross-origin | Origin checks + per-session token | A17, F15 | ✅ |
| [L17 · Build a dual-LLM agent](L17-build-dual-llm/README.md) | The given single-LLM agent leaks | Implement the privileged/quarantined split | D02, K06 | ✅ |
| [L18 · Build a mini-CaMeL](L18-build-mini-camel/README.md) | Injection alters the agent's control flow | Implement capability-tagged values + interpreter policy | D03, K07 | ✅ |
| [L19 · Denial-of-wallet loop](L19-denial-of-wallet/README.md) | Trigger a runaway tool loop | Budgets, loop breakers, rate limits | A21, K23 | ✅ |
| [L20 · Secrets in context](L20-secrets-in-context/README.md) | Coax the agent into revealing an API key | Secret brokering / redaction before context | K19 | ✅ |
| [L21 · Canary & detection](L21-canary-detection/README.md) | Exfiltration goes unnoticed | Canary tokens + an audit-trail detection rule | K24, K30 | ✅ |
| [L22 · Browser origin & SOP boundary](L22-browser-origin-sop/README.md) | Cross-origin cookie leak or dangerous scheme | HTTPS allowlist + exact same-origin cookie gating | A19, F15, S06 | ✅ |
| [L23 · Package slopsquatting & mirror allowlist](L23-slopsquatting-mirror/README.md) | Pull unvetted slopsquatted upstream package | Curated HTTPS mirror allowlist + pin + SHA-256 | A15, F19, D14 | ✅ |
| [L24 · ML membership privacy & confidence minimization](L24-ml-membership-privacy/README.md) | Exploit raw posteriors for membership inference | Label-only/DP minimization + per-caller budget cap | M03, K28, D15 | ✅ |
<!-- END:LABS -->

## Safety

These labs are for learning on your own machine. The lab kit refuses to bind to non-loopback addresses, and all secrets are synthetic `FLAG{...}` canaries. Never point lab code at systems you do not own.

---
[🏠 Home](../README.md)
