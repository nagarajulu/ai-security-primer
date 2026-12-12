<!-- asp:meta id=F23 level=201 status=reviewed last_reviewed=2026-12 template=concept -->
# Post-quantum cryptography & AI

> **ASP-F23** · 🟡 201 · Status: ✅ Reviewed · Last reviewed: 2026-12

## TL;DR

A fault-tolerant quantum computer breaks classical **public-key** math (`RSA`, `ECDSA`, `EdDSA`, `ECDH`), allowing adversaries to record encrypted AI data today and decrypt it years later (**Harvest Now, Decrypt Later**, `HNDL`). Meanwhile, **symmetric `AES-256` and hashes (`SHA-384+`) survive**, and 2024–2026 research shows AI has **not** broken standardized NIST post-quantum math (`ML-KEM`, `ML-DSA`, `SLH-DSA`) — yet AI *does* accelerate cryptanalysis on newer candidates (`HAWK`, 2026) and side-channel attacks on sloppy implementations (`KyberSlash`, `DL-SCA`), making **hybrid TLS (`RFC 10024`) and crypto-agility** practical priorities today.

## 🧠 Everyday analogy

- **Harvest Now, Decrypt Later (`HNDL`):** Thieves copy your locked safes today knowing a master cutter will exist within a decade — if secrets inside must stay confidential for years (`corpora`, `weights`, `WORM logs`), legacy locks already expire too late.
- **Lattice cryptography (`ML-KEM` / `ML-DSA`):** Instead of factoring large primes (`RSA`), imagine hiding a point inside a 500-dimensional grid with deliberate noise (`Learning With Errors`) — easy to multiply forward, yet intractable backward for quantum and classical computers alike.
- **Hybrid TLS (`X25519MLKEM768`):** Locking the safe with both the proven steel lock *and* the new post-quantum lock: an attacker has to break **both** independent math systems to open the traffic.

## The picture

### 1 · What quantum breaks, what survives, and the PQC replacements

```mermaid
flowchart LR
    classDef attacker fill:#24292f,stroke:#8b949e,color:#ffffff
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329

    Att["⬛ Fault-Tolerant Quantum<br/>Shor + Grover"]:::attacker -->|"exponential break (Shor)"| Asym["🟥 RSA · ECDSA · EdDSA · ECDH<br/>Deprecated post-2030"]:::untrusted
    Att -->|"halves key bits (Grover)"| Sym["🟩 AES-256 & SHA-384+<br/>Large margin survives"]:::trusted
    Asym -->|"migrate via"| PQC["🟨 NIST PQC Families<br/>Lattice · Hash · Code"]:::control
    PQC --> KEM["🟩 Key Exchange<br/>ML-KEM + HQC backup"]:::trusted
    PQC --> SIG["🟩 Signatures<br/>ML-DSA + SLH-DSA"]:::trusted
    KEM --> Hyb["🛡️ Hybrid TLS 1.3<br/>X25519 + ML-KEM-768"]:::control
    linkStyle 0 stroke:#cf222e,stroke-width:3px
    linkStyle 3,4,5 stroke:#1a7f37,stroke-width:3px
```

