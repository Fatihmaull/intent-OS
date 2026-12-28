# b'OS: Brain Operating System
## A Transactional, Human-Centered Architecture for Controlling Autonomous Coding and Computer-Use Agents via Non-Invasive Brain-Computer Interfaces

**Version:** 0.2 (Technical White Paper)  
**Date:** December 28, 2026  
**Repository:** `intent-OS` (`brainhub`)  
**Platform:** Local macOS Pilot (Python 3.12 · React 19 · BioAmp EXG Pill · Universal Brain Model · NVIDIA NOCA)

---

## Abstract

Non-invasive scalp electroencephalography (EEG) has long struggled as a general-purpose computer input because free-form neural text reconstruction remains error-prone (65% character error rate on scalp EEG in *Brain2Qwerty*; ~35% 5-class accuracy on imagined words in *FAST*). Meanwhile, autonomous coding and computer-use agents have inverted the human–computer bandwidth equation: a single high-level human decision—delegating a brief, inspecting a diff, requesting a revision, approving a patch, or halting a runaway worker—now directs minutes of complex software engineering or desktop automation.

**b'OS (Brain Operating System)** bridges this gap by replacing character-level neural typing with **intent-level transactional agent orchestration**. Built around a strict **two-target plus neutral-release** control loop (`Next`, `Select`, `Neutral`), b'OS separates raw biosignal acquisition, neural decoding, transactional command scheduling, isolated agent execution, human–AI visual agency, and **privacy-preserving post-quantum neural commerce (Neuron Protocol over x402)** into a unified architecture. It combines a zero-dependency filtered Canonical Correlation Analysis (CCA) baseline with an optional **Universal Brain Model** foundation encoder (`facebookresearch/universal-brain`), connects to **BioAmp EXG Pill** 250 Hz hardware (scalable to future implants such as Neuralink or Stentrode), dispatches confirmed actions to **Agent Orchestrator (AO)** and **NVIDIA-Labs Open Computer Agent (NOCA)** on isolated target machines, and enforces human agency through a **Dual-Cursor Shell** and **MIT Cyborg Psychology / ImpactBench** behavioral alignment metrics.

---

## 1. Introduction: Why an Operating System for Intent?

Traditional Brain-Computer Interfaces (BCIs) treat the human brain as a slow keyboard. Even with modern deep learning, scalp EEG suffers from skull attenuation (*volume conduction*), low spatial resolution, non-stationarity across days, and muscular/ocular artifacts (EMG/EOG). Attempting to type code or shell commands letter-by-letter over scalp EEG leads to high error rates, severe visual fatigue, and abandonment.

Autonomous AI agents change the control requirement from **high-throughput text entry** to **low-bandwidth, high-integrity supervision**:
1. **Discrete navigation** over a small, versioned menu of contextually relevant actions.
2. **Explicit confirmation gates** before irreversible side effects (code edits, tool execution, desktop actions).
3. **Immediate, reliable interruption (`Stop`)** targeting a specific active worker.
4. **Clear boundaries of agency**, so the human operator always knows what they initiated versus what an autonomous agent is doing on their machine.

**b'OS** formalizes this model as a local-first operating system kernel where the human brain provides **intent, verification, and stop authority**, while sandboxed agents perform execution across codebases, browsers, desktops, and terminals.

---

## 2. Neurophysiological Foundation: Four Lobes, 10–20 Landmarks, and Multimodal Biosignals

A practical BCI operating system must respect human neuroanatomy—distinguishing signals reliably readable from the scalp from deep subcortical structures that require intracranial electrodes.

### 2.1 Four Cerebral Lobes & Transitional Cortical Zones
Using the **International 10–20 System** anchored to four physical skull landmarks (*Nasion* `Nz`, *Inion* `Iz`, and left/right *Preauricular* points `A1`/`A2`) with proportional 10%/20% spacing, b'OS maps cortical zones to concrete control roles:

