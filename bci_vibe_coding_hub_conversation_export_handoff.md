# BCI Vibe-Coding Hub & AI Agent Router — Handoff & Conversation Export

Dokumen ini berisi ringkasan arsitektur, *key insights*, dan transkrip lengkap (*chat-by-chat*) dari sesi perancangan **BCI Vibe-Coding Hub** (aplikasi kontrol *multi-agent AI* menggunakan gelombang otak/EEG). Dokumen ini dirancang agar dapat langsung dijadikan konteks (*handoff*) untuk melanjutkan *development* di AI agent lain (seperti Claude Code, Cursor, atau Aider).

---

## 1. Executive Summary & Final Insights

### Tujuan Proyek
Membangun satu *central command hub* & *router* lokal (mirip **9Router** / **Hermes** / **Grokbot**) yang menyatukan seluruh *subscription* AI *coding* dan mengendalikannya secara *hands-free* menggunakan sinyal otak (**EEG**) dengan paradigma **3D Cube Mental Command / SSVEP + EMG Hybrid**.

### Keputusan Arsitektur Final (5 Layer)
1. **Layer 1 — Hardware Acquisition:**
   * **Sweet Spot Efisiensi:** **4 hingga 8 channel** (14+ channel seperti Emotiv Epoc X dinilai *overkill* dan tidak praktis untuk *daily coding*; 1–2 channel terlalu terbatas untuk kubus 3D).
   * **Opsi MVP Hemat (4 Channel):** Konfigurasi *SSVEP + EMG Hybrid* (`AF7, AF8` di dahi untuk fokus/rahang/kedipan + `O1, O2` atau `TP9, TP10` di belakang untuk baca frekuensi kedip layar).
   * **Opsi Pure 3D Cube (8 Channel):** Board berbasis chip **ADS1299** (OpenBCI Cyton / kloningan) fokus di korteks sensorimotorik (`C3, Cz, C4, FC1, FC2, CP1, CP2`) + 1 channel dahi untuk *Jaw Clench*.
   * **Opsi Rp0 (Fase Development Awal):** Gunakan **BrainFlow Synthetic Board** (simulator EEG bawaan Python) atau **MediaPipe Face Mesh** (webcam) agar seluruh *software* selesai dibangun sebelum membeli sensor fisik.
2. **Layer 2 — BCI Signal Engine (`Python 3.11`):**
   * **Stack:** `BrainFlow` (akuisisi stream) + `MNE-Python` (Bandpass 1–40 Hz, Notch 50 Hz) + `pyRiemann` / `CCA` (klasifikasi).
   * **Output:** Memancarkan *Discrete Intent Signals* (`Push`, `Pull`, `Lift`, `Left/Right`, `Jaw Clench`) via **WebSocket (`ws://localhost:8765`)** pada 20–30 Hz.
3. **Layer 3 — Visual HUD Overlay (`Tauri v2` + `React` + `Three.js / R3F`):**
   * Jendela transparan *always-on-top* yang ringan di pojok layar.
   * Merender **Kubus 3D** (*neurofeedback* real-time) + *Confidence Threshold Bar* (merah-kuning-hijau; perintah hanya dieksekusi jika bertahan di zona hijau >1.2 detik) + kotak stimulus frekuensi SSVEP.
4. **Layer 4 — Agent Orchestrator & Context Engine (`FastAPI` / `Go` + `MCP SDK`):**
   * **Context-First Routing:** Memantau direktori kerja (`watchdog`/`fsnotify`), *error logs*, dan `git diff`. Model ringan di *background* selalu menyiapkan 4 kandidat aksi berikutnya agar beban kognitif pindah dari otak ke *Context Engine*.
   * **Eksekusi:** Mengirim perintah ke sesi CLI aktif via `tmux send-keys` atau protokol JSON-RPC **MCP**.
   * **Safety:** Sinyal *Jaw Clench* (artefak otot rahang) langsung memicu `SIGINT` (`Ctrl+C`) sebagai *Emergency Stop* instan jika agent berhalusinasi.
5. **Layer 5 — LLM & Subscription Gateway (`9Router` / `LiteLLM Proxy`):**
   * Menyatukan seluruh *subscription* AI (**Claude Code / OAuth, Cursor, Aider, DeepSeek, Qwen, OpenAI**) ke satu endpoint lokal (`http://localhost:20128/v1`) lengkap dengan *auto-fallback* dan kompresi konteks.

