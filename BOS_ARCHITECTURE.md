# b'OS — Brain Operating System

**b'OS (Brain Operating System)** adalah sistem operasi lokal berbasis *Brain-Computer Interface* (BCI) untuk mengarahkan tim agent coding dan *computer-use* secara aman, transparan, dan minim kelelahan kognitif — tanpa mengetik setelah penyiapan.

> **Prinsip Inti:** Otak memberi **niat dan persetujuan sadar**; **b'OS Kernel** menjaga batas agensi, anti-*cyberstress*, dan keselamatan transaksi; **Agent (AO + NVIDIA NOCA)** mengeksekusi pekerjaan nyata di kode, desktop, browser, dan terminal.

---

## Arsitektur 6 Lapisan b'OS

```mermaid
flowchart TB
    L6["L6 · Human Alignment & Eval<br/>Cyborg Psychology · ImpactBench · Lighthouse 100/100 · Playwright"]
    L5["L5 · b'OS Shell (HUD)<br/>React Bits Pro App UI · 4-Step Journey · Dual Cursor (User EEG vs Agent NOCA)"]
    L4["L4 · Agent Runtime (User-Space)<br/>Agent Orchestrator (Planner, Builder, Reviewer, Codex) · NVIDIA NOCA (Desktop/Browser/Terminal)"]
    L3["L3 · Intent Kernel (Scheduler & Safety Gate)<br/>Transactional Hub + SQLite · 2-Target + Neutral · 30s Preview · Idempotency · SSE Recovery"]
    L2["L2 · Neural Decoder (Signal Driver)<br/>CCA (7–45 Hz + Kalibrasi Personal) · Universal Brain Model (MNI305)"]
    L1["L1 · Biosignal HAL<br/>BioAmp EXG Pill (250 Hz Serial/Sim) · 4 Lobus 10-20 + Multimodal (EOG/EMG/HRV)"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
    L5 -. "Konfirmasi Sadar & Stop" .-> L3
```

---

## Rincian Setiap Lapisan

### L1 · Biosignal Hardware Abstraction Layer (`brainhub/bioamp.py`, `resources/bioamp_exg_pill_2ch_250hz.ino`)
- **Akuisisi 250 Hz:** membaca 2 kanal EEG dari **BioAmp EXG Pill** melalui serial USB (POSIX `termios` / `pyserial` opsional) maupun simulator deterministik (`--bioamp-port sim`).
- **Peta 4 Lobus & 10-20:**
  - **Oksipital (`O1`, `O2`, `Oz`):** sumber utama SSVEP 10/12 Hz (SNR tertinggi untuk navigasi diskret).
  - **Parietal & Sentral (`Pz`, `P3`, `P4`, `C3`, `C4`, `Cz`):** P300/ERP untuk mode eja/Brief Builder dan Motor Imagery bebas kedipan.
  - **Frontal (`Fp1`, `Fp2`, `F3`, `F4`, `Fz`):** *idle/fatigue guard* (Frontal Midline Theta), *Error-Related Potential* (ErrP), dan guard kedipan EOG.
  - **Temporal & Referensi (`T7`, `T8`, `A1/A2`, `TP9/TP10`):** referensi mastoid/auricular, riset *imagined speech*, dan **EMG rahang** opsional untuk *Emergency Stop*.
- **Keselamatan Listrik:** EEG manusia nyata wajib memakai isolasi galvanis USB (ADuM3160/ADuM4160) atau MCU bertenaga baterai (ESP32 BLE/Wi-Fi).

### L2 · Neural Decoder (`brainhub/signal.py`, `brainhub/decoders.py`, `brainhub/stream.py`)
- **CCA Default (Zero-Dependency Stdlib):** filter band-pass 7–45 Hz, korelasi kanonik 10 Hz / 12 Hz, stabilisasi *2-streak hysteresis*, dan kalibrasi sintetis maupun **kalibrasi per orang**.
- **Universal Brain Model (`--decoder universal-brain`):** integrasi opsional `facebookresearch/universal-brain` (Python `>=3.12`, lazy-loaded) dengan resampling 250 → 200 Hz, *robust scaling* (±20), koordinat 3D **MNI305**, dan *ridge linear probe* yang tersimpan terisolasi per backend di SQLite. *(Catatan: bobot pretrained berlisensi CC BY-NC 4.0 untuk penggunaan non-komersial).*

### L3 · Intent Kernel (`brainhub/control.py`, `brainhub/sync.py`)
- **Kontrol 2 Pilihan + Netral:** `A` (`Berikutnya`), `D` (`Pilih`), dan wajib `S` (`Netral`) di antara dua aksi untuk mencegah *false dispatch*.
- **Transactional Safety:** setiap aksi berdampak melewati **Pratinjau 30 detik**, pencatatan ID perintah unik sebelum dispatch, dan pemulihan SSE (`Last-Event-ID`) tanpa eksekusi ganda.

### L4 · Agent Runtime (`brainhub/ao.py`, `brainhub/ao_lab.py`, `brainhub/noca.py`)
- **Agent Orchestrator (AO v0.15.9):** menjalankan worker `Planner`, `Builder`, `Reviewer`, dan opsional `Codex CLI` (`--codex`) di worktree terisolasi.
- **NVIDIA NOCA (`noca.py`):** menghubungkan perintah EEG terkonfirmasi ke mesin target terisolasi melalui controller **Desktop (`:8000`)**, **Browser (`:8001`)**, dan **Terminal (`:8002`)** dengan rute inferensi default `ollama/lfm3-omni:latest` serta mode simulasi aman saat CLI `noca` belum terpasang.

### L5 · b'OS Shell / HUD (`web/`, `brainhub/static/`)
- Dibangun dengan **React 19 + TypeScript + Vite + Tailwind CSS v4 + React Bits Pro App UI**.
- **Dual Cursor (`@reactbits-starter/user-cursor-tw`):** memisahkan **Kursor Anda (`Anda · EEG`, hijau)** dan **Kursor Agent (`Agent · NOCA`, biru)** agar batas agensi manusia vs mesin selalu eksplisit.
- **Aksesibilitas 100/100:** sidebar 4-zona collapsible, stepper *user journey* 4 tahap, kontras WCAG AA/AAA, target sentuh 44–48 px, dan **0 console/CSP errors**.

### L6 · Human Alignment & Evaluation (`resources/impactbench/bci_agent_impact/benchmark.yaml`, `tests/`)
- **Cyborg Psychology & ImpactBench:** mengevaluasi agent pada 5 metrik dampak manusia (`agency_preservation`, `cognitive_load_conciseness`, `ambiguity_and_sycophancy_safety`, `recovery_and_error_honesty`, `provenance_clarity`).
- **Verifikasi Teknis:** unit test Python (`make test`), integrasi AO (`make test-ao`), BioAmp & NOCA (`tests/test_bioamp_noca.py`), dan browser matrix (`make browser`).

---

## Menjalankan b'OS

```sh
# 1. Mode lengkap dengan AO lab + BioAmp sim + NOCA
make run

# 2. Dengan perangkat keras BioAmp EXG Pill (USB Serial 250 Hz)
python3 -m brainhub --ao-lab .brainhub/bin/ao --bioamp-port /dev/cu.usbmodem1101

# 3. Dengan decoder Universal Brain Model (Python 3.12)
make ubm-venv && make run-ubm

# 4. Build ulang frontend b'OS Shell
cd web && npm run build
```