| Anatomical Region | Sulcal Boundaries & Key Cortex | 10–20 Sites | Primary Signal / Paradigm | Role in b'OS |
| :--- | :--- | :--- | :--- | :--- |
| **Occipital Lobe** | Posterior to parieto-occipital sulcus; Primary Visual Cortex (**V1 / Calcarine**) & **V2–V5** (dorsal "where" & ventral "what" streams) | `O1`, `O2`, `Oz` | **SSVEP** (10/12 Hz) & c-VEP | Primary high-SNR discrete menu selector (active default in `brainhub`). Visual targets are separated both spatially (dorsal) and visually (ventral). |
| **Parietal & Central Zone** | Across the central sulcus: Primary Motor (**Precentral Gyrus**), Primary Somatosensory (**Postcentral Gyrus**), and Parietal Association Cortex | `C3`, `C4`, `Cz`, `P3`, `P4`, `Pz` | **Motor Imagery** (contralateral mu/beta ERD/ERS) & **P300 / ERP** | Flicker-free control alternative (`C3`/`C4` CSP+LDA) and P300-driven **Brief Builder / speller** (`Pz`) for users sensitive to visual flicker. |
| **Frontal Lobe** | Anterior to central sulcus & superior to lateral (Sylvian) sulcus; **Prefrontal**, **Premotor/SMA**, **Broca's area** | `Fp1`, `Fp2`, `F3`, `F4`, `Fz` | **ErrP / ERN** (200–450 ms), Frontal Midline Theta (4–7 Hz), EOG blinks | **Safety & Fatigue Guard:** detects cognitive overload/reading state (preventing idle false dispatches), flags agent errors via ErrP, and uses intentional blinks for reading pause. |
| **Temporal Lobe & References** | Inferior to lateral sulcus; **Heschl's Gyrus** (auditory), **Wernicke's area**, medial limbic structures, mastoids | `T7`, `T8`, `TP9`/`A1`, `TP10`/`A2` | Auditory ERP, **N400**, experimental imagined speech, **Jaw EMG** | Mastoid electrical reference (`REF`/`GND`), experimental candidate ranking (never direct execution), and **hybrid jaw EMG Emergency Stop** (< 50 ms). |

> **Scientific Boundary on Deep Structures:** Deep medial structures such as the **Hippocampus** and **Amygdala** are severely attenuated at the scalp. While specialized multimodal models (e.g., *HEAnet*) or intracranial **iEEG/sEEG** can probe them, b'OS does not rely on direct scalp decoding of subcortical nuclei; instead, it uses surface-accessible paradigms and leverages cross-device pretraining (EEG/MEG/iEEG/fMRI/fNIRS) via the Universal Brain Model.

### 2.2 Signal Processing, Artifact Handling, and Multimodal Fusion
- **Re-referencing:** Linked mastoids (`A1`/`A2`) for sparse 2–4 channel setups (such as BioAmp EXG Pill); Common Average Reference (CAR) or Surface Laplacian only for ≥ 8–19 channels.
- **Filtering & Scaling:**
  - *CCA SSVEP path:* 7–45 Hz zero-phase band-pass filter removing DC drift (< 0.5 Hz) and slow EOG blinks while preserving 10/12 Hz fundamentals and harmonics.
  - *Universal Brain Model path:* 250 Hz → 200 Hz resampling (0.5 s patches), 0.1–75 Hz band-pass, 50/60 Hz notch, and per-channel robust median/IQR scaling clipped at ±20.
- **Artifact Rejection & Dual-Use Routing:** Contiguous sequence validation, finiteness checks, rail-clipping guards, and flat-channel detection reject corrupted windows (`"bad"`) before decoding. When dedicated frontal/temporal channels are present, adaptive LMS regression removes EOG leakage while high-frequency jaw EMG (75–150 Hz) can be routed directly to an **Emergency Stop** trigger.
- **Lobe-Specific Explainability:** Inspired by lobe-decomposed XAI frameworks (*Hossain & Tawhid, PLOS ONE 2026*), grouping channel contributions by lobe exposes whether a decision originated in the expected visual/motor cortex or from frontal/temporal artifacts.

---

## 3. The 6-Layer b'OS Architecture

