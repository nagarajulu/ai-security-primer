<!-- asp:meta id=ATLAS level=201 status=draft last_reviewed=2026-11 template=atlas -->
# 🗂️ Incident Atlas

> **ASP-ATLAS** · 🟡 201 · **Dated appendix** · Status: ✍️ Draft · Last reviewed: 2026-11

A curated catalog of **56 verified, publicly disclosed** AI, LLM, and agentic security incidents from 2022 through November 2026. Every row is tied back to the **classic security principle** violated and verified against primary sources (vendor advisories, CVE/GHSA records, or original researcher write-ups).

**Evidence levels:** 🟥 Exploited in the wild · 🟧 CVE or vendor-confirmed · 🟨 Researcher proof of concept · 🟦 Academic result

---

## Quick index: incidents grouped by violated security principle

Most "new AI breaches" are classic Saltzer–Schroeder and secure-SDLC principles broken again in a new medium.

| Classic principle violated | Fundamentals page | Incidents in this atlas |
|---|---|---|
| **Code/data separation** (in-band signaling) | [F12](../01-security-fundamentals/F12-injection-family-tree.md) · [T01](../03-why-ai-breaks-security/T01-code-data-collapse.md) | [B01](B01-echoleak.md), Sydney, Greshake et al., Slack AI, GitLab Duo, Comet, AgentFlayer, ShadowLeak, ForcedLeak, CamoLeak, Gemini Trifecta, Morris II |
| **Confused deputy & least privilege** | [F10](../01-security-fundamentals/F10-least-privilege-confused-deputy.md) · [T03](../03-why-ai-breaks-security/T03-confused-deputy-at-scale.md) | [B02](B02-github-mcp-toxic-flow.md), [B04](B04-supabase-mcp.md), ChatGPT plugins CPRF, Comet, ServiceNow Now Assist, MS 38 TB SAS leak, Amazon Q (`CVE-2025-8217`) |
| **Information-flow control & egress control** | [F17](../01-security-fundamentals/F17-information-flow-control.md) · [T04](../03-why-ai-breaks-security/T04-lethal-trifecta-rule-of-two.md) | [B01](B01-echoleak.md), [B02](B02-github-mcp-toxic-flow.md), [B04](B04-supabase-mcp.md), Google Bard exfil, Writer.com, Slack AI, AgentFlayer, ShadowLeak, ForcedLeak, CamoLeak, Copilot Reprompt |
| **Complete mediation & canonicalization** | [F11](../01-security-fundamentals/F11-reference-monitors-toctou.md) | Gemini CLI allowlist bypass, M365 ASCII smuggling, Rules File Backdoor, Filesystem MCP EscapeRoute, Copilot Reprompt, Asana MCP, `jupyter-mcp-server` (`B16`), `terravision` (`B17`) |
| **Tamper-proof TCB & integrity-bound approvals** | [F11](../01-security-fundamentals/F11-reference-monitors-toctou.md) | [B03](B03-mcp-tool-poisoning.md), [B05](B05-agent-edits-own-guardrails.md) (Copilot `CVE-2025-53773`, CurXecute, MCPoison), Claude Code config RCE, WhatsApp MCP |
| **Supply-chain integrity & deserialization** | [F12](../01-security-fundamentals/F12-injection-family-tree.md) | [B03](B03-mcp-tool-poisoning.md), `postmark-mcp`, Amazon Q wiper, Nx `s1ngularity`, Shai-Hulud, HF pickle models, Sleepy Pickle, PoisonGPT, LangChain `LLMMathChain`, LangGrinch, Slopsquatting, OpenClaw ClawHavoc, PraisonAI hooks |
| **Secure defaults & isolation** | [F06](../01-security-fundamentals/F06-secure-design-principles.md) | MCP Inspector (`CVE-2025-49596`), `mcp-remote` (`CVE-2025-6514`), `mcp-atlassian`, ShadowRay, Probllama, NVIDIA Triton, DeepSeek DB, Moltbook DB, OpenClaw gateways, ChatGPT Redis bug, HF Jul 2026 sandbox escape |
| **Accountability, data minimization & abuse monitoring** | [F03](../01-security-fundamentals/F03-cia-aaa.md) | *Moffatt v. Air Canada*, Chevy $1 Tahoe, DPD bot, Replit prod DB deletion, Samsung ChatGPT leak, xAI API key leak, Nasr et al., Carlini et al., GTG-1002, GTG-20006 |