Quantum computers erase classical public-key factorization and discrete logs rather than breaking all cryptography — symmetric `AES-256` endures while key establishment and signatures migrate to lattice, hash, and code-based families ([`F18`](F18-crypto-secrets.md), [`NIST IR 8547`](https://doi.org/10.6028/NIST.IR.8547)).

### 2 · Why HNDL targets long-retention AI traffic *today*

```mermaid
sequenceDiagram
    autonumber
    actor Client as 🟩 AI Worker / Relay
    participant Proxy as 🟨 TLS 1.3 Gateway
    participant Vault as 🟪 AI Corpus / WORM Vault
    participant Adv as ⬛ Traffic Recorder (HNDL)

    rect rgb(255, 244, 244)
        Client->>Adv: Sends ECDHE-only TLS handshake (observed on wire)
        Adv-->>Adv: Archives encrypted training corpus & RAG dumps
        Note over Adv: Years later: quantum computer breaks ECDHE key via Shor
        Adv->>Vault: Decrypts archived session key & exposes proprietary data
    end
    rect rgb(235, 250, 240)
        Client->>Proxy: Negotiates hybrid X25519MLKEM768 (RFC 10024)
        Proxy->>Vault: Stores session payload under AES-256-GCM
        Proxy-->>Adv: Attacker captures ciphertext requiring both ECDHE and ML-KEM
        Note over Adv: Archived hybrid traffic stays confidential post-quantum
    end
```

Enabling hybrid key agreement ([`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/)) immediately neutralizes Harvest Now, Decrypt Later against recorded training sets, embeddings, and compliance logs ([`D15`](../07-defenses/operating/D15-data-governance.md)).

### 3 · Can AI break PQC? The three-tier empirical picture (2024–2026)

```mermaid
flowchart TB
    classDef neutral fill:#f6f8fa,stroke:#57606a,color:#24292f
    classDef trusted fill:#dafbe1,stroke:#1a7f37,color:#116329
    classDef control fill:#fff8c5,stroke:#9a6700,color:#4d2d00
    classDef untrusted fill:#ffebe9,stroke:#cf222e,color:#82071e

    Root["🤖 AI & ML Attacks on PQC"]:::neutral --> M["🟩 NIST Standard Math<br/>ML-KEM · ML-DSA · SLH-DSA"]:::trusted
    Root --> C["🟨 Newer Candidate Structures<br/>Unstandardized designs"]:::control
    Root --> I["🟥 Implementations & Hardware<br/>Timing · Power · EM traces"]:::untrusted
    M --> M1["⬜ Sparse-LWE ML only<br/>Standard parameters intact"]:::neutral
    C --> C1["🟥 Structural drops found (HAWK)<br/>Hybrid + math diversity required"]:::untrusted
    I --> I1["🛡️ Constant-time code + masking<br/>Blocks KyberSlash & DL-SCA"]:::control
    linkStyle 2,4 stroke:#cf222e,stroke-width:3px
    linkStyle 5 stroke:#1a7f37,stroke-width:3px
```

AI has not compromised NIST's standardized algorithms mathematically, yet 2026 results show frontier agents can expose structural reductions in candidate schemes like `HAWK` while machine learning sharpens side-channel extraction against non-constant-time or unmasked implementations.

## How it works

### 1 · What quantum breaks — and what survives (`🟢 101` core)

| Classical primitive | Role in AI systems | Quantum algorithm | Security impact | Required action |
|---|---|---|---|---|
| **RSA (`2048`/`3072`/`4096`)** | TLS certs, PKI roots, JWT `RS256`, package signing | **Shor's algorithm** | **Broken completely** (polynomial time; key size no longer rescues past 2030) | Replace with **`ML-DSA`** / **`SLH-DSA`** (`FIPS 204/205`) via crypto-agile PKI |
| **ECDH / X25519 / ECDSA / EdDSA** | TLS 1.3 handshake, Sigstore signatures, `ES256`/`Ed25519` | **Shor's algorithm** | **Broken completely** (discrete log solved efficiently on fault-tolerant QC) | Deploy **hybrid TLS** ([`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/)) immediately; plan `ML-DSA` signing |
| **Symmetric (`AES-128` vs `AES-256`)** | Data-at-rest (`CMEK`), `AES-GCM` TLS bulk records | **Grover's algorithm** | **Halves effective key bits** (quadratic speedup only) | Prefer **`AES-256`** everywhere long retention matters |
| **Hashes (`SHA-256` / `SHA-384+`)** | Model & tool `SHA-256` digests ([`K16`](../07-defenses/techniques/K16-tool-definition-pinning.md), [`K25`](../07-defenses/techniques/K25-safe-model-formats.md)), `HMAC` | **Grover / BHT** | Preimage halved (`128`-bit for `SHA-256`); collision stronger with wider outputs | Keep `SHA-256` pins today; adopt **`SHA-384` / `SHA-512`** (`CNSA 2.0`) in new long-life PKI |

In May 2025, Google researcher Craig Gidney ([`arXiv:2505.15917`](https://arxiv.org/abs/2505.15917)) reduced the 2019 Gidney–Ekerå estimate for factoring `RSA-2048` by ~`20×` — from ~20 million noisy physical qubits in 8 hours down to **under 1 million noisy qubits in under a week** under identical hardware noise rates (`0.1%` gate error), using approximate residue arithmetic and magic state cultivation. Even before such machines exist, passive adversaries already record sensitive traffic (**`HNDL`**) to decrypt later.

> [!TIP]
> **Don't panic-rewrite `AES-256` or `HMAC-SHA256`:** Quantum computers attack *asymmetric key exchange and signatures* asymmetrically harder than symmetric ciphers. Focus engineering budget first on **key agreement (`X25519MLKEM768`)** for long-lived confidential data, then **signature agility** before 2030.

### 2 · How standardized PQC works (without a PhD)

NIST standardized three post-quantum primitives in **August 2024**, expanded backup diversity in **March 2025**, and finalized transition rules in **October 2026**:

1. **Module-Lattice Key Encapsulation — `ML-KEM` ([`FIPS 203`](https://doi.org/10.6028/NIST.FIPS.203), formerly *CRYSTALS-Kyber*):** Replaces `ECDH` / `X25519` for key exchange using **Module Learning With Errors (`MLWE`)** — hiding secrets inside noisy polynomial grids hard for both Shor and classical solvers.
2. **Module-Lattice Digital Signatures — `ML-DSA` ([`FIPS 204`](https://doi.org/10.6028/NIST.FIPS.204), formerly *CRYSTALS-Dilithium*):** Primary signature standard for TLS certificates, software updates, `JWT` signing, and AI artifact verification ([`K25`](../07-defenses/techniques/K25-safe-model-formats.md)). Signs via *Fiat–Shamir with aborts* (rejection sampling keeps signatures statistically independent of the secret key).
3. **Stateless Hash-Based Signatures — `SLH-DSA` ([`FIPS 205`](https://doi.org/10.6028/NIST.FIPS.205), formerly *SPHINCS+*):** Conservative backup signature standard built **solely out of cryptographic hash trees** (`no lattices`). Slower and larger signatures, yet immune even if an unforeseen algebraic break weakens lattice schemes.
4. **Diversity backups (`HQC` & `FN-DSA`):** In **March 2025**, NIST selected code-based **`HQC`** (*Hamming Quasi-Cyclic*, error-correcting codes — [NIST announcement](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption)) for FIPS standardization as a non-lattice KEM backup, alongside compact NTRU-lattice **`FN-DSA`** (*FALCON*, designated **`FIPS 206`**, in development).

| Primitive | Category & family | Public key size | Ciphertext / signature size | Main engineering impact |
|---|---|---:|---:|---|
| **`X25519`** *(classical KEM baseline)* | Classical ECDH | `32 B` | `32 B` | Fits inside a single packet; **broken by Shor** |
| **`ML-KEM-768`** *(`FIPS 203` Cat 3)* | Lattice KEM | `1,184 B` | `1,088 B` | Minimal latency cost; `X25519MLKEM768` fits ~2 KB ClientHello ([`RFC 10024`](https://datatracker.ietf.org/doc/rfc10024/)) |
| **`Ed25519`** *(classical sig baseline)* | Classical EdDSA | `32 B` | `64 B` | Tiny tokens; **broken by Shor** |
| **`ML-DSA-65`** *(`FIPS 204` Cat 3)* | Lattice Signature | `1,952 B` | `3,309 B` | Larger certs & multi-KB `JWT`/manifest headers; fast verification |
| **`SLH-DSA-128s` .. `-256f`** *(`FIPS 205`)* | Hash Signature | `32–64 B` | `7,856 – 49,856 B` | Best for infrequent root/firmware signing where size & speed tolerate KB sigs |

**Why hybrid key exchange (`IETF RFC 10024`, Aug 2026) is the production default:** `RFC 10024` standardizes `X25519MLKEM768`, `SecP256r1MLKEM768`, and `SecP384r1MLKEM1024` for TLS 1.3. Combining classical `ECDHE` and `ML-KEM` guarantees confidentiality holds if *either* classical elliptic curves *or* `ML-KEM` survives — neutralizing premature risk if an unseen bug hits either half. Watch **UDP/QUIC fragmentation, TLS ClientHello middleboxes, and `JWT` HTTP header limits** when rolling out multi-kilobyte keys and signatures.

### 3 · Can AI break PQC? Separating hype from real 2024–2026 breaks

Whenever a paper announces "AI attacks lattice crypto," engineering leaders ask whether `ML-KEM` just fell. The primary evidence splits sharply across three tiers:

| Attack tier | Targets | Can AI break it today? | Verified empirical result | Engineering takeaway |
|---|---|---|---|---|
| **1 · NIST standard PQC math** | `ML-KEM` (`FIPS 203`), `ML-DSA` (`FIPS 204`), `SLH-DSA` (`FIPS 205`) | **No** | Meta AI's `SALSA` → `Salsa Fresca` (`2024`) only recover **sparse, small-secret LWE** (some experimental Homomorphic Encryption setups), **not** NIST's dense Module-LWE secrets | Standardized NIST PQC math remains unbroken; continue deploying hybrid `ML-KEM` |
| **2 · AI-assisted cryptanalysis on newer candidates** | Candidate / unstandardized schemes (`e.g. HAWK`, custom research ciphers) | **Yes — accelerating (`2026`)** | Anthropic researchers ([`ePrint 2026/1593`](https://eprint.iacr.org/2026/1593)) used frontier AI to help halve `HAWK`'s SVP dimension (`HAWK-512`: $2^{150} \to 2^{108}$), prompting **HAWK's NIST withdrawal** | Demand **hybrid TLS** + **mathematical diversity** (`HQC` backup, `SLH-DSA`) rather than betting solely on one new family |
| **3 · Implementation timing & `DL-SCA` side channels** | Real software & hardware running `ML-KEM` / `ML-DSA` | **Yes — practical today** | **`KyberSlash`** ([`ePrint 2024/1049`](https://eprint.iacr.org/2024/1049)) leaked Kyber keys via division timing; deep-learning power/EM attacks recover `ML-DSA` keys in ~`300` traces on Cortex-M4 ([`ePrint 2026/056`](https://eprint.iacr.org/2026/056)) | **Never roll your own PQC or ship unreviewed LLM crypto code (`F18`);** use audited constant-time libraries & masked hardware |

> [!WARNING]
> **Implementation bugs (`KyberSlash`) and AI-generated crypto pitfalls fail long before math breaks:** When developers use coding assistants ([`P10`](../02-how-ai-and-agents-work/P10-coding-agents-and-sdlc.md)) to port PQC or custom auth helpers, LLMs frequently emit non-constant-time branches, integer divisions on secrets (`KyberSlash`), hardcoded salts, or `ECB` mode. Always consume vetted constant-time libraries (`BoringSSL`, `OpenSSL 3.5+`, `liboqs`/`mlkem-native` audited releases) and disallow raw LLM-authored crypto code in CI.

<details><summary><b>🔴 301 Go deeper: Primary papers on AI cryptanalysis &amp; side-channel attacks (2024–2026)</b></summary>

- **ML attacks on sparse-secret LWE (`SALSA` → `Salsa Fresca`, 2022–2024):** Wenger et al. ([`arXiv:2207.04785`](https://arxiv.org/abs/2207.04785)), `SALSA VERDE` ([`arXiv:2306.11641`](https://arxiv.org/abs/2306.11641)), `Salsa Fresca` (Stevens et al., [`arXiv:2402.01082`](https://arxiv.org/abs/2402.01082)), and Nolte et al.'s *The cool and the cruel* ([`arXiv:2403.10328`](https://arxiv.org/abs/2403.10328)) train transformers with angular embeddings to solve modular LWE relations, reaching dimension `n = 1024` only when secrets are **sparse and small** (`Hamming weight` constraints seen in some Homomorphic Encryption profiles). They do **not** break NIST's `ML-KEM` or `ML-DSA`.
- **AI-assisted structural break & NIST withdrawal of `HAWK` (Jul 2026):** Straznickas & Weis ([`ePrint 2026/1593`](https://eprint.iacr.org/2026/1593)) found a Galois-involution reduction mapping `HAWK-n` key recovery deterministically to SVP in dimension `n/2 + 1` (cutting `HAWK-512` gate cost from $2^{150}$ to $2^{108}$ and `HAWK-1024` from $2^{288}$ to $2^{182}$, recovering an experimental `HAWK-256` key in hours). Developed with AI-agent exploration (*Claude Mythos Preview*), the finding triggered **HAWK's withdrawal** from NIST Round 3 — while the authors explicitly proved the reduction **does not transfer to `Falcon` (`FN-DSA`)** or `ML-KEM`/`ML-DSA`.
- **`CryptanalysisBench` (Jul 2026):** Fluri, Shafran, Carlini, Jagielski, Nasr, Dunkelman, Ronen, and Tramèr ([`arXiv:2607.18538`](https://arxiv.org/abs/2607.18538)) benchmark frontier LLMs across `191` cryptanalysis tasks from four NIST competitions, breaking `65%–86%` of Tier-1 weak schemes plus `6–12` full-strength Tier-2 targets and surfacing novel flaws in `SpoC` AEAD and `KINDI`'s CCA proof.
- **Timing & Deep-Learning Side-Channel Attacks (`KyberSlash` & `TCHES 2025–2026`):**
  - *KyberSlash* (Bernstein et al., `TCHES 2025`, [`ePrint 2024/1049`](https://eprint.iacr.org/2024/1049)): non-constant-time division instructions recovered Kyber keys in minutes to hours across reference and downstream libraries before vendor patches.
  - *`ML-DSA` rejection-sampling leakage:* Zhou et al. (`TCHES 2025`, [`ePrint 2025/214`](https://eprint.iacr.org/2025/214)) recovered `Dilithium-2/3/5` keys with single-trace NTT power leakage via ILP; Zhao et al. ([`ePrint 2026/056`](https://eprint.iacr.org/2026/056)) introduced a non-profiling Public-based Template Attack recovering `ML-DSA-44` keys in ~`300` ARM Cortex-M4 traces (even in hedged mode).
  - *Open `ML-KEM` DL-SCA benchmarks:* Magazin & Abdellatif (Ledger, [`ePrint 2026/1851`](https://eprint.iacr.org/2026/1851)) released `200k` EM traces per implementation (`reference`, `pqm4`, first-order masked `mkm4`) targeting decapsulation polynomial multiplication.

</details>

### 4 · Transition timelines & migration sequence (`2026` standards snapshot)

| Standard / mandate | Status (`Dec 2026`) | Key deadlines | Practical enterprise meaning |
|---|---|---|---|
| **[`NIST IR 8547`](https://doi.org/10.6028/NIST.IR.8547)** *(Transition to PQC)* | **Finalized Oct 27, 2026** | All classical asymmetric (`RSA`, `ECDSA`, `EdDSA`, `ECDH`, `DH`) **deprecated after 2030**, **disallowed after 2035** (`US Federal high-impact: KEM 2030, Sigs 2031`) | Larger RSA keys (`RSA-4096`) buy **zero** extension past 2030 — migrate to crypto-agility now |
| **NSA `CNSA 2.0`** *(National Security Systems)* | Active | Exclusively PQC: software/firmware & network equipment **2030**; OS & web/cloud **2033**; full transition **2035** | Sets procurement bar for regulated cloud, defense, and hardware vendors (`SKU`/`GPU` roots) |

**Practical rollout sequence (`crypto-agility`):**

1. **Inventory (`CBOM` in 30 days):** Scan TLS endpoints, internal mTLS meshes, model/MCP signing keys, `KMS` envelope configs, and hardware HSM/GPU attestation chains to build a **Cryptographic Bill of Materials (`CBOM`)** (`extending CycloneDX AI BOM` in [`D14`](../07-defenses/operating/D14-ai-supply-chain-program.md)).
2. **Protect data in transit (`90 days`):** Turn on hybrid **`X25519MLKEM768` (`RFC 10024`)** at ingress CDNs, load balancers, PrivateLink/PSC bridges, and training/corpus pipelines, plus **`AES-256` (`CMEK`)** at rest.
3. **Prepare PKI & signing (`before 2030`):** Ensure CI signing (`Sigstore`, OCI modelcars [`K25`](../07-defenses/techniques/K25-safe-model-formats.md), MCP manifests [`K16`](../07-defenses/techniques/K16-tool-definition-pinning.md)), vendor TPRM (`ASP-X07`), and GPU Confidential Computing hardware refresh cycles support `ML-DSA` / `SLH-DSA` upgrades without code rewrites.

## 🤖 Why it matters for AI

AI platforms handle **unusually asymmetric data lifetimes** — making PQC priority triage straightforward when mapped across your architecture:

| AI asset or channel | Retention / exposure horizon | Quantum (`HNDL`) priority | Concrete primer control & action |
|---|---|---|---|
| **Training corpora, vector indexes & `WORM` forensic vaults** | `5–30+` years (IP, PII, medical/financial records) | **🔴 High — act now (`hybrid TLS + AES-256`)** | Enable hybrid `RFC 10024` TLS across connectors/PrivateLink and **`AES-256` `CMEK`** ([`D15`](../07-defenses/operating/D15-data-governance.md), [`K30`](../07-defenses/techniques/K30-observability.md)) |
| **Proprietary weights, `LoRA` adapters & GPU `CC` attestation** | Multi-year weight lifetime; `3–5 yr` GPU hardware cycle | **🟡 Medium–High (`transport now, RoT roadmap`)** | Pull weights over hybrid TLS [`S14`](../08-system-design/S14-llm-serving-platform.md); verify vendor PQC hardware RoT & `ML-DSA` roadmap in TPRM ([`X07`](../09-practice/ai-launch-governance.md)) |
| **Model & MCP manifest signing (`Sigstore` / `SHA-256`)** | Point-in-time verify vs long-lived root CAs | **🟡 Medium (`crypto-agility before 2030`)** | Keep `SHA-256` / Sigstore verification ([`K16`](../07-defenses/techniques/K16-tool-definition-pinning.md), [`K25`](../07-defenses/techniques/K25-safe-model-formats.md)); design PKI & verify wrappers to rotate cleanly to `ML-DSA` |
| **Short-lived OAuth / `DPoP` tokens (`5–15 min` TTL)** | Minutes — stale long before offline decryption matters | **🟢 Low HNDL (`harden transport first`)** | Keep short TTLs (`F09`, `K20`); protect refresh paths with hybrid TLS rather than stuffing multi-KB PQC sigs everywhere today |

## Common misconceptions

- **Misconception:** "Switching from `RSA-2048` to `RSA-4096` makes us quantum-safe until 2040." **Correction:** Shor's algorithm scales polynomially — `NIST IR 8547` deprecates *all* RSA and ECC key sizes together after **2030**.
- **Misconception:** "Post-quantum cryptography means throwing away `AES-256` and `SHA-256`." **Correction:** Grover only halves symmetric search strength; `AES-256` retains ~`128`-bit security and `SHA-256` hash digests resist preimage tampering ([`F18`](F18-crypto-secrets.md)).
- **Misconception:** "AI already broke NIST's `ML-KEM` and `ML-DSA` lattice standards." **Correction:** Meta AI's `SALSA` targets sparse small-secret LWE (some Homomorphic Encryption configs), and Anthropic's `HAWK` break (`2026`) hit a candidate scheme later withdrawn — NIST's standardized `ML-KEM` and `ML-DSA` math stays intact.
- **Misconception:** "If no fault-tolerant quantum computer exists today, we can ignore PQC until 2030." **Correction:** Passive adversaries already record sensitive traffic (`HNDL`), and unreviewed legacy PQC libraries already leak keys today via `KyberSlash` timing and `DL-SCA`.

## ✅ Check yourself

<details><summary>Question 1: An enterprise operates an internal RAG bot with 15-minute `JWT` access tokens and a 10-year `WORM` forensic archive holding regulated prompts. Which needs post-quantum TLS protection first, and why?</summary>

The **10-year `WORM` archive** (plus its ingest/connector links) needs hybrid **`X25519MLKEM768` (`RFC 10024`) TLS** + **`AES-256` `CMEK`** immediately against **Harvest Now, Decrypt Later (`HNDL`)**, whereas a 15-minute token expires years before an offline quantum decryptor could replay it ([`D15`](../07-defenses/operating/D15-data-governance.md)).

</details>

<details><summary>Question 2: Summarize accurately how AI interacts with PQC in 2026 across `ML-KEM`, `HAWK`, and `KyberSlash` / `DL-SCA`.</summary>

AI has **not** broken standardized `ML-KEM` / `ML-DSA` (`SALSA` is limited to sparse-secret LWE). However, AI-assisted cryptanalysis accelerated a structural key-recovery reduction against NIST Round-3 candidate **`HAWK`** (`ePrint 2026/1593`), prompting withdrawal, and `KyberSlash` / deep-learning side-channel attacks (`ePrint 2024/1049`, `2026/056`) actively break unmasked or non-constant-time PQC implementations today.

</details>

<details><summary>Question 3: Why do `IETF RFC 10024` and NIST (`HQC` + `SLH-DSA`) emphasize both hybrid modes and mathematical diversity?</summary>

Hybrid `X25519MLKEM768` stays secure if *either* classical ECDHE or `ML-KEM` remains unbroken, while `SLH-DSA` (`hash-based`) and `HQC` (`code-based`) provide non-lattice fallbacks so a sudden mathematical or AI-assisted surprise in one family does not leave PKI or key exchange stranded before 2035 (`NIST IR 8547`).

</details>

## Further reading

- [NIST `FIPS 203` (`ML-KEM`)](https://doi.org/10.6028/NIST.FIPS.203) · [NIST `FIPS 204` (`ML-DSA`)](https://doi.org/10.6028/NIST.FIPS.204) · [NIST `FIPS 205` (`SLH-DSA`)](https://doi.org/10.6028/NIST.FIPS.205)
- [NIST `IR 8547` (*Transition to Post-Quantum Cryptography Standards*, Oct 2026)](https://doi.org/10.6028/NIST.IR.8547) · [NIST `HQC` Selection (Mar 2025)](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption)
- [IETF `RFC 10024` (*Hybrid Key Agreement for TLS 1.3*, Aug 2026)](https://datatracker.ietf.org/doc/rfc10024/) · [Gidney (May 2025), *Factor 2048-bit RSA with <1M Noisy Qubits* (`arXiv:2505.15917`)](https://arxiv.org/abs/2505.15917)
- [Stevens et al. (`2024`), *Salsa Fresca* (`arXiv:2402.01082`)](https://arxiv.org/abs/2402.01082) · [Straznickas & Weis (Jul 2026), *HAWK Key Recovery* (`ePrint 2026/1593`)](https://eprint.iacr.org/2026/1593) · [Fluri et al. (Jul 2026), *CryptanalysisBench* (`arXiv:2607.18538`)](https://arxiv.org/abs/2607.18538)
- [Bernstein et al. (`TCHES 2025`), *KyberSlash* (`ePrint 2024/1049`)](https://eprint.iacr.org/2024/1049) · [Zhao et al. (`2026`), *Non-Profiling `ML-DSA` Attack* (`ePrint 2026/056`)](https://eprint.iacr.org/2026/056) · [Magazin & Abdellatif (`2026`), *Ledger `ML-KEM` EM Dataset* (`ePrint 2026/1851`)](https://eprint.iacr.org/2026/1851)
- [F18 · Cryptography & secrets essentials](F18-crypto-secrets.md) · [D15 · Data governance](../07-defenses/operating/D15-data-governance.md) · [D16 · Standards map](../07-defenses/operating/D16-standards-map.md) · [K25 · Safe model formats](../07-defenses/techniques/K25-safe-model-formats.md) · [S14 · Multi-tenant LLM serving](../08-system-design/S14-llm-serving-platform.md)

---
<!-- BEGIN:NAV -->
[⬅ Prev: F22 · Fundamentals → AI cheat sheet](F22-fundamentals-to-ai-cheatsheet.md) · [📚 Part 1](README.md) · [Next: P01 · Machine learning in 10 minutes ➡](../02-how-ai-and-agents-work/P01-ml-in-10-minutes.md) · [🏠 Home](../README.md)
<!-- END:NAV -->