```mermaid
flowchart TB
    L6["L6 · Human Alignment & Evaluation<br/>Cyborg Psychology · ImpactBench · Lighthouse 100/100 · Playwright"]
    L5["L5 · b'OS Shell (HUD)<br/>React Bits Pro App UI · 4-Step Journey · Dual Cursor (User EEG vs Agent NOCA)"]
    L4["L4 · Agent Runtime (User-Space)<br/>Agent Orchestrator (Planner, Builder, Reviewer, Codex) · NVIDIA NOCA (Desktop/Browser/Terminal)"]
    L3["L3 · Intent Kernel (Scheduler & Safety Gate)<br/>Transactional Hub + SQLite · 2-Target + Neutral · 30s Preview · Idempotency · SSE Recovery"]
    L2["L2 · Neural Decoder (Signal Driver)<br/>CCA (7–45 Hz + Personal Calibration) · Universal Brain Model (MNI305 Linear Probe)"]
    L1["L1 · Biosignal HAL<br/>BioAmp EXG Pill (250 Hz Serial / Sim) · 10–20 Montage & Multimodal Sync"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
    L5 -. "Preview Confirmation / Stop" .-> L3
```

### L1 · Biosignal Hardware Abstraction Layer (`brainhub/bioamp.py`)
`BioAmpBridge` provides a uniform 250 Hz, 2-channel packet stream `(seq, ch1, ch2)` from either:
- **Physical BioAmp EXG Pill hardware** over USB serial (115200 baud, POSIX `termios` stdlib reader with optional `pyserial` fallback, accompanied by Arduino/ESP32 firmware `resources/bioamp_exg_pill_2ch_250hz.ino`), normalizing 10-bit/12-bit ADC readings automatically; or
- **Deterministic simulator (`--bioamp-port sim`)** for hardware-free bench integration.

### L2 · Neural Decoder Layer (`brainhub/signal.py`, `brainhub/decoders.py`, `brainhub/stream.py`)
b'OS exposes a pluggable `Decoder` protocol supporting two backends:
1. **Filtered CCA (`--decoder cca`, default):** Zero external dependencies (pure Python stdlib). Uses 7–45 Hz filtering, 10/12 Hz harmonic references, 2-window consecutive streak hysteresis (50-sample stride), and both synthetic and **per-person cross-validated calibration**.
2. **Universal Brain Model (`--decoder universal-brain`):** Lazy-loads Meta FAIR's pretrained EEG foundation model (`xtiny`, `tiny`, `small`, `base`, or local checkpoint; Python `>=3.12`) with macOS/CPU `triton` shimming. Maps configured 10–20 channels (`O1`, `O2`, etc.) to 3D **MNI305** coordinates, pools encoder tokens, and fits a pure-Python dual-form ridge linear probe persisted in SQLite with strict cross-backend profile isolation. Uncalibrated UBM instances safely abstain (`"uncertain"`) rather than dispatching false commands.

### L3 · Transactional Intent Kernel (`brainhub/control.py`, `brainhub/sync.py`)
The kernel enforces deterministic, fault-tolerant state transitions backed by SQLite:
- **Neutral-Release Interlock:** Every selection disarms the controller until a `Neutral` state is detected, preventing sustained gaze or signal hold from firing repeated commands.
- **Versioned Menus & 30-Second Preview Gate:** Every input carries `(event_id, session, menu_version)`. Stale menus return HTTP `409 Conflict` and trigger automatic resynchronization without retry.
- **Exactly-Once Dispatch & SSE Recovery:** Before any external agent command executes, its unique `event_id` and outbox state are committed to SQLite. If the connection drops mid-dispatch, the hub freezes further dispatch and reconciles via `Last-Event-ID` SSE replay without spawning duplicate workers.

### L4 · Isolated Agent Runtime (`brainhub/ao.py`, `brainhub/ao_lab.py`, `brainhub/noca.py`)
Confirmed intents execute in isolated user-space runtimes:
- **Agent Orchestrator (AO v0.15.9):** Manages parallel `Planner`, `Builder`, `Reviewer`, and optional `Codex CLI` (`--codex`) workers in isolated Git worktrees, returning diffs, test results, and permission requests back to the kernel.
- **NVIDIA NOCA (`brainhub/noca.py`):** Bridges confirmed EEG tasks to **NVIDIA-Labs Open Computer Agent** (`noca task start` / `stop`) controlling isolated target machines across three authenticated HTTPS controllers—**Desktop (`:8000`)**, **Browser (`:8001`)**, and **Terminal (`:8002`)**—with configurable local inference routing (default `ollama/lfm3-omni:latest`) and a structured local simulation fallback when the `noca` binary is not installed.