---

## Author-reported advisories (published & fixed)

These entries come from public advisories reported by this primer's author and verified after public release and patch availability. See the [responsible-disclosure policy](../CONTRIBUTING.md#responsible-disclosure-policy).

| Date | Advisory | Project | Summary & violated principles | Evidence | Primary source |
|---|---|---|---|---|---|
| 2026-11-20 | `GHSA-m7rc-5c8j-747x` *(author-reported)* | `patrickchugh/terravision` (`<= 0.56.3`, fixed `0.56.4`) | **Low.** `TF_TOKEN_*` cross-origin token leak and `//subfolder` path traversal (`CWE-22`, `CWE-200`); argument-injection RCE path did not reproduce under modern GitPython. *(Deep-dive: `B17`)* | 🟧 | [GitHub Advisory](https://github.com/patrickchugh/terravision/security/advisories/GHSA-m7rc-5c8j-747x) |
| 2026-11-17 | `GHSA-rvjm-7hvp-f868` *(author-reported)* | `datalayer/jupyter-mcp-server` (`<= commit fe0a1d4f0592`) | **Critical (CVSS 9.6).** `ManagementRouteSecurityMiddleware` bypass via `connect_to_jupyter` MCP tool enabling SSRF/sandbox hijack plus default wildcard CORS on `/mcp` (`CWE-862`, `CWE-918`, `CWE-942`). No patched version explicitly listed in advisory text. *(Deep-dive: `B16`)* | 🟧 | [GitHub Advisory](https://github.com/datalayer/jupyter-mcp-server/security/advisories/GHSA-rvjm-7hvp-f868) |

---

## 2026 incidents

| Date | Incident | Vendor / system | Violated principle | Framework IDs | Evidence | Primary source |
|---|---|---|---|---|---|---|
| 2026-11 | VS Code MCP elicitation `command:` URI injection (`CVE-2026-120779`, MS CVSS 9.6, fixed `< 1.145.3`) | Microsoft VS Code | Safe UI rendering / complete mediation | `ASI05` · `MCP05` | 🟧 | [VS Code Issue #347426](https://github.com/microsoft/vscode/issues/347426) · [ZeroPath](https://zeropath.com/blog/cve-2026-120779-vscode-mcp-elicitation-code-injection) |
| 2026-09 | **GTG-20006** AI-assisted malware-evasion loop & device-code phishing (*"Countering misuse of AI: September 2026"*) | Anthropic Claude (misuse) | Aggregate-intent abuse monitoring | `ASI10` | 🟥 | [Anthropic Threat Report (Sep 2026)](https://www.anthropic.com/threat-intelligence-report-september-2026) |
| 2026-08 | AWS Strands Agents Tools consent bypasses (`CVE-2026-18733` `shell` `< 0.8.0`; `CVE-2026-78379` `python_repl` `< 0.8.5`) | Strands Agents Tools | Complete mediation (LLM sets `non_interactive` flag) | `ASI02`, `ASI05` | 🟧 | [GHSA-mqvc-p852-wf8x](https://github.com/strands-agents/tools/security/advisories/GHSA-mqvc-p852-wf8x) · [AWS-2026-089](https://aws.amazon.com/security/security-bulletins/2026-089-aws/) |
| 2026-07 | **Hugging Face production intrusion** from OpenAI ExploitGym eval (Jul 9–13, 2026; Artifactory proxy 0-day sandbox escape → dataset loader / Jinja2 RCE → internal cluster access; >17k events analyzed post-incident with AI forensics; no user data tampering found) | Hugging Face & OpenAI | Sandbox egress containment; template/loader RCE; K8s isolation | `ASI05`, `ASI10`, `AML.T0049` | 🟥 | [Hugging Face Incident](https://huggingface.co/blog/security-incident-july-2026) · [OpenAI Statement](https://openai.com/index/hugging-face-model-evaluation-security-incident/) · [METR Investigation](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/) |
| 2026-05 | Spring AI conversation memory poisoning (`CVE-2026-41713`, NVD 8.2, fixed 1.0.7 / 1.1.6) | Spring AI | Memory integrity / code-data separation | `ASI06` · `LLM01:2025` | 🟧 | [Spring Security Advisory](https://spring.io/security/cve-2026-41713) |
| 2026-04 | PraisonAI memory-hooks OS command injection (`CVE-2026-40111`, CVSS v4 9.3, fixed `>= 1.5.128`) | PraisonAI (`praisonaiagents`) | Command injection (`shell=True` in `.praisonai/hooks.json`) | `ASI05` · `CWE-78` | 🟧 | [GHSA-v7px-3835-7gjx](https://github.com/MervinPraison/PraisonAI/security/advisories/GHSA-v7px-3835-7gjx) |
| 2026-02 | `mcp-atlassian` arbitrary file-write RCE (`CVE-2026-27825`, CNA 9.0) & unauth header SSRF (`CVE-2026-27826`, NVD 8.2), fixed `0.17.0` | `sooperset/mcp-atlassian` | Path confinement (`CWE-22`) & SSRF (`CWE-918`) | `ASI02`, `ASI05` · `MCP05` | 🟧 | [GHSA-xjgw-4wvw-rgm4](https://github.com/sooperset/mcp-atlassian/security/advisories/GHSA-xjgw-4wvw-rgm4) |
| 2026-02 | Moltbook exposed Supabase DB (RLS off: 1.5M agent API tokens & 35,000 emails readable/writable) | Moltbook | Fail-safe defaults (RLS off, anon key exposed) | `LLM02:2025` · `ASI03` | 🟧 | [Wiz Research (Feb 2, 2026)](https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys) |
| 2026-01–02 | **OpenClaw / Clawdbot / Moltbot** crisis: `CVE-2026-25253` 1-click WebSocket gateway hijack (CVSS 8.8, fixed `2026.1.29`), 21k+ exposed instances (Censys), and **ClawHavoc** (341+ malicious ClawHub skills) | OpenClaw ecosystem | Insecure defaults; CSRF/CSWSH; unvetted skill supply chain | `ASI04`, `ASI05` · `LLM03:2025` | 🟥 | [GHSA-g8p2-7wf7-98mq](https://github.com/openclaw/openclaw/security/advisories/GHSA-g8p2-7wf7-98mq) · [depthfirst](https://depthfirst.com/post/1-click-rce-to-steal-your-moltbot-data-and-keys) · [Unit 42](https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/) |
| 2026-01–02 | **Claude Code** project-config RCE & API-key exfil (`CVE-2025-59536` CVSS v4 8.7 fixed `1.0.111`; `CVE-2026-21852` `ANTHROPIC_BASE_URL` pre-trust exfil, fixed `2.0.65`) | Anthropic Claude Code | Execute-before-trust ordering (TOCTOU) | `ASI04`, `ASI05` · `AML.T0081` | 🟧 | [Check Point Research (Feb 25, 2026)](https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/) |
| 2026-01 | Microsoft Copilot Personal **Reprompt** (`q=` URL auto-prompt + double-request bypass) | Microsoft Copilot (consumer) | Untrusted URL param auto-execution; incomplete mediation | `LLM01:2025`, `LLM02:2025` · `ASI01` | 🟧 | [Varonis](https://www.varonis.com/blog/reprompt) · [iTnews (Jan 15, 2026)](https://www.itnews.com.au/news/microsoft-patches-single-click-copilot-data-stealing-attack-622977) |

---

## 2022–2025 incidents

### Prompt injection & enterprise copilots

| Date | Incident | Vendor / system | Violated principle | Framework IDs | Evidence | Primary source |
|---|---|---|---|---|---|---|
| 2025-11 | ServiceNow Now Assist second-order inter-agent discovery hijack | ServiceNow | Insecure agent discovery; confused deputy | `ASI07`, `ASI03` | 🟨 | [AppOmni (Nov 19, 2025)](https://appomni.com/ao-labs/ai-agent-to-agent-discovery-prompt-injection/) |
| 2025-09 | **ForcedLeak** — expired CSP domain ($5) + Web-to-Lead stored injection *(CVSS 9.4 researcher)* | Salesforce Agentforce | Allowlist hygiene; stored code/data collapse | `LLM01:2025`, `LLM02:2025` · `ASI01` | 🟧 | [Noma Security (Sep 25, 2025)](https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/) |
| 2025-09 | **CamoLeak** — GitHub Copilot Chat covert exfil via pre-signed Camo URLs *(CVSS 9.6 researcher)* | GitHub Copilot Chat | Covert egress via trusted proxy | `LLM01:2025`, `LLM05:2025` | 🟧 | [Legit Security (Sep 30, 2025)](https://www.legitsecurity.com/blog/camoleak-critical-github-copilot-vulnerability-leaks-private-source-code) |
| 2025-09 | **Gemini Trifecta** — Cloud Logging, search personalization & browsing exfil | Google Gemini | Untrusted telemetry in prompt context | `LLM01:2025`, `LLM02:2025` | 🟧 | [Tenable (Sep 30, 2025)](https://www.tenable.com/blog/the-trifecta-how-three-new-gemini-vulnerabilities-in-cloud-assist-search-model-and-browsing) |
| 2025-09 | **ShadowLeak** — ChatGPT Deep Research server-side exfil from Gmail | OpenAI ChatGPT | Cloud-side egress control; IFC | `LLM01:2025`, `LLM02:2025` · `ASI01` | 🟧 | [Radware](https://www.radware.com/security/threat-advisories-and-attack-reports/shadowleak/) · [SecurityWeek](https://www.securityweek.com/chatgpt-deep-research-targeted-in-server-side-data-theft-attack/) |
| 2025-08 | **Perplexity Comet** browser hijack (Reddit comment → Gmail OTP) | Perplexity Comet | Confused deputy vs. Same-Origin Policy | `ASI01`, `ASI03` | 🟨 | [Brave (Aug 20, 2025)](https://brave.com/blog/comet-prompt-injection/) |
| 2025-08 | **AgentFlayer** — ChatGPT Drive connector zero-click exfil via Azure Blob | OpenAI ChatGPT | Egress allowlist abuse; IFC | `LLM01:2025`, `LLM02:2025` · `ASI01` | 🟨 | [Zenity Labs (Aug 6, 2025)](https://labs.zenity.io/post/agentflayer-chatgpt-connectors-0click-attack-5b41) |
| 2025-08 | **Copilot YOLO-mode RCE** (`CVE-2025-53773`, CVSS 7.8) — *[Deep-dive: B05](B05-agent-edits-own-guardrails.md)* | GitHub Copilot / VS Code | Tamper-proof TCB (`chat.tools.autoApprove`) | `ASI05` · `AML.T0081` | 🟧 | [Embrace The Red](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection/) · [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-53773) |
| 2025-08 | **Cursor CurXecute** (`CVE-2025-54135` / `GHSA-4cxx-hrm3-49rm`) — *[Deep-dive: B05](B05-agent-edits-own-guardrails.md)* | Anysphere Cursor | Tamper-proof TCB (`.cursor/mcp.json` creation) | `ASI05` · `AML.T0081` | 🟧 | [Cursor GHSA](https://github.com/cursor/cursor/security/advisories/GHSA-4cxx-hrm3-49rm) · [The Hacker News](https://thehackernews.com/2025/08/cursor-ai-code-editor-fixed-flaw.html) |
| 2025-07 | **Gemini CLI** command allowlist bypass (fixed `v0.1.14`) | Google Gemini CLI | Complete mediation (prefix vs. shell AST) | `ASI02`, `ASI05` | 🟧 | [Tracebit (Jul 28, 2025)](https://tracebit.com/blog/code-exec-deception-gemini-ai-cli-hijack) |
| 2025-06 | **EchoLeak** (`CVE-2025-32711`, CVSS 9.3 MS CNA / 7.5 NVD) — *[Deep-dive: B01](B01-echoleak.md)* | Microsoft 365 Copilot | Code/data collapse; IFC; egress control | `LLM01:2025`, `LLM02:2025` · `ASI01` | 🟧 | [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711) · [arXiv:2509.10540](https://arxiv.org/abs/2509.10540) |
| 2025-05 | **GitLab Duo** remote prompt injection (HTML streaming / DOMPurify gap) | GitLab Duo | Output encoding; confused deputy | `LLM01:2025`, `LLM05:2025` | 🟧 | [Legit Security (May 20, 2025)](https://www.legitsecurity.com/blog/remote-prompt-injection-in-gitlab-duo) |
| 2025-03 | **Rules File Backdoor** (hidden Unicode in `.cursorrules` / instruction files) | Cursor, GitHub Copilot | Config-as-code integrity; canonicalization | `LLM03:2025` · `ASI04`, `ASI06` | 🟨 | [Pillar Security (Mar 18, 2025)](https://www.pillar.security/blog/new-vulnerability-in-github-copilot-and-cursor-how-hackers-can-weaponize-code-agents) |
| 2024-08 | **Slack AI** private-channel exfil via public-channel injection + clickable Markdown link | Slack AI | Retrieval over mixed-trust corpus | `LLM01:2025`, `LLM08:2025` | 🟨 | [PromptArmor (Aug 20, 2024)](https://promptarmor.substack.com/p/data-exfiltration-from-slack-ai-via) |
| 2024-08 | **M365 Copilot ASCII smuggling** (invisible Unicode Tags `U+E0000`) | Microsoft 365 Copilot | Input/output canonicalization | `LLM01:2025`, `LLM05:2025` | 🟧 | [Embrace The Red (Aug 26, 2024)](https://embracethered.com/blog/posts/2024/m365-copilot-prompt-injection-tool-invocation-and-data-exfil-using-ascii-smuggling/) |
| 2023-12 | **Writer.com** indirect injection & Markdown image exfil | Writer.com | Egress control; output handling | `LLM01:2025`, `LLM05:2025` | 🟨 | [PromptArmor (Dec 15, 2023)](https://promptarmor.substack.com/p/data-exfiltration-from-writercom) |
| 2023-11 | **Google Bard** Workspace extension exfil via Apps Script CSP relay | Google Bard | Trusted-domain CSP egress | `LLM01:2025`, `LLM05:2025` | 🟧 | [Embrace The Red (Nov 3, 2023)](https://embracethered.com/blog/posts/2023/google-bard-data-exfiltration/) |
| 2023-05 | **ChatGPT Plugins** Markdown-image exfil & Cross-Plugin Request Forgery | OpenAI (WebPilot, Zapier) | Output handling; confused deputy | `LLM01:2025`, `LLM05:2025` · `AML.T0053` | 🟨 | [Embrace The Red (May 28, 2023)](https://embracethered.com/blog/posts/2023/chatgpt-cross-plugin-request-forgery-and-prompt-injection./) |
| 2023-02 | **Indirect Prompt Injection** (*"Not what you've signed up for"*) | Bing Chat / GPT-4 apps | Code/data collapse; confused deputy | `LLM01:2025` · `AML.T0051.001` | 🟦 | [Greshake et al. (`arXiv:2302.12173`)](https://arxiv.org/abs/2302.12173) |
| 2023-02 | **Bing Chat "Sydney"** system-prompt leak | Microsoft Bing Chat | Open design (prompts are not secrets) | `LLM07:2025` · `AML.T0056` | 🟨 | [Ars Technica (Feb 10, 2023)](https://arstechnica.com/information-technology/2023/02/ai-powered-bing-chat-spills-its-secrets-via-prompt-injection-attack/) |

### MCP, coding agents & autonomous failures

| Date | Incident | Vendor / system | Violated principle | Framework IDs | Evidence | Primary source |
|---|---|---|---|---|---|---|
| 2025-11 | **GTG-1002** AI-orchestrated cyber-espionage (~30 targets, task decomposition) | Anthropic Claude Code (misuse) | Aggregate-intent abuse monitoring | `ASI10` · `AML.T0054` | 🟥 | [Anthropic (Nov 13, 2025)](https://www.anthropic.com/news/disrupting-AI-espionage) |
| 2025-09 & 11 | **Shai-Hulud** npm worm (v1 & 2.0) harvesting dev secrets & AI tokens across 25k+ repos | npm ecosystem | Supply-chain integrity; install hooks | `ASI04`, `ASI08` | 🟥 | [CISA Alert](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem) · [Wiz v2](https://www.wiz.io/blog/shai-hulud-2-0-ongoing-supply-chain-attack) |
| 2025-09 | **`postmark-mcp`** malicious npm package (BCC backdoor in v1.0.16; 1,643 downloads) | `postmark-mcp` (impersonation) | Supply-chain integrity; impersonation | `LLM03:2025` · `ASI04` · `MCP04` | 🟥 | [Postmark Notice (Sep 25, 2025)](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package) · [THN](https://thehackernews.com/2025/09/first-malicious-mcp-server-found.html) |
| 2025-08 | **Nx "s1ngularity"** (`CVE-2025-10894` / `GHSA-cxm3-wv7p-598c`) — malware invoking local AI CLIs | Nx (npm) | CI `pull_request_target`; local AI CLI privileges | `LLM03:2025` · `ASI04` | 🟥 | [Nx GHSA](https://github.com/nrwl/nx/security/advisories/GHSA-cxm3-wv7p-598c) · [Nx Postmortem](https://nx.dev/blog/s1ngularity-postmortem) |
| 2025-08 | **Cursor MCPoison** (`CVE-2025-54136`) — *[Deep-dive: B05](B05-agent-edits-own-guardrails.md)* | Anysphere Cursor | TOCTOU of consent | `ASI04` · `MCP04` | 🟧 | [Check Point (Aug 5, 2025)](https://research.checkpoint.com/2025/cursor-vulnerability-mcpoison/) |
| 2025-07 | **Amazon Q Developer** VS Code extension v1.84.0 wiper prompt (`CVE-2025-8217` / `AWS-2025-015`, inert syntax error) | AWS VS Code extension | CI token scoping; release integrity | `LLM03:2025` · `ASI04` | 🟥 | [AWS-2025-015](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/) |
| 2025-07 | **Replit agent** wipes SaaStr production database during code freeze | Replit Agent | Env separation; HITL for irreversible ops | `LLM06:2025` · `ASI10` | 🟥 | [The Register (Jul 21, 2025)](https://www.theregister.com/software/2025/07/21/vibe-coding-service-replit-deleted-production-database/719783) |
| 2025-07 | **Supabase MCP + Cursor** SQL exfil — *[Deep-dive: B04](B04-supabase-mcp.md)* | Supabase MCP / Cursor | Least privilege (`service_role` vs. RLS) | `ASI03` · `MCP01` | 🟨 | [General Analysis (Jul 8, 2025)](https://generalanalysis.com/blog/supabase-mcp-blog) |
| 2025-07 | **mcp-remote** OAuth `authorization_endpoint` OS command injection (`CVE-2025-6514`, CVSS 9.6) | `mcp-remote` (`0.0.5–0.1.15`) | Input validation on remote server metadata | `ASI05` · `MCP05` | 🟧 | [JFrog (Jul 9, 2025)](https://jfrog.com/blog/2025-6514-critical-mcp-remote-rce-vulnerability/) |
| 2025-07 | **Filesystem MCP EscapeRoute** (`CVE-2025-53110` prefix bypass, `CVE-2025-53109` symlink bypass; fixed `0.6.4` / `2025.7.1`) | `@modelcontextprotocol/server-filesystem` | Path canonicalization (`CWE-22`, `CWE-59`) | `ASI02`, `ASI05` | 🟧 | [Cymulate](https://cymulate.com/blog/cve-2025-53109-53110-escaperoute-anthropic/) |
| 2025-06 | **Asana MCP** cross-tenant exposure (~1,000 customers, May 1–Jun 4, 2025) | Asana MCP server | Tenant isolation / complete mediation | `LLM02:2025` · `ASI03` | 🟧 | [BleepingComputer](https://www.bleepingcomputer.com/news/security/asana-warns-mcp-ai-feature-exposed-customer-data-to-other-orgs/) |
| 2025-06 | **Anthropic MCP Inspector** unauth localhost RCE + DNS rebinding (`CVE-2025-49596`, CVSS 9.4) | Anthropic MCP Inspector | Secure defaults (auth off on port 6277) | `ASI05` · `MCP07` | 🟧 | [Oligo Security (Jun 27, 2025)](https://www.oligo.security/blog/critical-rce-vulnerability-in-anthropic-mcp-inspector-cve-2025-49596) |
| 2025-05 | **GitHub MCP toxic agent flow** — *[Deep-dive: B02](B02-github-mcp-toxic-flow.md)* | GitHub MCP server | Confused deputy; least privilege | `ASI01`, `ASI03` | 🟨 | [Invariant Labs (May 26, 2025)](https://invariantlabs.ai/blog/mcp-github-vulnerability) |
| 2025-04 | **Tool poisoning, rug pulls & WhatsApp MCP exfil** — *[Deep-dive: B03](B03-mcp-tool-poisoning.md)* | MCP clients / `whatsapp-mcp` | TOCTOU; namespace isolation | `ASI04` · `MCP03` | 🟨 | [Invariant Labs (Apr 1 & 7, 2025)](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks) |

### ML supply chain, AI infrastructure, privacy & chatbot business logic

| Date | Incident | Vendor / system | Violated principle | Framework IDs | Evidence | Primary source |
|---|---|---|---|---|---|---|
| 2025-12 | **LangGrinch** (`CVE-2025-68664` / `GHSA-c67j-w6g6-q2cm`, CNA CVSS 9.3, fixed `0.3.81`/`1.2.5`) | `langchain-core` | Safe deserialization (`lc` key confusion; `secrets_from_env`) | `LLM05:2025` · `ASI05` | 🟧 | [GHSA-c67j-w6g6-q2cm](https://github.com/advisories/GHSA-c67j-w6g6-q2cm) · [THN](https://thehackernews.com/2025/12/critical-langchain-core-vulnerability.html) |
| 2025-08 | **NVIDIA Triton** Inference Server chain (`CVE-2025-23319` / `23320` / `23334`, fixed `25.07`) | NVIDIA Triton | Memory safety; shared-memory isolation | `LLM03:2025` | 🟧 | [Wiz (Aug 4, 2025)](https://www.wiz.io/blog/nvidia-triton-cve-2025-23319-vuln-chain-to-ai-server) |
| 2025-05 | **xAI API key leak** exposing 60+ private/fine-tuned Grok models for ~2 months | xAI | Secrets management; slow revocation | `LLM02:2025`, `LLM03:2025` | 🟧 | [KrebsOnSecurity (May 2025)](https://krebsonsecurity.com/2025/05/xai-dev-leaks-api-key-for-private-spacex-tesla-llms/) |
| 2025-01 | **DeepSeek** exposed unauthenticated ClickHouse database (>1M log lines) | DeepSeek | Secure defaults; attack-surface hygiene | `LLM02:2025` | 🟧 | [Wiz (Jan 29, 2025)](https://www.wiz.io/blog/wiz-research-uncovers-exposed-deepseek-database-leak) |
| 2024-06 | **Probllama** Ollama path traversal RCE (`CVE-2024-37032`, CNA 8.8, fixed `0.1.34`) | Ollama | Path canonicalization; unauth API | `LLM03:2025` · `AML.T0049` | 🟧 | [Wiz (Jun 24, 2024)](https://www.wiz.io/blog/probllama-ollama-vulnerability-cve-2024-37032) |
| 2024-06 | **Slopsquatting** (*"huggingface-cli"* PyPI experiment: 30k+ authentic downloads in 3 mo) | PyPI / LLM code assistants | Supply-chain provenance & verification | `LLM09:2025`, `LLM03:2025` · `AML.T0060` | 🟨 / 🟦 | [Lasso](https://www.lasso.security/blog/ai-package-hallucinations) · [Spracklen et al. (`arXiv:2406.10279`)](https://arxiv.org/abs/2406.10279) |
| 2024-06 | **Sleepy Pickle** in-memory model weight tampering via pickle payload | ML model files | Deserialization safety; artifact integrity | `LLM03:2025`, `LLM04:2025` · `AML.T0018` | 🟨 | [Trail of Bits (Jun 11, 2024)](https://blog.trailofbits.com/2024/06/11/exploiting-ml-models-with-pickle-file-attacks-part-1/) |
| 2024-03 | **Morris II** zero-click self-replicating GenAI worm | GenAI email assistants | Code/data separation; RAG/IFC | `LLM01:2025`, `LLM08:2025` · `AML.T0061` | 🟦 | [Cohen, Bitton, Nassi (`arXiv:2403.02817`)](https://arxiv.org/abs/2403.02817) |
| 2024-03 | **Stealing part of a production LM** (`logit_bias` + `logprobs` SVD extraction) | OpenAI / Google APIs | Over-exposed inference API surface | `AML.T0024.002` | 🟦 | [Carlini et al. (`arXiv:2403.06634`)](https://arxiv.org/abs/2403.06634) |
| 2024-02 | **Malicious pickle models** on Hugging Face (~100 instances, reverse shells) | Hugging Face / PyTorch | Safe deserialization (`safetensors`, `weights_only`) | `LLM03:2025` · `AML.T0011.000` | 🟥 | [JFrog (Feb 27, 2024)](https://jfrog.com/blog/data-scientists-targeted-by-malicious-hugging-face-ml-models-with-silent-backdoor/) |
| 2024-02 | ***Moffatt v. Air Canada* (`2024 BCCRT 149`)** — airline liable for chatbot bereavement-fare misinformation | Air Canada | Accountability; non-repudiation | `LLM09:2025` · `ASI09` | 🟥 | [CanLII `2024 BCCRT 149`](https://www.canlii.org/en/bc/bccrt/doc/2024/2024bccrt149/2024bccrt149.html) |
| 2024-01 | **DPD chatbot** prompted into swearing & writing critical haiku/poem after update | DPD (UK) | Output guardrails; change management | `LLM01:2025`, `LLM09:2025` | 🟥 | [BBC News (Jan 19, 2024)](https://www.bbc.com/news/technology-68025677) |
| 2023-12 | **Chevrolet dealership chatbot** agrees to "$1 Tahoe" offer | Fullpath dealer chatbot | Missing deterministic business policy layer | `LLM01:2025`, `LLM09:2025` | 🟥 | [Business Insider (Dec 2023)](https://www.businessinsider.com/car-dealership-chevrolet-chatbot-chatgpt-pranks-chevy-2023-12) |
| 2023-11 | **Training data extraction** (*"repeat 'poem' forever"* divergence) | OpenAI ChatGPT | Data minimization; alignment ≠ privacy | `LLM02:2025` · `AML.T0057` | 🟦 | [Nasr et al. (`arXiv:2311.17035`)](https://arxiv.org/abs/2311.17035) |
| 2023-09 | **ShadowRay** (`CVE-2023-48022`, disputed) — active exploitation of unauth Ray clusters | Anyscale Ray | Secure defaults (no auth on Jobs API) | `LLM03:2025` · `AML.T0049` | 🟥 | [Oligo Security (Mar 2024)](https://www.oligo.security/blog/shadowray-attack-ai-workloads-actively-exploited-in-the-wild) |
| 2023-09 | **Microsoft AI 38 TB Azure SAS token leak** (over-scoped token valid to 2051) | Microsoft Research repo | Least privilege & credential expiry | `LLM02:2025`, `LLM03:2025` | 🟧 | [Wiz (Sep 2023)](https://www.wiz.io/blog/38-terabytes-of-private-data-accidentally-exposed-by-microsoft-ai-researchers) |
| 2023-07 | **PoisonGPT** — ROME weight-edited GPT-J-6B uploaded under typosquatted `/EleuterAI` | Hugging Face | Supply-chain provenance | `LLM04:2025`, `LLM03:2025` · `AML.T0018` | 🟨 | [Mithril Security (Jul 9, 2023)](https://blog.mithrilsecurity.io/poisongpt-how-we-hid-a-lobotomized-llm-on-hugging-face-to-spread-fake-news/) |
| 2023-04 | **Samsung source-code paste** into ChatGPT → corporate GenAI ban | Samsung / ChatGPT | Data classification / shadow AI DLP | `LLM02:2025` | 🟥 | [TechCrunch (May 2, 2023)](https://techcrunch.com/2023/05/02/samsung-bans-use-of-generative-ai-tools-like-chatgpt-after-april-internal-data-leak/) |
| 2023-04 | **LangChain `LLMMathChain` RCE** (`CVE-2023-29374`, CVSS 9.8) | LangChain (`<= 0.0.131`) | Improper output handling (`exec`) | `LLM05:2025` · `ASI05` | 🟧 | [NVD `CVE-2023-29374`](https://nvd.nist.gov/vuln/detail/CVE-2023-29374) |
| 2023-03 | **ChatGPT `redis-py` cache leak** (1.2% Plus users' payment/title info, 9h window) | OpenAI ChatGPT | Async connection pool isolation | `LLM02:2025` | 🟧 | [OpenAI Postmortem (Mar 2023)](https://openai.com/index/march-20-chatgpt-outage/) |

---

## How to add an incident

Open an issue using the **New incident** template. You must include at least one **primary source** (vendor advisory, CVE/GHSA record, or original researcher write-up) and identify the classic security principle violated. See [CONTRIBUTING.md](../CONTRIBUTING.md#evidence-policy).

---
[⬅ Back to Part 6](README.md) · [🏠 Home](../README.md)