### Pemetaan Arah Kubus 3D ke Aksi Coding
* **Push (Dorong):** `EXECUTE / APPROVE` (jalankan perintah / *accept diff*).
* **Pull (Tarik):** `ROLLBACK / REJECT` (*undo* / `git reset`).
* **Lift (Angkat):** `ESCALATE / ARCHITECT MODE` (oper ke model *reasoning* berat untuk *debugging*/*review*).
* **Left / Right:** `CYCLE AGENT / OPTION` (pindah antar 4 opsi aksi di HUD).
* **Neutral:** `IDLE / OBSERVE` (mencegah *false positive*).
* **Jaw Clench (EMG):** `EMERGENCY STOP` (`Ctrl+C`).

---

## 2. Transkrip Percakapan Lengkap (Chat-by-Chat)

### Turn 1
**User:**
> Kalo aku mau bikin app vibe coding dengan otak saja (pakai eeg) kira kira gimana caranya, aku mau bikin 1 tempat dimana perintah dari otakku yang mengontrol semua ai agent ku dan bisa terkoneksi (kurang lebih app nya seperti 9router atau hermes atau grokbot tapi untuk semua ai subs ku dan mereka bisa diperintah dengan menggunakan gelombang otak saja

**Assistant:**
Untuk membangun aplikasi *vibe coding* berbasis EEG (*Brain-Computer Interface*) yang berfungsi sebagai *central command hub* bagi orkestrasi multi-agent, pendekatannya tidak bisa mengandalkan pembacaan "pikiran teks" secara langsung karena keterbatasan resolusi spasial EEG non-invasif. Arsitektur yang realistis menggunakan kombinasi **Intent/State Classification + P300/SSVEP Selection + Context-Aware LLM Prompt Expansion**.

* **Paradigma Interaksi EEG:**
  * **SSVEP / P300:** Menampilkan 4–8 pilihan aksi di layar yang berkedip pada frekuensi berbeda (8Hz, 10Hz, 12Hz, 15Hz). Menatap kotak 1.5–2 detik mengunci pilihan.
  * **Motor Imagery (MI) & Facial EMG:** Membayangkan gerakan tangan kiri/kanan (*Approve/Reject*), serta artefak otot rahang (*jaw clench*) atau kedipan ganda (*double blink*) sebagai tombol `ENTER` / `INTERRUPT`.
  * **Cognitive State Monitoring:** Rasio Beta/Theta untuk mendeteksi kebuntuan (*cognitive overload*) yang otomatis memicu agent *debugger*.
* **Pipeline End-to-End:** `[EEG Headset] -> [LSL] -> [Python Signal Processing (MNE/BrainFlow/pyRiemann)] -> (WebSocket) -> [Orchestrator Hub (Context Manager, Prompt Synthesizer, Unified API/CLI Bridge)] -> [AI Agents]`.
* **Hardware & Stack:** Muse 2 / Emotiv Insight (prototyping) atau OpenBCI Cyton + Daisy (riset); BrainFlow + LSL; MNE-Python + pyRiemann / Braindecode (EEGNet); FastAPI + WebSockets + Next.js/Tauri + MCP Server.
* **Mekanisme Context-First Routing:** *Dynamic Context Harvesting* (memantau direktori, logs, git diff, PRD) + *LLM Option Generator* (model ringan menyiapkan 4 langkah logis secara real-time di UI SSVEP) + *Brain Selection & Execution*.
* **Tahapan Eksekusi:** (1) Bangun Unified Agent Router tanpa EEG dulu, (2) Integrasi BrainFlow Synthetic Board dengan target latensi <250ms, (3) Kalibrasi SSVEP menggunakan algoritma CCA (*training-free*), (4) Opsional: fusi multimodal dengan *eye-tracking* webcam (MediaPipe).

---

### Turn 2
**User:**
> cek video ini deh sekalian lihat, dia pakai alat EEG buat ngontrol karakter di gta 6, aku juga mau buat yang sama, kalau dia pakai sistem kubus itu coba lihat aja *(melampirkan video `snapgram.io_s77koxmsa4dz.mp4`)*

**Assistant:**
Video tersebut menampilkan kreator Perrikaryal bermain *GTA V* (Fort Zancudo) menggunakan headset **Emotiv Epoc X** (14-channel *saline-based* EEG). "Sistem kubus" di kanan atas adalah **Mental Commands Trainer / BCI 3D Cube** bawaan **EmotivBCI**.

* **Cara Kerja Sistem Kubus di Video:** Pengguna melatih model ML bawaan untuk mengenali pola gelombang otak (*Push, Pull, Lift, Left, Right*) saat membayangkan kubus bergerak. Sinyal di atas *threshold* (bar merah-kuning-hijau) diterjemahkan menjadi tombol keyboard/gamepad via Node-RED/vJoy/PyAutoGUI, digabung dengan *facial expression* & giroskop kepala.
* **Adaptasi untuk Vibe Coding Orchestrator:**
  * *Push* = `EXECUTE / APPROVE`
  * *Pull* = `ROLLBACK / REJECT`
  * *Lift* = `ESCALATE / ARCHITECT MODE`
  * *Left / Right* = `CYCLE AGENT / OPTION`
  * *Disappear / Neutral* = `IDLE / OBSERVE`
* **Pipeline Open-Source (Tanpa Emotiv SDK berbayar):** Visualisasi kubus 3D di **Three.js / React Three Fiber** sebagai *neurofeedback* + **BrainFlow** + klasifikasi **CSP + LDA** atau **pyRiemann** + *Confidence Threshold Bar* (>1.2 detik di zona hijau sebelum eksekusi).
* **Solusi Kelemahan Sistem Kubus:** Karena *Motor Imagery* punya latensi ~1–2 detik dan sensitif terhadap emosi, gunakan kubus hanya sebagai **Discrete State Trigger** (bukan kontrol kontinu), dan pakai **Jaw Clench (EMG)** sebagai *Emergency Stop* (`Ctrl+C`).

---

### Turn 3
**User:**
> aku paling terkendala di hardware nya, karena itu mahal mahal

**Assistant:**
Alternatif menekan biaya hardware tanpa membeli headset belasan juta:
* **Modul Sensor EEG Murah (Mulai ~Rp400 Ribuan):** Modul **TGAM** (*single-channel* 512Hz raw EEG, versi 3.3V / 2.8 / 2.9A) via UART ke ESP32/Arduino, atau sensor **BITalino EEG**.
* **Kit Lengkap Bluetooth & Baterai:** *Brain Wave Sensor Module Kit 2.0 with Bluetooth*, *TGAM 3rd Generation*, atau *Development Kit* dengan HC-05.
* **Alternatif Multi-Channel:** **FreeBCI WiFi-II EEG Acquisition Module ADS1299** (16-channel via WiFi/USB, setara OpenBCI).
* **Opsi Hack Barang Bekas (~Rp200–350 ribu):** Bongkar mainan **Mattel Mindflex** atau **Star Wars Force Trainer** bekas (di dalamnya ada chip NeuroSky TGAM, tinggal solder pin `TX`/`GND` ke HC-05 atau USB-TTL).
* **Opsi Rp0 (Mulai Software Sekarang):** Gunakan **BrainFlow Synthetic Board** (simulator bawaan Python) atau **MediaPipe Face Mesh** via webcam untuk deteksi arah tatapan + gerakan alis/rahang sementara.

---

### Turn 4
**User:**
> coba kira kira gimana software yang paling cocok untuk program vibe-coding hub and router ini dong

**Assistant:**
Arsitektur software terbaik dibagi menjadi 4 layer terpisah agar *real-time* dan tidak memblokir AI agent:
1. **Signal & BCI Engine:** `Python + BrainFlow + pyRiemann` (komunikasi via WebSocket `ws://localhost:8765` atau ZeroMQ).
2. **HUD & 3D Cube Overlay:** `Tauri v2 + React + Three.js (R3F)` (jendela transparan *always-on-top*, jauh lebih ringan dari Electron).
3. **Agent Orchestrator:** `FastAPI (Python) / Go + MCP SDK` (dilengkapi `watchdog`/`fsnotify` untuk pantau file/git, *Dynamic Action Queue* pakai model ringan, dan eksekusi via `tmux send-keys` / MCP).
4. **LLM & Subscription Gateway:** **9Router** (`npx 9router`, endpoint `localhost:20128/v1`, dukung Claude OAuth & *fallback combo*) atau **LiteLLM Proxy** (`localhost:4000`, dukung MCP Gateway terpusat).

**Struktur Direktori Monorepo yang Disarankan:**
```text
neuro-router/
├── apps/
│   └── hud-overlay/          # Tauri v2 + React + Three.js (3D Cube & SSVEP UI)
├── services/
│   ├── bci-engine/           # Python: BrainFlow + pyRiemann + WebSocket server
│   └── orchestrator/         # FastAPI: Git watcher, MCP client, Tmux/CLI bridge
├── config/
│   └── 9router-combos.json   # Konfigurasi routing & fallback antar AI subscription
└── docker-compose.yml        # Menjalankan 9Router / LiteLLM secara lokal
```

---

### Turn 5
**User:**
> coba buatkan gambar arsitektur lengkap nya dengan tech stack masing masing partnya, mulai dari hardware hingga software keseluruhannya

**Assistant:**
*(Menghasilkan diagram arsitektur 5-layer: `BCI VIBE CODING HUB & AI AGENT ROUTER PIPELINE`)*
* **Layer 1 (Hardware Acquisition):** EEG Sensor Headset (TGAM / OpenBCI / Muse) -> Microcontroller & Interface (ESP32 / USB-TTL / BLE) -> UART/BLE.
* **Layer 2 (BCI Signal Engine):** Python 3.11 -> BrainFlow & MNE-Python (Bandpass 0.5–40Hz) -> pyRiemann / CCA Classifier -> Discrete Intent Signals (`Push`, `Pull`, `Lift`, `Left/Right`, `Jaw Clench`) -> WebSocket (`ws://localhost:8765`).
* **Layer 3 (Visual HUD Overlay):** Tauri v2 + React -> Three.js 3D Cube Neurofeedback & SSVEP UI.
* **Layer 4 (Agent Orchestrator & Context Engine):** FastAPI / Go -> Git & File Watcher -> Tmux & MCP Client.
* **Layer 5 (LLM & Subscription Gateway):** 9Router / LiteLLM Proxy (`localhost:20128/v1`) -> Claude Code, Cursor / Aider, DeepSeek / Qwen / OpenAI.

---

### Turn 6
**User:**
> kira kira berapa channel eeg reader yang harus kita punya dan kita beli? aku mau ini berjalan se-efisien mungkin (butuh 2 channel kah atau 14 channel kah?)

**Assistant:**
**4 hingga 8 channel** adalah titik paling efisien (*sweet spot*):
* **1–2 Channel (TGAM):** Paling murah (~Rp400–800 rb), tapi hanya cocok untuk *Single-Button / Sequential Scan* (fokus, kedipan, rahang). Kurang presisi untuk kubus 3D.
* **4 Channel (Muse 2 / 4x BioAmp EXG Pill):** **Efisiensi Biaya Terbaik (MVP).** Sangat cocok untuk **SSVEP 4-Option Grid + EMG Trigger** (`AF7, AF8` di dahi + `O1, O2` atau `TP9, TP10` di belakang).
* **8 Channel (OpenBCI Cyton / ADS1299):** **Sweet Spot Performa-Harga.** Resolusi spasial cukup untuk **Full 3D Cube Mental Command** murni di korteks sensorimotorik (`C3, Cz, C4, FC1, FC2, CP1, CP2`) + 1 channel *Jaw Clench*.
* **14+ Channel (Emotiv Epoc X):** **Overkill & tidak praktis** untuk *daily coding* karena setup bantalan *saline* yang lama.

---

## 3. Immediate Next Steps (Untuk Agent Selanjutnya)

Gunakan daftar berikut sebagai *task list* awal saat melanjutkan di agent *coding*:
1. **Inisialisasi Monorepo:** Buat struktur direktori `neuro-router/` sesuai blueprint di atas.
2. **Setup Layer 5 (Gateway):** Jalankan dan konfigurasi `9router` di `http://localhost:20128/v1`.
3. **Bangun Layer 2 (BCI Simulator):** Buat *service* Python di `services/bci-engine/` menggunakan `BrainFlow` (*Synthetic Board*) yang memancarkan JSON *intent* (`state`, `confidence`, `timestamp`) via WebSocket `ws://localhost:8765`.
4. **Bangun Layer 3 (HUD Overlay):** Buat aplikasi `Tauri v2` transparan `300x300px` di `apps/hud-overlay/` dengan kubus 3D (`React Three Fiber`) + *threshold bar* yang terhubung ke WebSocket tersebut.
5. **Bangun Layer 4 (Orchestrator):** Buat *service* `FastAPI` di `services/orchestrator/` yang mendengarkan WebSocket yang sama, memantau `git diff` via `watchdog`, dan mengeksekusi perintah ke sesi CLI agent aktif via `tmux` atau MCP.