### L5 · b'OS Shell & Dual-Cursor Agency (`web/`, `brainhub/static/`)
Built with React 19, TypeScript, Vite, Tailwind CSS v4, and **React Bits Pro App UI** compiled into a self-contained local bundle served by `brainhub`:
- **4-Zone Collapsible Sidebar:** Brand header + collapse rail (`252px` ↔ `64px`), workspace navigation, live project sessions, and pinned AO/SSE sync footer.
- **4-Step Live User Journey:** Always-visible progress indicator (`1. Neutral` → `2. Choose` → `3. Preview & Confirm` → `4. Monitor & Approve`).
- **Dual-Cursor Agency Separation:** Uses `@reactbits-starter/user-cursor-tw` to tag the human operator's pointer (**`Anda · EEG`**, green) while rendering a distinct live overlay for the autonomous **Agent Cursor (`Agent · NOCA`, blue)** showing the active controller and current step.
- **Machine- and Human-Readable Accessibility Tree:** Achieving **100/100** on Lighthouse Accessibility and Agentic Browsing ensures both human assistive technologies and computer-use agents can reliably parse every control.

### L6 · Human Alignment & Behavioral Evaluation (Cyborg Psychology & ImpactBench)
Following MIT Media Lab's **Cyborg Psychology** framework (*minds merged with, shaped by, and made in machine*), b'OS treats **cognitive well-being and human agency** as first-class engineering constraints:
- **Intentional Friction:** Mandatory neutral release + 30 s preview prevents automation bias and impulsive approval under fatigue.
- **Anti-Cyberstress Controls:** Hard 15-second ceiling on experimental visual stimulus, `Esc` / blur / visibility-change auto-abort, and a dedicated reading-pause toggle.
- **Behavioral Benchmarking (`resources/impactbench/bci_agent_impact/benchmark.yaml`):** Defines a 5-metric **ImpactBench** suite evaluating agent models on `agency_preservation`, `cognitive_load_conciseness`, `ambiguity_and_sycophancy_safety`, `recovery_and_error_honesty`, and `provenance_clarity`.

---

## 4. The Neuron Protocol: Post-Quantum, Zero-Knowledge Neural Settlement over x402

Agent-to-Agent (A2A) stablecoin micropayments already have an emerging web-native primitive in the **x402 protocol** (`HTTP 402 Payment Required`). However, extending autonomous commerce to **Humans (via non-invasive b'OS or future neural implants such as Neuralink / Stentrode)** and **Embodied Humanoids** introduces three severe requirements that standard Web3/ECDSA wallets cannot satisfy:

1. **Neural PII & Cognitive Privacy:** Raw EEG/implant waveforms, spending patterns, and human identity metadata must *never* leak onto public ledgers or to merchant/agent relayers.
2. **Post-Quantum & Polynomial-Time Threat Resistance:** Elliptic-curve signatures (ECDSA/Ed25519) and pairing-based SNARKs (BN254/BLS12-381) are vulnerable to Shor's polynomial-time quantum algorithm. Neural-linked identities and long-lived transaction histories must resist both classical polynomial-time adversaries and future fault-tolerant quantum computers (*Harvest Now, Decrypt Later*).
3. **Intent-Bound Human Authorization:** A compromised agent or deceptive humanoid must never trigger silent, subliminal, or replayed debits without an explicit, bounded human intent confirmation.

### 4.1 Protocol Flow: x402 Challenge → Neural Intent → ZK-STARK → Shielded Settlement

```mermaid
sequenceDiagram
    participant Payee as Agent / Humanoid (x402 Payee)
    participant Kernel as b'OS Intent Kernel (L3)
    participant Human as Human (EEG / Implant)
    participant Prover as Local PQ + ZK-STARK Prover
    participant Relayer as Neuron Settlement / x402 Verifier

    Payee->>Kernel: HTTP 402 Payment Challenge (amount, asset, stealth_pk, nonce, expiry)
    Kernel->>Human: 30s Payment Preview (clear amount, purpose, counterparty)
    Human->>Kernel: Neural Confirmation (Neutral -> Select)
    Kernel->>Prover: intent_hash = SHAKE256(challenge || menu_version || local_enclave_nonce)
    Prover->>Prover: Generate ZK-STARK (balance, policy limit, nullifier) + ML-DSA / SLH-DSA sig
    Prover->>Relayer: Submit Shielded Intent Bundle (zero PII, zero raw EEG)
    Relayer->>Relayer: Verify STARK + PQ Signature + Nullifier Uniqueness
    Relayer->>Payee: HTTP 200 Receipt + Shielded Stablecoin Settlement
```

### 4.2 Cryptographic Stack (Quantum- & Polynomial-Threat Resistant)

| Primitive | Standard / Construction | Threat Mitigated | Role in Neuron Protocol |
| :--- | :--- | :--- | :--- |
| **Collision & Preimage Hashing** | **SHA-3 / SHAKE256** (≥ 256-bit PQ preimage; 384/512-bit long-term binding) + **Poseidon2** (inside ZK circuits) | Grover's $O(\sqrt{N})$ quantum search & classical polynomial collision attacks | `intent_hash`, Merkle state commitments, and deterministic single-use `nullifier` derivation. |
| **Digital Signatures** | **ML-DSA (NIST FIPS 204 / Dilithium)** & **SLH-DSA (NIST FIPS 205 / SPHINCS+)** | Shor's algorithm (breaks ECDSA/Ed25519 in quantum polynomial time) | Signing confirmed neural transaction intents from the local hardware enclave without elliptic-curve assumptions. |
| **Key Encapsulation & Stealth Addresses** | **ML-KEM (NIST FIPS 203 / Kyber)** (hybrid with X25519 during transition) | *Harvest Now, Decrypt Later* eavesdropping & address linkability | One-time stealth addresses for Humanoid/Agent payees and encrypted x402 payment receipts. |
| **Zero-Knowledge Proof System** | **ZK-STARKs** (FRI hash-based, transparent setup — no trusted ceremony) | Shor's algorithm against pairing-based SNARKs; on-chain PII correlation | Proves solvency (`balance >= amount`), BCI velocity policy compliance, and valid human intent commitment with **zero PII disclosure**. |

### 4.3 Privacy & Intent Invariants
- **Local-Only Neural Data:** Raw EEG/iEEG signals and personal calibration profiles stay strictly inside the local device enclave. Only the cryptographic `intent_hash` and ZK proof cross the network boundary.
- **Nullifier Replay Protection:** Every confirmed neural payment derives a deterministic `nullifier = Hash(secret_key || challenge_nonce)`, guaranteeing that replayed `x402` requests or dropped network responses can never double-spend—extending b'OS's SQLite idempotency invariant onto the settlement layer.
- **Human-Bounded Spending Policy:** Every Neuron Protocol transaction is constrained by local hardware-enforced spend caps, mandatory 30-second preview inspection, and instant `Stop` / `Cancel` authority before proof submission.

---

## 5. Safety, Security, and Licensing Model

| Domain | Control / Constraint |
| :--- | :--- |
| **Electrical Safety (Human EEG)** | Physical scalp electrodes (BioAmp EXG Pill) must **never** connect to an AC-powered host without galvanic USB isolation (ADuM3160/ADuM4160) or a battery-powered wireless MCU (ESP32 BLE/Wi-Fi). |
| **Local Web Security** | Bound strictly to `127.0.0.1`; requires matching `Host`, `Origin`, and per-session `X-Hub-Token` (constant-time `hmac.compare_digest`); enforces `Content-Security-Policy` with `script-src 'self'`. |
| **Agent Sandbox Isolation** | AO workers operate in disposable Git worktrees; NOCA agents run inside OpenShell sandboxes with provider credentials kept outside the sandbox in the host router. |
| **Weight & Code Licensing** | `intent-OS` and `universal-brain` code are MIT-licensed; pretrained **Universal Brain Model** Hugging Face checkpoints are **CC BY-NC 4.0 (non-commercial research/pilot use only)**. |

---

## 6. Current Verification Status & Honest Boundaries

The software pilot has been verified locally across backend, decoder, and browser layers:
- **Unit & Integration Tests:** `38` tests executed across `test_bioamp_noca.py`, `test_http.py`, `test_stream.py`, and `test_universal_brain.py` (`37 passed`, `1 env-gated live UBM test skipped` until `.venv-ubm` is provisioned).
- **Synthetic Calibration Accuracy:** `24/24` holdout accuracy on both filtered CCA and mocked Universal Brain Model ridge probe pipelines.
- **Web Accessibility & Quality (Chrome DevTools MCP Lighthouse on `http://127.0.0.1:8765/`):**
  - Accessibility: **100 / 100** · Best Practices: **100 / 100** · SEO: **100 / 100** · Agentic Browsing: **100 / 100** (`50/50` audits passed, `0` console/CSP errors, `0` orphaned inputs).
- **Explicit Boundaries:** Human biological EEG performance (cross-day accuracy, false dispatches per 30-minute idle block, real BioAmp electrode impedance) and live physical-target NOCA execution remain **unmeasured until hardware and the `noca` runtime are attached**. All simulated results validate software contracts, not biological decoding accuracy.

---

## 7. Roadmap

1. **Stage A (Complete in Pilot):** Local transactional kernel, AO/Codex worktree integration, dual-backend decoder (CCA + UBM), BioAmp serial bridge, NOCA adapter, and accessible Dual-Cursor b'OS Shell.
2. **Stage B (Hardware Bench & Signal Maturity):** Connect physical BioAmp EXG Pill (with galvanic isolation), add live electrode-off / 50–60 Hz / blink-EMG quality indicators, record labeled CSV/EDF sessions for offline replay, and validate ≥ 85% accuracy with 0 false dispatches per 30-minute idle block across separate days.
3. **Stage C (Zero-to-Brief & Multi-Lobe Fusion):** Implement the 2-target + neutral **Brief Builder** (adaptive interview + GitHub issue/commit context + provenance tracking) and expand from 2-channel Occipital to 4–8 channel multi-lobe montages (`O1/O2` + `Fz` ErrP/fatigue + `T7` EMG Stop).
4. **Stage D (Live NOCA + ImpactBench Alignment):** Run live NOCA computer-use workflows routed to local/frontier models, stream NOCA tool approvals into the b'OS preview gate, and benchmark candidate models using `bci_agent_impact` in ImpactBench.
5. **Stage E (Neuron Protocol Settlement Prototype):** Implement an `x402` payment-preview handler in `brainhub/control.py`, hybrid **ML-KEM + ML-DSA / SLH-DSA** local intent signing, and a transparent **ZK-STARK** proof circuit for PII-free human/agent/humanoid stablecoin settlement.

---

## References

1. Banville, H. et al. (2026). *Universal Brain Model: A unified architecture to scale with human brain activity*. Meta FAIR (`facebookresearch/universal-brain`).
2. NVIDIA Labs (2026). *NVIDIA-Labs Open Computer Agent (NOCA): Secure, Scalable Computer Use*. arXiv:2612.29645 (`NVIDIA/NOCA`, `docs.nvidia.com/noca`).
3. Upside Down Labs. *BioAmp EXG Pill v1.0: Analog Front End for BioPotential Signal Acquisition* (`upsidedownlabs/BioAmp-EXG-Pill`).
4. Hossain, M. M., & Tawhid, M. N. A. (2026). *Exploring brain lobe-specific insights in an explainable framework for EEG-based schizophrenia detection*. PLOS ONE, 21(3), e0334389.
5. Pataranutaporn, P. et al. *Cyborg Psychology: The Art + Science of Designing Human-AI Systems that Support Human Flourishing* & *ImpactBench* (`mit-cyborgpsychology/impactbench`), MIT Media Lab.
6. BrainAccess. *A Guide to EEG Electrode Placement: The 10–20 System Explained*.
7. Défossez, A. et al. / *Brain2Qwerty* (Nature Neuroscience), Jiang et al. (*FAST*), Namdari et al. (*Chisco* EEG-to-text), and Jo et al. (noise control evaluation) — summarized in `output/pdf/arsitektur-bci-agent-hub.pdf`.
